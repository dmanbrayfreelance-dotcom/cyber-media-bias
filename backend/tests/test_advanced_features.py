import pytest
from backend.app.services.stats_engine import StatsEngine
from backend.app.services.ingestion import IngestionService
from backend.app.services.enhancements import EnhancementsService
from backend.app.services.extractor import ExtractorService

def test_bootstrap_entropy_ci():
    """Verifies that 95% bootstrap confidence intervals are properly bounded [0, 1]."""
    counts = {"Ransomware": 15, "Phishing": 10, "APT": 8, "Vulnerability": 5}
    lower, upper = StatsEngine.bootstrap_entropy_ci(counts, n_bootstraps=50)
    assert 0.0 <= lower <= upper <= 1.0
    assert lower > 0.4  # diverse distribution should have high lower bound

def test_multilingual_language_detection():
    """Verifies language identification on foreign cybersecurity snippets."""
    zh_text = "中国国家安全机构发布关于美国网络攻击的报告"
    res_zh = IngestionService.detect_and_normalize_language(zh_text)
    assert res_zh["lang"] == "zh"
    assert res_zh["name"] == "Chinese"

    ru_text = "Хакеры атаковали объекты критической инфраструктуры с помощью нового вируса"
    res_ru = IngestionService.detect_and_normalize_language(ru_text)
    assert res_ru["lang"] == "ru"
    assert res_ru["name"] == "Russian"

    es_text = "Un nuevo ataque cibernético afecta a la red de salud pública y filtra datos confidenciales"
    res_es = IngestionService.detect_and_normalize_language(es_text)
    assert res_es["lang"] == "es"

def test_semantic_story_clustering():
    """Verifies automated clustering and divergence computation."""
    sample_articles = [
        {
            "id": "1",
            "title": "Severe Volt Typhoon Intrusion Detected in Water Utility",
            "source": "CNN Tech",
            "source_domain": "cnn.com",
            "attack_type": "APT",
            "affected_industry": "Energy & Critical Infrastructure",
            "location": "North America",
            "significance_score": 5,
            "framing": "Sensational/Alarmist",
            "alarmist_score": 92.0,
            "technical_score": 25.0,
            "story_cluster": "volt_typhoon_test"
        },
        {
            "id": "2",
            "title": "Volt Typhoon Infrastructure Advisory and Living-Off-the-Land Mitigation",
            "source": "Krebs on Security",
            "source_domain": "krebsonsecurity.com",
            "attack_type": "APT",
            "affected_industry": "Energy & Critical Infrastructure",
            "location": "North America",
            "significance_score": 3,
            "framing": "Technical/Substantive",
            "alarmist_score": 28.0,
            "technical_score": 85.0,
            "story_cluster": "volt_typhoon_test"
        }
    ]
    clusters = EnhancementsService.cluster_stories_semantically(sample_articles)
    assert len(clusters) == 1
    assert clusters[0]["cluster_id"] == "volt_typhoon_test"
    assert clusters[0]["divergence_score"] > 20.0
    assert clusters[0]["significance_spread"] == 2.0

def test_neutral_rewrite_assistant():
    """Verifies that sensational headlines are neutralized and hype adjectives removed."""
    headline = "Catastrophic Bloodbath: Terrifying Ransomware Cripples Major Hospital Network in Shocking Midnight Attack"
    content = "The devastating hack paralyzed medical facilities, causing pandemonium and pushing doctors to the brink of collapse with zero CVE mitigations."
    
    rewrite = EnhancementsService.generate_neutral_rewrite(headline, content)
    assert rewrite["after_alarmist_score"] < rewrite["before_alarmist_score"]
    assert rewrite["bias_reduction_pct"] > 30.0
    assert len(rewrite["hype_words_removed"]) > 0
    assert "Healthcare" in rewrite["neutralized_headline"] or "Ransomware" in rewrite["neutralized_headline"]

def test_echo_chamber_consensus():
    """Verifies Echo-Chamber Consensus computation."""
    sample_articles = [
        {
            "id": "a1", "title": "Zero-Day Exploit In The Wild", "source": "Outlet A", "source_domain": "a.com",
            "attack_type": "Zero-Day", "affected_industry": "Technology & Software", "location": "North America",
            "significance_score": 4, "framing": "Sensational/Alarmist", "alarmist_score": 85.0, "story_cluster": "c_zeroday"
        },
        {
            "id": "a2", "title": "Critical Zero-Day Panic Ensues", "source": "Outlet B", "source_domain": "b.com",
            "attack_type": "Zero-Day", "affected_industry": "Technology & Software", "location": "North America",
            "significance_score": 4, "framing": "Sensational/Alarmist", "alarmist_score": 90.0, "story_cluster": "c_zeroday"
        }
    ]
    ecci = EnhancementsService.compute_echo_chamber_consensus(sample_articles)
    assert len(ecci) >= 1
    assert ecci[0]["echo_chamber_risk"] > 50.0

def test_bias_alert_rules():
    """Verifies custom threshold evaluation against articles."""
    sample_articles = [
        {"title": "Shocking Attack", "source": "HypeNews", "alarmist_score": 95.0, "attack_type": "Ransomware"}
    ]
    rules = [
        {"name": "Severe Alarmism Alert", "threshold_type": "alarmist_score", "threshold_value": 75.0, "operator": ">", "severity": "Critical", "enabled": True}
    ]
    alerts = EnhancementsService.evaluate_bias_alert_rules(sample_articles, rules)
    assert len(alerts) == 1
    assert alerts[0]["severity"] == "Critical"
    assert alerts[0]["current_value"] == 95.0
