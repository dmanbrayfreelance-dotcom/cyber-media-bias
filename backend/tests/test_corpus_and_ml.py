import json
import math
from pathlib import Path
from typing import Any, cast

import pytest

from backend.app.services.enhancements import EnhancementsService
from backend.app.services.ingestion import IngestionService, UnsafeURLError
from backend.app.services.ml_classifier import MLClassifierService
from backend.app.services.stats_engine import StatsEngine
from data.normalize_real_corpus import (
    canonical_url_key,
    derive_quarter,
    normalize_attack_type,
    normalize_industry,
    normalize_region,
)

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

    assert len(records) == report["normalized_record_count"] == 9311
    assert report["exact_duplicates_removed"] == 3
    assert report["unique_articles"] == 8947
    assert report["unique_source_domains"] == 144
    assert sorted(report["quarters"].keys()) == ["2023-Q4", "2024-Q1", "2024-Q2", "2024-Q3", "2024-Q4"]

    # Multi-event articles are retained (paper: 9,311 events); only exact duplicates are removed.
    content = [(r["title"], r["url"], r["publication_date"], r["raw_attack_type"], r["country"],
                r["raw_industry"], r["raw_location"], r["significance_score"], r["source_domain"]) for r in records]
    assert len(content) == len(set(content)), "Normalized corpus must contain zero exact duplicates"
    assert len({r["article_key"] for r in records}) == 8947

    eda_path = Path("data/processed/corpus_eda_report.json")
    assert eda_path.exists(), "Corpus EDA report JSON is missing"
    eda = json.loads(eda_path.read_text(encoding="utf-8"))
    assert eda["normalized_count"] == 9311
    assert all(v == 0 for v in eda["missing_required_fields"].values())
    assert all("CyberNewsDataURLs.xlsx" in r.get("data_provenance", "") for r in records)
    assert all(1 <= r["significance_score"] <= 5 for r in records)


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

    # ML Classifier leakage-free benchmark, SHAP attribution & persisted artifact
    ml = MLClassifierService()
    metrics = ml.load_or_train(records)
    assert metrics["feature_scope"] == "title_only"
    assert metrics["leakage_checks"]["split_before_tfidf"] is True
    assert metrics["leakage_checks"]["source_excluded_from_features"] is True
    assert metrics["leakage_checks"]["industry_excluded_from_features"] is True
    assert metrics["leakage_checks"]["train_val_test_split"] is True
    assert metrics["temporal_eval"] is not None
    proposed = metrics["models"]["Multinomial Logistic Regression (Proposed)"]
    assert proposed["f1_macro"] > 0.45
    assert proposed["f1_weighted"] > 0.55
    assert len(proposed["per_class_precision"]) == len(metrics["class_labels"])
    assert len(proposed["per_class_recall"]) == len(metrics["class_labels"])
    assert len(proposed["confusion_matrix"]) == len(metrics["class_labels"])
    assert len(metrics["global_shap_importance"]) == len(metrics["class_labels"])

    pred = ml.predict_attack_type("Ransomware gang demands ransom extortion payment after encrypting hospital systems")
    assert pred["predicted_attack_type"] in metrics["class_labels"]
    assert pred["class_probabilities"]["Ransomware"] > 0.05
    assert math.isclose(sum(pred["class_probabilities"].values()), 1.0, abs_tol=0.01)

    ind_metrics = ml.load_or_train_industry(records)
    assert ind_metrics["target_variable"] == "affected_industry"
    assert ind_metrics["test"]["accuracy"] > 0.60
    ind_pred = ml.predict_industry("Ransomware disrupts major hospital patient portal")
    assert ind_pred["predicted_industry"] in ind_metrics["test"]["support"]

    attributions = ml.explain_prediction("LockBit ransomware encrypts hospital systems", "Ransomware")
    assert len(attributions) > 0
    assert any(a["feature"] == "ransomware" and a["weight"] > 0 for a in attributions)

    # SHAP additivity invariant: expected_value[k] + sum(shap_values[:, k]) == decision_function(x)[k]
    import numpy as np
    assert ml._shap_explainer is not None
    X_sample = cast(Any, ml.vectorizer.transform(["LockBit ransomware encrypts hospital systems"])).toarray()
    shap_vals = np.asarray(ml._shap_explainer.shap_values(X_sample))
    classes = list(ml.multinomial_model.classes_)
    rw_idx = classes.index("Ransomware")
    expected_val = float(np.asarray(ml._shap_explainer.expected_value)[rw_idx])
    shap_sum = float(np.sum(shap_vals[0, :, rw_idx]))
    decision_val = float(ml.multinomial_model.decision_function(X_sample)[0, rw_idx])
    assert math.isclose(expected_val + shap_sum, decision_val, rel_tol=1e-4, abs_tol=1e-4)

    # Significance regression model verification
    from backend.app.services.scoring_service import scoring_service
    sig_metrics = scoring_service.load_or_train_significance(records)
    assert sig_metrics["test_metrics"]["within_1_point_accuracy"] > 0.90
    sig_pred = scoring_service.predict_significance("Critical zero-day ransomware paralyzes national power grid")
    assert 0 <= sig_pred["significance_score"] <= 5

    brief = EnhancementsService.generate_executive_audit_brief(records, entropies)
    assert "+28%" not in brief["markdown_content"]
    assert "2024–2025" not in brief["markdown_content"]
    assert "9311" in brief["markdown_content"]
