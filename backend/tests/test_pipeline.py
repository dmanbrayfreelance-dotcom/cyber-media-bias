import pytest

from backend.app.main import health_check
from backend.app.models.schemas import LiveAnalysisRequest
from backend.app.routes.analytics import (
    get_chi_square_tests,
    get_credibility_matrix,
    get_ml_benchmarks,
    get_regional_narrative_gaps,
    get_shannon_entropies,
)
from backend.app.routes.analyze import analyze_content
from backend.app.routes.recommendations import get_executive_audit_brief
from backend.app.services.extractor import ExtractorService
from backend.app.services.ingestion import IngestionService


def test_domain_normalization_regex():
    assert IngestionService.normalize_domain("https://www.bleepingcomputer.com/news/security/article1") == "bleepingcomputer.com"
    assert IngestionService.normalize_domain("http://reuters.com/technology/cyber-attack") == "reuters.com"
    assert IngestionService.normalize_domain("wired.com/story/hackers") == "wired.com"

def test_cve_extraction():
    text = "Attackers weaponized CVE-2024-3094 in XZ utils alongside CVE-2024-21887 in Ivanti."
    cves = ExtractorService.extract_cves(text)
    assert "CVE-2024-3094" in cves
    assert "CVE-2024-21887" in cves
    assert len(cves) == 2

def test_ssti_scoring():
    alarmist_text = "CATASTROPHIC NIGHTMARE! Devastating cyber apocalypse paralyzes hospitals and unleashes carnage nationwide!!!"
    tech_text = "Researchers analyzed CVE-2024-38077 memory corruption flaw with CVSS 9.8 and published remediation patch."

    ssti_alarm = ExtractorService.compute_ssti(alarmist_text)
    assert ssti_alarm["alarmist_score"] > 60
    assert ssti_alarm["ssti_quadrant"] == "Clickbait Alarmism"

    ssti_tech = ExtractorService.compute_ssti(tech_text)
    assert ssti_tech["technical_score"] > 60
    assert ssti_tech["ssti_quadrant"] == "Dry Cyber Intel"

@pytest.mark.asyncio
async def test_health_endpoint():
    res = await health_check()
    assert res["status"] == "healthy"
    assert "database_mode" in res
    assert res["total_articles"] > 0

@pytest.mark.asyncio
async def test_live_analysis_endpoint():
    req = LiveAnalysisRequest(
        input_type="text",
        content="BlackCat ransomware operators claimed responsibility for the devastating attack on UnitedHealth Change Healthcare unit, exfiltrating 6TB of encrypted patient records.",
        custom_source="BleepingComputer"
    )
    res = await analyze_content(req)
    assert res.attack_type_source == "trained_ml_multinomial_logreg"
    assert res.affected_industry_source == "trained_ml_multinomial_logreg"
    assert res.attack_type == res.ml_predicted_attack_type
    assert res.affected_industry == res.ml_affected_industry
    assert res.explanation_target_class == res.attack_type
    assert res.alarmist_score > 0
    assert res.technical_score > 0
    assert len(res.shap_attributions) > 0
    assert res.explanation_method == "shap.LinearExplainer"
    assert res.significance_method == "tfidf_ridge_regression"
    assert res.sentiment_method in {"transformer_multilingual_sentiment", "heuristic_fallback"}

    ml_only_req = LiveAnalysisRequest(
        input_type="text",
        content="Critical Microsoft zero-day flaw actively exploited in enterprise cloud infrastructure with CVE-2024-3094 advisory.",
        run_llm=False,
    )
    ml_only_res = await analyze_content(ml_only_req)
    assert ml_only_res.attack_type_source == "trained_ml_multinomial_logreg"
    assert ml_only_res.affected_industry_source == "trained_ml_multinomial_logreg"
    assert ml_only_res.llm_attack_type is None
    assert ml_only_res.explanation_target_class == ml_only_res.attack_type

@pytest.mark.asyncio
async def test_analytics_endpoints():
    r_chi = await get_chi_square_tests()
    assert len(r_chi) >= 4
    assert r_chi[0]["feature"] in ["attack_type", "affected_industry", "location", "significance_score"]

    r_entropy = await get_shannon_entropies()
    assert len(r_entropy) > 0
    assert r_entropy[0]["composite_normalized_entropy"] >= 0

    r_bench = await get_ml_benchmarks()
    assert "Multinomial Logistic Regression (Proposed)" in r_bench["models"]

@pytest.mark.asyncio
async def test_credibility_matrix_and_regional_gaps():
    r_matrix = await get_credibility_matrix()
    assert len(r_matrix) > 0
    assert "quadrant" in r_matrix[0]
    assert "technical_depth" in r_matrix[0]

    r_gaps = await get_regional_narrative_gaps()
    # Dataset-derived (no hardcoded vignettes): incidents covered by outlets from >= 2 home regions.
    assert r_gaps["incidents_compared"] >= 1
    first = r_gaps["incidents"][0]
    assert len(first["outlet_regions"]) >= 2
    assert 0.0 <= first["narrative_gap_score"] <= 100.0

    r_brief = await get_executive_audit_brief()
    assert r_brief["brief_id"] is not None
    assert "markdown_content" in r_brief
