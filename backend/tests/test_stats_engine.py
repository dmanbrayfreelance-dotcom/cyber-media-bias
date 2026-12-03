import math

import pytest

from backend.app.services.stats_engine import StatsEngine


def test_shannon_entropy_calculation():
    # Uniform distribution across 4 classes -> H = log2(4) = 2.0
    dist_uniform = {"A": 25, "B": 25, "C": 25, "D": 25}
    h, norm_h = StatsEngine.calculate_shannon_entropy(dist_uniform)
    assert math.isclose(h, 2.0, rel_tol=1e-2)
    assert math.isclose(norm_h, 1.0, rel_tol=1e-2)

    # Pure concentrated distribution -> H = 0.0
    dist_single = {"A": 100, "B": 0, "C": 0, "D": 0}
    h_single, norm_single = StatsEngine.calculate_shannon_entropy(dist_single)
    assert h_single == 0.0
    assert norm_single == 0.0

def test_kl_divergence():
    p = {"Ransomware": 0.5, "APT": 0.5}
    q = {"Ransomware": 0.5, "APT": 0.5}
    kl, jsd = StatsEngine.calculate_kl_divergence(p, q)
    # Identical distributions have 0 divergence
    assert kl < 0.01
    assert jsd < 0.01

    # Divergent distributions
    p_skew = {"Ransomware": 0.9, "APT": 0.1}
    q_skew = {"Ransomware": 0.1, "APT": 0.9}
    kl_skew, jsd_skew = StatsEngine.calculate_kl_divergence(p_skew, q_skew)
    assert kl_skew > 0.5
    assert jsd_skew > 0.3

def test_chi_square_test():
    sample_articles = [
        {"source": "OutletA", "attack_type": "Ransomware"},
        {"source": "OutletA", "attack_type": "Ransomware"},
        {"source": "OutletA", "attack_type": "Ransomware"},
        {"source": "OutletB", "attack_type": "APT"},
        {"source": "OutletB", "attack_type": "APT"},
        {"source": "OutletB", "attack_type": "APT"},
    ]
    res = StatsEngine.calculate_chi_square(sample_articles, "attack_type")
    assert res["chi2_statistic"] > 0
    assert "p_value" in res
    assert "contingency_table" in res

def test_bayesian_inference_and_simulation():
    sample_articles = [
        {"source": "SourceX", "attack_type": "Ransomware", "significance_score": 5},
        {"source": "SourceX", "attack_type": "Ransomware", "significance_score": 4},
        {"source": "SourceY", "attack_type": "Phishing", "significance_score": 1},
    ]
    result = StatsEngine.compute_bayesian_posteriors(sample_articles, prior_mode="empirical")
    assert "source_conditional_posteriors" in result
    assert "high_significance_posteriors" in result
    for posterior in result["source_conditional_posteriors"].values():
        assert math.isclose(sum(posterior.values()), 1.0, rel_tol=1e-9, abs_tol=1e-9)

    # SourceX has high significance articles
    assert result["high_significance_posteriors"]["SourceX"] > result["high_significance_posteriors"]["SourceY"]

    # Test simulation update
    simulated = [{"source": "SourceY", "attack_type": "Zero-Day", "significance_score": 5}]
    sim_result = StatsEngine.compute_bayesian_posteriors(
        sample_articles,
        prior_mode="empirical",
        simulated_articles=simulated
    )
    assert sim_result["sample_size"] == 4
    for posterior in sim_result["source_conditional_posteriors"].values():
        assert math.isclose(sum(posterior.values()), 1.0, rel_tol=1e-9, abs_tol=1e-9)

    custom_result = StatsEngine.compute_bayesian_posteriors(
        sample_articles,
        prior_mode="custom",
        custom_priors={"Ransomware": 3.0, "Phishing": 1.0},
    )
    for posterior in custom_result["source_conditional_posteriors"].values():
        assert math.isclose(sum(posterior.values()), 1.0, rel_tol=1e-9, abs_tol=1e-9)


def test_numerical_guards_for_entropy_and_kl():
    with pytest.raises(ValueError):
        StatsEngine.calculate_shannon_entropy({"invalid": -1})
    with pytest.raises(ValueError):
        StatsEngine.calculate_kl_divergence({"A": -1.0}, {"A": 1.0})


def test_hand_worked_chi_square_cramers_v_and_4d_bias():
    # Hand-worked 2x2 balanced table: OutletA=[20 Ransomware, 5 Phishing], OutletB=[5 Ransomware, 20 Phishing]
    # N=50, all expected=12.5 >= 5, chi2 with Yates' correction for 2x2 = 15.68, Cramers V = sqrt(chi2/50)
    articles = (
        [{"source": "OutletA", "source_domain": "a.com", "attack_type": "Ransomware", "affected_industry": "Healthcare", "location": "North America", "significance_score": 5, "quarter": "2024-Q1"} for _ in range(20)]
        + [{"source": "OutletA", "source_domain": "a.com", "attack_type": "Phishing", "affected_industry": "Finance & Banking", "location": "Europe", "significance_score": 2, "quarter": "2024-Q2"} for _ in range(5)]
        + [{"source": "OutletB", "source_domain": "b.com", "attack_type": "Ransomware", "affected_industry": "Healthcare", "location": "North America", "significance_score": 5, "quarter": "2024-Q1"} for _ in range(5)]
        + [{"source": "OutletB", "source_domain": "b.com", "attack_type": "Phishing", "affected_industry": "Finance & Banking", "location": "Europe", "significance_score": 2, "quarter": "2024-Q2"} for _ in range(20)]
    )
    res = StatsEngine.calculate_chi_square(articles, "attack_type")
    assert res["assumptions_met"] is True
    assert res["reject_null"] is True
    assert res["sample_size"] == 50
    assert math.isclose(res["chi2_statistic"], 15.68, rel_tol=1e-3)
    assert math.isclose(res["cramers_v"], math.sqrt(15.68 / 50.0), rel_tol=1e-2)

    scorecards = StatsEngine.calculate_4d_bias_scorecards(articles, min_articles=5)
    assert scorecards["sources_evaluated"] == 2
    for src_card in scorecards["sources"]:
        assert 0.0 <= src_card["bias_index_4d"] <= 100.0
        assert src_card["sparse_source"] is False
        for dim in ("location_bias", "significance_bias", "attack_type_bias", "industry_bias"):
            assert 0.0 <= src_card[dim]["jsd_vs_corpus"] <= 1.0
            assert 0.0 <= src_card[dim]["normalized_entropy"] <= 1.0


def test_longitudinal_drift_quarterly_jsd_and_sparse_guard():
    from backend.app.services.enhancements import EnhancementsService

    articles = (
        [{"source": "OutletA", "attack_type": "Ransomware", "affected_industry": "Healthcare", "location": "North America", "significance_score": 4, "quarter": "2024-Q1", "alarmist_score": 60, "technical_score": 40} for _ in range(6)]
        + [{"source": "OutletA", "attack_type": "Phishing", "affected_industry": "Finance & Banking", "location": "Europe", "significance_score": 2, "quarter": "2024-Q2", "alarmist_score": 30, "technical_score": 70} for _ in range(6)]
        + [{"source": "OutletA", "attack_type": "Malware", "affected_industry": "Technology & Software", "location": "Global", "significance_score": 3, "quarter": "2024-Q3", "alarmist_score": 40, "technical_score": 50} for _ in range(2)]
    )
    drift = EnhancementsService.calculate_longitudinal_drift(articles)
    assert drift["quarters"] == ["2024-Q1", "2024-Q2", "2024-Q3"]
    assert len(drift["corpus_jsd_drift"]) == 2
    assert drift["corpus_jsd_drift"][0]["attack_type_jsd"] > 0.5
    q1, q2, q3 = drift["source_drift"]["OutletA"]
    assert q1["sufficient_coverage"] is True and q1["attack_jsd_vs_prev"] is None
    assert q2["sufficient_coverage"] is True and q2["attack_jsd_vs_prev"] > 0.5
    assert q3["sufficient_coverage"] is False and q3["attack_jsd_vs_prev"] is None
