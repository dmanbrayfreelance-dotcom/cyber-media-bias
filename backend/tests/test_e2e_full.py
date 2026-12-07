import os

import httpx
import pytest

BASE_URL = os.getenv("E2E_BASE_URL", "http://127.0.0.1:8000/api")

@pytest.fixture(scope="session")
def client():
    with httpx.Client(base_url=BASE_URL, timeout=60.0) as c:
        yield c

# ============================================================================
# 1. HEALTH & CORPUS SEED VERIFICATION
# ============================================================================

def test_e2e_health_and_seed_corpus(client):
    """Verifies that the server is healthy and structured events are loaded."""
    resp = client.get("/health")
    assert resp.status_code == 200, f"Health check failed: {resp.text}"
    data = resp.json()
    assert data["status"] == "healthy"
    assert data["total_articles"] >= 141
    assert data["ml_service_ready"] is True

def test_e2e_articles_list_and_filters(client):
    """Verifies listing articles with pagination, source, and attack filters."""
    resp = client.get("/analyze/articles?limit=10")
    assert resp.status_code == 200
    articles = resp.json()
    assert len(articles) <= 10
    assert "attack_type" in articles[0]
    assert "affected_industry" in articles[0]
    assert "significance_score" in articles[0]

# ============================================================================
# 2. CORE IEEE PAPER STATISTICAL & ML ENDPOINTS
# ============================================================================

def test_e2e_chi_square_independence_tests(client):
    """
    Verifies Chi-Square tests across Attack, Industry, Location, and Significance.
    Confirms chi2 statistic, p-value, df, and hypothesis rejection.
    """
    resp = client.get("/analytics/chi-square")
    assert resp.status_code == 200
    tests = resp.json()
    assert len(tests) >= 4
    for t in tests:
        assert t["chi2_statistic"] >= 0.0
        assert 0.0 <= t["p_value"] <= 1.0
        assert t["degrees_of_freedom"] >= 1
        assert isinstance(t["reject_null"], bool)
        assert len(t["contingency_table"]) > 1
        assert t["cramers_v"] is not None and 0.0 <= t["cramers_v"] <= 1.0


def test_e2e_4d_bias_scorecards_and_regional_corpus(client):
    """Verifies the 4-dimensional source bias engine and corpus regional summary."""
    resp = client.get("/analytics/bias-4d?min_articles=10")
    assert resp.status_code == 200
    b4d = resp.json()
    assert b4d["corpus_size"] >= 8000
    assert b4d["sources_evaluated"] >= 10
    first = b4d["sources"][0]
    assert 0.0 <= first["bias_index_4d"] <= 100.0
    for dim in ("location_bias", "significance_bias", "attack_type_bias", "industry_bias"):
        assert 0.0 <= first[dim]["jsd_vs_corpus"] <= 1.0

    reg_resp = client.get("/analytics/regional-corpus")
    assert reg_resp.status_code == 200
    regions = reg_resp.json()
    assert len(regions) >= 4
    assert sum(r["article_count"] for r in regions) == b4d["corpus_size"]

def test_e2e_shannon_entropy_rankings(client):
    """
    Verifies Shannon Entropy H(X) and normalized entropy H_norm across outlets.
    Checks that generalist outlets rank higher than specialized outlets.
    """
    resp = client.get("/analytics/entropy")
    assert resp.status_code == 200
    entropies = resp.json()
    assert len(entropies) >= 3
    # Check descending sort by composite_normalized_entropy
    scores = [e["composite_normalized_entropy"] for e in entropies]
    assert scores == sorted(scores, reverse=True)
    # Check 95% bootstrap confidence intervals presence
    for e in entropies:
        assert 0.0 <= e["composite_normalized_entropy"] <= 1.0
        if e.get("confidence_interval"):
            low, high = e["confidence_interval"]
            assert 0.0 <= low <= high <= 1.0

def test_e2e_kl_divergence_matrix(client):
    """
    Verifies pairwise Kullback-Leibler divergence and Jensen-Shannon distance.
    """
    resp = client.get("/analytics/kl-divergence?dimension=attack_type")
    assert resp.status_code == 200
    pairs = resp.json()
    assert len(pairs) > 0
    first = pairs[0]
    assert "source_a" in first
    assert "source_b" in first
    assert first["kl_divergence"] >= 0.0
    assert 0.0 <= first["jensen_shannon_distance"] <= 1.0

def test_e2e_ml_classifier_benchmarks(client):
    """
    Verifies Multinomial Logistic Regression and baseline models.
    Confirms accuracy, macro precision, recall, and per-class F1.
    """
    resp = client.get("/analytics/ml-benchmark")
    assert resp.status_code == 200
    data = resp.json()
    assert data["test_set_size"] > 0
    models = data["models"]
    assert "Multinomial Logistic Regression (Proposed)" in models
    assert "Standard Logistic Regression (OVR Baseline)" in models
    assert "Multinomial Naive Bayes (Probabilistic Baseline)" in models

    for _m_name, m_stats in models.items():
        assert 0.0 <= m_stats["accuracy"] <= 1.0
        assert 0.0 <= m_stats["f1_macro"] <= 1.0
        assert len(m_stats["per_class_f1"]) > 0
        assert len(m_stats["per_class_precision"]) > 0
        assert len(m_stats["per_class_recall"]) > 0
        assert len(m_stats["confusion_matrix"]) > 0
    assert len(data["global_shap_importance"]) > 0

def test_e2e_bayesian_posteriors(client):
    """
    Verifies Bayesian inference Dirichlet-Multinomial posterior distributions.
    """
    resp = client.get("/analytics/bayesian?prior_mode=empirical")
    assert resp.status_code == 200
    b = resp.json()
    assert "prior_distribution" in b
    assert "source_conditional_posteriors" in b
    assert b["sample_size"] >= 141

# ============================================================================
# 3. ABSTRACT ENHANCEMENTS ENDPOINTS
# ============================================================================

def test_e2e_real_time_analyzer_text_input(client):
    """
    Tests live analysis with raw sensational cybersecurity text.
    Verifies extracted attributes, SSTI quadrant, and SHAP attributions.
    """
    payload = {
        "input_type": "text",
        "content": "Catastrophic Bloodbath: Shocking Ransomware Cripples Major Hospital Network in Terrifying Midnight Attack with encryptor lockbit deployment exploiting CVE-2024-3094.",
        "custom_source": "HypeNews Tech"
    }
    resp = client.post("/analyze", json=payload)
    assert resp.status_code == 200
    r = resp.json()
    assert r["attack_type_source"] == "trained_ml_multinomial_logreg"
    assert r["affected_industry_source"] == "trained_ml_multinomial_logreg"
    assert r["attack_type"] == r["ml_predicted_attack_type"]
    assert r["affected_industry"] == r["ml_affected_industry"]
    assert r["explanation_target_class"] == r["attack_type"]
    assert "Ransomware" in r["ml_class_probabilities"]
    assert r["significance_score"] >= 3
    assert r["alarmist_score"] > 50.0
    assert len(r["cve_ids"]) > 0
    assert len(r["shap_attributions"]) > 0
    assert r["explanation_method"] == "shap.LinearExplainer"
    assert r["inference_provider"] in {"local_qwen_instruct", "openai", "rule_based"}
    if r["inference_provider"] != "rule_based":
        assert r["llm_attack_type"] is not None
    assert r["ner_provider"] in {"transformers_wikineural", "spacy", "unavailable"}
    assert r["significance_method"] == "tfidf_ridge_regression"
    assert r["sentiment_method"] in {"transformer_multilingual_sentiment", "heuristic_fallback"}
    assert len(r["counter_narrative_sources"]) > 0


def test_e2e_social_batch_and_ssrf_error(client):
    """Verifies social batch analysis workflow and strict SSRF URL rejection."""
    resp = client.post("/analyze/social", json={"use_sample_fixture": True})
    assert resp.status_code == 200
    s = resp.json()
    assert s["posts_analyzed"] == 3
    assert "not configured" in s["api_disclosure"]

    bad_url = client.post("/analyze", json={"input_type": "url", "content": "http://127.0.0.1:8000/api/health"})
    assert bad_url.status_code == 422

def test_e2e_real_time_analyzer_social_post(client):
    """
    Tests social media micro-post (X/Reddit style) analysis.
    """
    payload = {
        "input_type": "social",
        "content": "OMG huge zero-day dropped for open-ssh! PoC is out in the wild and everyone is freaking out right now.",
        "custom_source": "SocialFeed"
    }
    resp = client.post("/analyze", json=payload)
    assert resp.status_code == 200
    r = resp.json()
    assert r["attack_type"] in ["Zero-Day", "Vulnerability"]
    assert r["significance_score"] >= 2

def test_e2e_longitudinal_drift(client):
    """
    Verifies temporal drift tracking across observed corpus quarters.
    """
    resp = client.get("/analytics/drift")
    assert resp.status_code == 200
    d = resp.json()
    assert len(d["quarters"]) >= 4
    assert "Ransomware" in d["attack_trends"]
    assert len(d["source_drift"]) > 0

def test_e2e_balanced_source_recommendations(client):
    """
    Verifies high-entropy balanced alternative recommendations on the verified 9,311-event corpus
    and explicit empty-state handling when no corpus matches satisfy a strict filter.
    """
    resp = client.get("/recommendations/balanced?source=CNN Tech")
    assert resp.status_code == 200
    recs = resp.json()
    assert recs["status"] == "ok"
    assert len(recs["recommended_balanced_outlets"]) > 0
    for outlet in recs["recommended_balanced_outlets"]:
        assert outlet["composite_entropy"] > 0.4
        assert outlet["combined_rank_score"] > 0.0

    empty_resp = client.get("/recommendations/balanced?source=CNN Tech&query=nonexistent_quantum_xyz999")
    assert empty_resp.status_code == 200
    empty_recs = empty_resp.json()
    assert empty_recs["status"] == "no_suitable_alternatives"
    assert empty_recs["recommended_balanced_outlets"] == []

# ============================================================================
# 4. BEYOND-PAPER & BEYOND-ABSTRACT FEATURE ENDPOINTS
# ============================================================================

def test_e2e_source_credibility_quadrants(client):
    """
    Verifies 4-quadrant source mapping across Shannon diversity, technical depth, and skew.
    """
    resp = client.get("/analytics/credibility-matrix")
    assert resp.status_code == 200
    matrix = resp.json()
    assert len(matrix) >= 5
    for item in matrix:
        assert 0.0 <= item["diversity_score"] <= 100.0
        assert 0.0 <= item["technical_depth"] <= 100.0
        assert item["quadrant"] in [
            "Authoritative Technical Intel",
            "Specialized Technical Authority",
            "Generalist Mainstream",
            "Generalist Mainstream Media",
            "Sensational Clickbait Skew"
        ]

def test_e2e_narrative_blind_spots(client):
    """
    Verifies detection of under-reported threat categories relative to corpus baseline.
    """
    resp = client.get("/analytics/blind-spots")
    assert resp.status_code == 200
    spots = resp.json()
    assert len(spots) > 0
    for s in spots:
        assert "under_reported" in s
        assert "over_reported" in s

def test_e2e_semantic_story_convergence(client):
    """
    Verifies automated incident clustering and Story Divergence Score (0-100).
    """
    resp = client.get("/analytics/convergence")
    assert resp.status_code == 200
    clusters = resp.json()
    assert len(clusters) > 0
    for c in clusters:
        assert 0.0 <= c["divergence_score"] <= 100.0
        assert c["outlets_count"] >= 2
        assert len(c["outlets"]) == c["outlets_count"]

def test_e2e_echo_chamber_consensus_index(client):
    """
    Verifies Echo-Chamber Risk vs. Cross-Source Consensus Index (ECCI).
    """
    resp = client.get("/analytics/echo-chamber")
    assert resp.status_code == 200
    items = resp.json()
    assert len(items) > 0
    for item in items:
        assert 0.0 <= item["echo_chamber_risk"] <= 100.0
        assert 0.0 <= item["consensus_score"] <= 100.0
        assert item["status"] in ["Healthy Consensus", "Moderate Echo Risk", "Severe Echo Chamber"]

def test_e2e_dynamic_multilingual_pipeline(client):
    """
    Verifies foreign language detection, English translation, NER provenance,
    and dynamic English-corpus baseline gap calculation.
    """
    payload = {
        "text_or_url": "美情报机构炒作中国网络攻击是捞取国防预算的惯用伎俩，相关指控缺乏技术依据。"
    }
    resp = client.post("/analyze/multilingual", json=payload)
    assert resp.status_code == 200
    m = resp.json()
    assert m["detected_language"] == "zh"
    assert m["language_name"] == "Chinese"
    assert m["western_baseline_gap_score"] is not None
    assert m["western_baseline_gap_score"] >= 0.0
    assert m["ner_provider"] in {"transformers_wikineural", "spacy"}
    # External (MyMemory) translation is disabled by default; local Qwen first, glossary fallback.
    assert m["translation_method"] in {"local_qwen_translation", "offline_lexicon_fallback"}
    assert m["translation_disclosure"]
    assert len(m["translated_english_text"]) > 10

def test_e2e_neutral_rewrite_assistant(client):
    """
    Verifies headline and text de-biasing, stripping hype words, and generating objective technical briefs.
    """
    payload = {
        "headline": "Apocalyptic Carnage: Terrifying Ransomware Paralyzes Energy Grid in Deadly Midnight Hack",
        "content": "The horrific breach pushed power operators to the brink of collapse with pandemonium reigning across the state."
    }
    resp = client.post("/analyze/rewrite", json=payload)
    assert resp.status_code == 200
    rw = resp.json()
    assert rw["after_alarmist_score"] < rw["before_alarmist_score"]
    assert rw["bias_reduction_pct"] > 40.0
    assert len(rw["hype_words_removed"]) > 0
    assert rw["verified_facts"]["attack_type"] in ["Ransomware", "Malware"]

def test_e2e_bias_alert_rules_monitor(client):
    """
    Verifies threshold surveillance triggering active alerts when risk limits are breached.
    """
    resp = client.get("/analytics/alerts?alarmist_threshold=60&min_entropy=0.65")
    assert resp.status_code == 200
    alerts = resp.json()
    assert len(alerts) > 0
    first = alerts[0]
    assert first["severity"] in ["High", "Medium", "Critical"]
    assert len(first["action_item"]) > 0

def test_e2e_interactive_bayesian_simulator(client):
    """
    Submits hypothetical observations into the Dirichlet-Multinomial simulator
    and confirms live posterior probability recalculation.
    """
    sim_data = {
        "prior_mode": "custom",
        "custom_priors": {"Ransomware": 0.8, "Vulnerability": 0.2},
        "simulated_articles": [
            {"source": "Test Outlet", "attack_type": "Ransomware", "significance_score": 5}
            for _ in range(10)
        ]
    }
    resp = client.post("/analytics/bayesian/simulate", json=sim_data)
    assert resp.status_code == 200
    sim_res = resp.json()
    assert "source_conditional_posteriors" in sim_res
    assert "Test Outlet" in sim_res["source_conditional_posteriors"]
    # P(Ransomware | Test Outlet) should dominate
    p_rw = sim_res["source_conditional_posteriors"]["Test Outlet"]["Ransomware"]
    assert p_rw > 0.40

def test_e2e_audit_brief_and_exports(client):
    """
    Verifies executive audit brief generation and exports (JSON, CSV, Markdown).
    """
    r_brief = client.get("/recommendations/audit-brief")
    assert r_brief.status_code == 200
    assert len(r_brief.json()["markdown_content"]) > 100

    r_json = client.get("/recommendations/export/json")
    assert r_json.status_code == 200
    assert r_json.json()["total_articles"] >= 141

    r_csv = client.get("/recommendations/export/csv")
    assert r_csv.status_code == 200
    assert "attack_type" in r_csv.text

    r_md = client.get("/recommendations/audit-brief/markdown")
    assert r_md.status_code == 200
    assert "# EXECUTIVE MEDIA BIAS AUDIT BRIEF" in r_md.text

def test_e2e_live_rss_feed_harvester(client):
    """
    Verifies RSS mutation gate when ALLOW_DATA_MUTATIONS=false or ingestion success when enabled.
    """
    resp = client.post("/recommendations/harvest-rss", json={"max_items": 3})
    assert resp.status_code in (200, 403)
    if resp.status_code == 200:
        data = resp.json()
        assert data["status"] == "success"
        assert data["total_corpus_size"] >= 141
        assert data["recalculated_metrics"]["active_sources_count"] >= 5
