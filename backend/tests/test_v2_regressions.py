"""Regression tests for the v2 completion fixes (dataset, statistics, paper model,
multilingual, incident matching, social integrations, configuration)."""
import asyncio
import json
from pathlib import Path

import pytest
from fastapi import HTTPException

from backend.app.config import settings
from backend.app.services.incident_matcher import IncidentMatcher, outlet_region
from backend.app.services.ingestion import IngestionService
from backend.app.services.reporting_tendency import ReportingTendencyService
from backend.app.services.stats_engine import StatsEngine

CORPUS = Path("data/processed/cybernews_normalized_events.json")
MLR = "Multinomial Logistic Regression (paper-proposed)"


@pytest.fixture(scope="module")
def records():
    return json.loads(CORPUS.read_text(encoding="utf-8"))


@pytest.fixture(scope="module")
def tendency(records):
    svc = ReportingTendencyService()
    manifest = svc.train(records, save=False)
    return svc, manifest


def test_dataset_keeps_9311_events_and_only_exact_duplicates_removed(records):
    raw = json.loads(Path("data/external/cybernews_structured_events_real.json").read_text(encoding="utf-8"))
    assert len(raw) == 9314
    assert len(records) == 9311
    assert len({r["article_key"] for r in records}) == 8947


def test_chi_square_verdict_follows_p_value(records):
    for feature in ("attack_type", "affected_industry", "location"):
        res = StatsEngine.calculate_chi_square(records, feature)
        assert res["reject_null"] == (res["p_value"] < 0.05), feature


def test_paper_model_uses_paper_predictors_and_grouped_split(tendency):
    _, m = tendency
    assert m["predictors"] == ["source_domain", "location", "significance_score"]
    assert m["corpus_size"] == 9311
    assert m["test_articles_overlapping_train"] == 0
    assert set(m["models"]) == {MLR, "Logistic Regression (one-vs-rest baseline)", "Naive Bayes (categorical baseline)"}
    acc = m["models"][MLR]["test"]["accuracy"]
    # Honest range: clearly above majority baseline, well below the paper's unreproducible 81.2%.
    assert m["majority_class_baseline_accuracy"] < acc < 0.70
    assert len(m["models"][MLR]["per_quarter_test"]) == 5
    mc = m["mlr_vs_lr_mcnemar"]
    assert mc["distinguishable_at_0.05"] == (mc["p_value"] < 0.05)


def test_reporting_tendency_shap_is_separate_and_disclaimed(tendency):
    svc, _ = tendency
    e = svc.explain("securityweek.com", "North America", 4)
    assert set(e["shap_by_predictor"]) <= {"News source", "Geographic location", "Event significance"}
    assert e["disclaimer"]
    assert abs(sum(e["class_probabilities"].values()) - 1.0) < 1e-3


@pytest.mark.parametrize("text,lang", [
    ("Hacker haben das Netzwerk eines Krankenhauses in Berlin mit Ransomware angegriffen und die Daten verschlüsselt.", "de"),
    ("Des pirates ont attaqué le réseau d'un hôpital à Paris et volé les données des patients.", "fr"),
    ("Los piratas atacaron la red de un hospital en Madrid y robaron los datos de los pacientes.", "es"),
    ("Hackers attacked the network of a hospital in London and stole the patient data.", "en"),
])
def test_language_detection_latin_scripts(text, lang):
    assert IngestionService.detect_and_normalize_language(text)["lang"] == lang


@pytest.mark.parametrize("text,lang", [
    ("हैकर्स ने दिल्ली में एक बैंक पर साइबर हमला किया और ग्राहकों का डेटा चुरा लिया।", "hi"),
    ("హ్యాకర్లు హైదరాబాద్‌లోని ఒక బ్యాంకుపై సైబర్ దాడి చేశారు.", "te"),
])
def test_hindi_telugu_flagged_unsupported(text, lang):
    d = IngestionService.detect_and_normalize_language(text)
    assert d["lang"] == lang
    assert d["ner_supported"] is False and d["sentiment_supported"] is False


def test_external_translation_disabled_by_default():
    assert settings.ENABLE_EXTERNAL_TRANSLATION is False
    res = IngestionService.translate_to_english_with_provenance("Ransomware-Angriff auf Krankenhaus", "de", local_translator=None)
    assert "mymemory" not in json.dumps(res).lower()


def test_incident_matching_honest_fallback_and_real_match(records):
    m = IncidentMatcher()
    none = m.find_matches(records, "Bakery opens new branch selling sourdough bread", None, None, None, None)
    assert none["status"] == "no_matching_incident" and none["matches"] == []
    a = next(r for r in records if r["id"] == "a7e6f32e-19b3-ef11-b8e8-6045bda9c1a3")
    hit = m.find_matches(records, a["title"], a["publication_date"], a["attack_type"], a["affected_industry"],
                         a["location"], exclude_source=a["source_domain"], exclude_id=a["id"])
    assert hit["status"] == "ok" and hit["matches"]
    assert all(x["source_domain"] != a["source_domain"] for x in hit["matches"])


def test_regional_gaps_are_dataset_derived(records):
    s = IncidentMatcher().regional_gap_summary(records)
    assert s["incidents_compared"] >= 1
    for inc in s["incidents"]:
        assert len(inc["outlet_regions"]) >= 2
        assert 0 <= inc["narrative_gap_score"] <= 100
    assert outlet_region("bbc.co.uk")[0] != outlet_region("securityweek.com")[0]


def test_social_endpoint_rejects_empty_and_unconfigured(monkeypatch):
    from backend.app.models.schemas import SocialAnalysisRequest
    from backend.app.routes.analyze import analyze_social_feed

    with pytest.raises(HTTPException) as exc:
        asyncio.run(analyze_social_feed(SocialAnalysisRequest()))
    assert exc.value.status_code == 422

    monkeypatch.setattr(settings, "REDDIT_CLIENT_ID", "")
    monkeypatch.setattr(settings, "REDDIT_CLIENT_SECRET", "")
    with pytest.raises(HTTPException) as exc:
        asyncio.run(analyze_social_feed(SocialAnalysisRequest(reddit_subreddit="cybersecurity")))
    assert exc.value.status_code == 503


def test_story_convergence_counts_distinct_articles_and_outlets(records):
    from backend.app.services.enhancements import EnhancementsService

    clusters = EnhancementsService.cluster_stories_semantically(records)
    assert clusters
    for c in clusters:
        keys = [o["url"] for o in c["outlets"]]
        assert len(keys) == len(set(keys)), "multi-event rows of one article must not repeat"
        assert len({o["source_domain"] for o in c["outlets"]}) >= 2
        assert all(o["title"] and o["significance_score"] is not None for o in c["outlets"])
