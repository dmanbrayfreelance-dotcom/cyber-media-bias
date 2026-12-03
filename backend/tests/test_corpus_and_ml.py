import json
import math
from pathlib import Path
import pytest

from data.normalize_real_corpus import (
    canonical_url_key,
    derive_quarter,
    normalize_attack_type,
    normalize_industry,
    normalize_region,
)
from backend.app.services.ingestion import IngestionService, UnsafeURLError
from backend.app.services.ml_classifier import MLClassifierService
from backend.app.services.stats_engine import StatsEngine
from backend.app.services.enhancements import EnhancementsService


CORPUS_PATH = Path("data/processed/cybernews_normalized_events.json")
PROVENANCE_PATH = Path("data/processed/corpus_provenance_report.json")


def test_taxonomy_and_geo_normalization_precision():
    assert normalize_attack_type("Zero-Day Exploits") == "Zero-Day"
    assert normalize_attack_type("Social Engineering Attacks") == "Phishing"
    assert normalize_attack_type("Attack Type Not Specified") == "Unspecified"
    assert normalize_industry("Information Technology and Telecommunications") == "Technology & Software"
    assert normalize_industry("Manufacturing and Industrial") == "Manufacturing"
    # Word-boundary geo matching must never misclassify Australia or Russia as North America ("us")
    assert normalize_region("Australia", "Australia") == "Asia-Pacific"
    assert normalize_region("Global", "Russia") == "Europe"
    assert normalize_region("Global", "United States") == "North America"
    assert derive_quarter("2023-10-03T22:09:01Z") == "2023-Q4"
    assert canonical_url_key("https://www.Example.com/path/") == "example.com/path"


def test_normalized_real_corpus_integrity():
    assert CORPUS_PATH.exists(), "Normalized corpus JSON is missing"
    assert PROVENANCE_PATH.exists(), "Corpus provenance report JSON is missing"

    records = json.loads(CORPUS_PATH.read_text(encoding="utf-8"))
    report = json.loads(PROVENANCE_PATH.read_text(encoding="utf-8"))

    assert len(records) == report["normalized_record_count"] == 8947
    assert report["duplicate_urls_removed"] == 367
    assert report["unique_source_domains"] == 144
    assert sorted(report["quarters"].keys()) == ["2023-Q4", "2024-Q1", "2024-Q2", "2024-Q3", "2024-Q4"]

    urls = [canonical_url_key(r["url"]) for r in records]
    assert len(urls) == len(set(urls)), "Normalized corpus must contain zero duplicate URLs"


def test_ssrf_ip_validation_guards():
    for blocked_ip in ("127.0.0.1", "10.0.0.5", "169.254.169.254", "192.168.1.1", "::1"):
        with pytest.raises(UnsafeURLError):
            IngestionService._assert_public_ip(blocked_ip)
    IngestionService._assert_public_ip("93.184.216.34")


def test_ml_pipeline_leakage_free_and_real_corpus_stats():
    records = json.loads(CORPUS_PATH.read_text(encoding="utf-8"))

    # StatsEngine verification on normalized corpus
    chi_attack = StatsEngine.calculate_chi_square(records, "attack_type")
    assert chi_attack["expected_cells_total"] > 0
    assert chi_attack["expected_cells_below_five"] is not None

    entropies = StatsEngine.calculate_source_entropies(records)
    assert len(entropies) > 20
    assert all(0.0 <= e["composite_normalized_entropy"] <= 1.0 for e in entropies)

    kl_pairs = StatsEngine.calculate_pairwise_kl_matrix(records)
    assert 0 < len(kl_pairs) <= 210

    bayesian = StatsEngine.compute_bayesian_posteriors(records)
    for posterior in bayesian["source_conditional_posteriors"].values():
        assert math.isclose(sum(posterior.values()), 1.0, rel_tol=1e-9, abs_tol=1e-9)

    drift = EnhancementsService.calculate_longitudinal_drift(records)
    assert drift["quarters"] == ["2023-Q4", "2024-Q1", "2024-Q2", "2024-Q3", "2024-Q4"]

    # ML Classifier leakage-free benchmark & attribution
    ml = MLClassifierService()
    metrics = ml.train_and_benchmark(records)
    assert metrics["feature_scope"] == "title_only"
    assert metrics["leakage_checks"]["split_before_tfidf"] is True
    assert metrics["leakage_checks"]["source_excluded_from_features"] is True
    assert metrics["leakage_checks"]["industry_excluded_from_features"] is True
    assert metrics["temporal_eval"] is not None
    proposed = metrics["models"]["Multinomial Logistic Regression (Proposed)"]
    assert proposed["f1_macro"] > 0.45
    assert proposed["f1_weighted"] > 0.55

    attributions = ml.explain_prediction("LockBit ransomware encrypts hospital systems", "Ransomware")
    assert len(attributions) > 0

    brief = EnhancementsService.generate_executive_audit_brief(records, entropies)
    assert "+28%" not in brief["markdown_content"]
    assert "2024–2025" not in brief["markdown_content"]
    assert "8947" in brief["markdown_content"]
