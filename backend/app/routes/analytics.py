from typing import List, Optional

from fastapi import APIRouter, HTTPException, Query

from backend.app.db.mongo import db_manager
from backend.app.models.schemas import (
    ActiveBiasAlert,
    BayesianInferenceResponse,
    BayesianSimulateRequest,
    ChiSquareTestItem,
    EchoChamberConsensusItem,
    FourDimensionalBiasResponse,
    KLDivergenceItem,
    LongitudinalDriftResponse,
    MLBenchmarkResponse,
    NarrativeBlindSpotItem,
    ShannonEntropyItem,
    SourceCredibilityQuadrantItem,
    StoryClusterView,
)
from backend.app.services.enhancements import EnhancementsService
from backend.app.services.extractor import ATTACK_TYPES, INDUSTRIES, REGIONS
from backend.app.services.incident_matcher import incident_matcher
from backend.app.services.ml_classifier import ml_service
from backend.app.services.reporting_tendency import reporting_tendency_service
from backend.app.services.stats_engine import StatsEngine

router = APIRouter(prefix="/analytics", tags=["Statistical & ML Analytics"])

@router.get("/chi-square", response_model=List[ChiSquareTestItem])
async def get_chi_square_tests():
    articles = db_manager.get_all_articles()
    features = ["attack_type", "affected_industry", "location", "significance_score"]
    results = []
    for f in features:
        res = StatsEngine.calculate_chi_square(articles, f)
        results.append(res)
    return results

@router.get("/entropy", response_model=List[ShannonEntropyItem])
async def get_shannon_entropies():
    articles = db_manager.get_all_articles()
    return StatsEngine.calculate_source_entropies(articles)

@router.get("/kl-divergence", response_model=List[KLDivergenceItem])
async def get_kl_divergences(dimension: str = "attack_type"):
    articles = db_manager.get_all_articles()
    return StatsEngine.calculate_pairwise_kl_matrix(articles, dimension=dimension)

@router.get("/bayesian", response_model=BayesianInferenceResponse)
async def get_bayesian_posteriors(prior_mode: str = "empirical"):
    articles = db_manager.get_all_articles()
    return StatsEngine.compute_bayesian_posteriors(articles, prior_mode=prior_mode)


@router.get("/bias-4d", response_model=FourDimensionalBiasResponse)
async def get_four_dimensional_bias(min_articles: int = 5):
    articles = db_manager.get_all_articles()
    return StatsEngine.calculate_4d_bias_scorecards(articles, min_articles=min_articles)

@router.post("/bayesian/simulate", response_model=BayesianInferenceResponse)
async def simulate_bayesian_update(req: BayesianSimulateRequest):
    articles = db_manager.get_all_articles()
    return StatsEngine.compute_bayesian_posteriors(
        articles=articles,
        prior_mode=req.prior_mode,
        custom_priors=req.custom_priors,
        simulated_articles=req.simulated_articles
    )

@router.get("/reporting-tendency")
async def get_reporting_tendency_model():
    """Paper-aligned MLR (source + location + significance -> attack type) with LR/NB baselines."""
    if not reporting_tendency_service.is_trained:
        raise HTTPException(status_code=503, detail="Reporting-tendency model is not trained yet.")
    articles = db_manager.get_all_articles()
    return {
        "manifest": reporting_tendency_service.manifest,
        "top_coefficients": reporting_tendency_service.top_coefficients(per_class=3),
        "source_tendencies": reporting_tendency_service.source_tendencies(articles, top_n=12),
        "disclaimer": "SHAP and coefficients describe model behaviour; they are not proof that an outlet is biased.",
    }


@router.get("/reporting-tendency/explain")
async def explain_reporting_tendency(
    source_domain: str = Query(..., min_length=3, max_length=255),
    location: str = Query("Global", max_length=64),
    significance: int = Query(3, ge=0, le=5),
    target_class: Optional[str] = Query(None, max_length=64),
):
    """Genuine SHAP explanation of the paper-aligned MLR prediction for one (source, location, significance)."""
    if not reporting_tendency_service.is_trained:
        raise HTTPException(status_code=503, detail="Reporting-tendency model is not trained yet.")
    return reporting_tendency_service.explain(source_domain.strip().lower().removeprefix("www."), location, significance, target_class)


@router.get("/ml-benchmark", response_model=MLBenchmarkResponse)
async def get_ml_benchmarks():
    articles = db_manager.get_all_articles()
    if not ml_service.is_trained:
        ml_service.load_or_train(articles)
    return ml_service.benchmark_metrics

@router.get("/blind-spots", response_model=List[NarrativeBlindSpotItem])
async def get_narrative_blind_spots():
    articles = db_manager.get_all_articles()
    return EnhancementsService.detect_narrative_blind_spots(articles)

@router.get("/convergence", response_model=List[StoryClusterView])
async def get_story_convergence():
    articles = db_manager.get_all_articles()
    return EnhancementsService.cluster_stories_semantically(articles)

@router.get("/echo-chamber", response_model=List[EchoChamberConsensusItem])
async def get_echo_chamber_consensus():
    """
    NEW FEATURE: Echo-Chamber & Cross-Source Consensus Index (ECCI).
    """
    articles = db_manager.get_all_articles()
    return EnhancementsService.compute_echo_chamber_consensus(articles)

@router.get("/alerts", response_model=List[ActiveBiasAlert])
async def get_active_bias_alerts(alarmist_threshold: float = 60.0, min_entropy: float = 0.65):
    """
    NEW FEATURE: Custom Bias Alert Rules & Threshold Monitor.
    """
    articles = db_manager.get_all_articles()
    rules = [
        {"name": "Severe Alarmism Surge Rule", "threshold_type": "alarmist_score", "threshold_value": alarmist_threshold, "operator": ">", "severity": "High", "enabled": True},
        {"name": "Niche Tunnel-Vision / Low Entropy Rule", "threshold_type": "min_entropy", "threshold_value": min_entropy, "operator": "<", "severity": "Medium", "enabled": True}
    ]
    return EnhancementsService.evaluate_bias_alert_rules(articles, rules)

@router.get("/drift", response_model=LongitudinalDriftResponse)
async def get_longitudinal_drift():
    articles = db_manager.get_all_articles()
    return EnhancementsService.calculate_longitudinal_drift(articles)

@router.get("/credibility-matrix", response_model=List[SourceCredibilityQuadrantItem])
async def get_credibility_matrix():
    """
    NEW FEATURE 4: Source Credibility vs. Bias Quadrant Matrix.
    """
    articles = db_manager.get_all_articles()
    entropies = StatsEngine.calculate_source_entropies(articles)
    return EnhancementsService.compute_credibility_matrix(articles, entropies)

@router.get("/regional-gaps")
async def get_regional_narrative_gaps():
    """Dataset-derived regional narrative gaps: the same incident covered by outlets from different home regions."""
    articles = db_manager.get_all_articles()
    return incident_matcher.regional_gap_summary(articles)

@router.get("/regional-corpus")
async def get_corpus_regional_summary():
    """
    Real corpus-derived regional coverage breakdown across all active articles.
    """
    articles = db_manager.get_all_articles()
    return EnhancementsService.compute_corpus_regional_summary(articles)

@router.get("/heatmaps")
async def get_heatmap_matrices():
    articles = db_manager.get_all_articles()
    from collections import Counter
    source_counts = Counter(a.get("source", "Unknown") for a in articles)
    sources = [src for src, _ in source_counts.most_common(20)]

    attack_cols = list(ATTACK_TYPES)
    if any(a.get("attack_type") == "Unspecified" for a in articles):
        attack_cols.append("Unspecified")

    def build_matrix(feature_list, feature_name):
        matrix = []
        for s in sources:
            s_arts = [a for a in articles if a.get("source") == s]
            row = {"source": s, "total": len(s_arts)}
            for item in feature_list:
                row[str(item)] = sum(1 for a in s_arts if str(a.get(feature_name)) == str(item))
            matrix.append(row)
        return matrix

    return {
        "sources": sources,
        "attack_type_heatmap": {
            "columns": attack_cols,
            "data": build_matrix(attack_cols, "attack_type")
        },
        "industry_heatmap": {
            "columns": INDUSTRIES,
            "data": build_matrix(INDUSTRIES, "affected_industry")
        },
        "location_heatmap": {
            "columns": REGIONS,
            "data": build_matrix(REGIONS, "location")
        },
        "significance_heatmap": {
            "columns": [0, 1, 2, 3, 4, 5],
            "data": build_matrix([0, 1, 2, 3, 4, 5], "significance_score")
        }
    }
