import pytest
import math
from backend.app.services.stats_engine import StatsEngine
from backend.app.services.extractor import ATTACK_TYPES, INDUSTRIES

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
