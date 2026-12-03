from pydantic import BaseModel, Field
from typing import List, Dict, Optional, Any, Union, Literal
from datetime import datetime

class ArticleItem(BaseModel):
    id: str
    title: str
    source: str
    source_domain: str
    url: Optional[str] = None
    publication_date: str
    quarter: str
    attack_type: str
    affected_industry: str
    location: str
    country: Optional[str] = "International"
    significance_score: int = Field(ge=0, le=5)
    framing: str  # "Sensational/Alarmist" | "Technical/Substantive" | "Balanced/Neutral"
    alarmist_score: float = Field(ge=0, le=100)
    technical_score: float = Field(ge=0, le=100)
    cve_ids: List[str] = []
    story_cluster: Optional[str] = None
    cluster_topic: Optional[str] = None
    summary: Optional[str] = None
    word_count: Optional[int] = 500
    sentiment_score: Optional[float] = 0.0
    language: Optional[str] = "en"

class LiveAnalysisRequest(BaseModel):
    input_type: Literal["url", "text", "social"] = Field(default="text", description="'url', 'text', or 'social'")
    content: str = Field(min_length=10, max_length=30_000, description="URL or raw cybersecurity article / post text")
    custom_source: Optional[str] = Field(default=None, max_length=255)
    run_llm: bool = Field(default=True, description="Run optional generative LLM extraction alongside primary trained ML models")

class FeatureAttribution(BaseModel):
    feature: str
    weight: float
    direction: str  # "push_sensational", "push_technical", or attack type label
    category: str

class LiveAnalysisResponse(BaseModel):
    extracted_title: str
    source_domain: str
    detected_source: str
    attack_type: str
    attack_type_confidence: float
    ml_predicted_attack_type: Optional[str] = None
    ml_confidence: Optional[float] = None
    ml_class_probabilities: Optional[Dict[str, float]] = None
    affected_industry: str
    location: str
    country: str
    significance_score: int
    significance_raw: Optional[float] = None
    significance_method: str = "tfidf_ridge_regression"
    cve_ids: List[str]
    framing: str
    alarmist_score: float
    technical_score: float
    ssti_quadrant: str  # e.g., "Clickbait Alarmism", "Technical Intel", "Balanced Reporting"
    sentiment_score: float
    sentiment_label: Optional[str] = None
    sentiment_confidence: Optional[float] = None
    sentiment_model: Optional[str] = None
    sentiment_method: Optional[str] = None
    alarmist_cues: List[str]
    technical_cues: List[str]
    shap_attributions: List[FeatureAttribution]
    explanation_method: str = "shap.LinearExplainer"
    source_entropy_context: Optional[Dict[str, Any]] = None
    bias_4d_context: Optional[Dict[str, Any]] = None
    divergence_flag: Optional[str] = None
    counter_narrative_sources: List[Dict[str, Any]] = []
    inference_provider: str = "rule_based"
    inference_model: Optional[str] = None
    inference_disclosure: str = "Rule-based prototype extraction; not an LLM result."
    llm_attack_type: Optional[str] = None
    llm_affected_industry: Optional[str] = None
    llm_summary: Optional[str] = None
    attack_type_source: Optional[str] = None
    ml_affected_industry: Optional[str] = None
    ml_industry_confidence: Optional[float] = None
    affected_industry_source: Optional[str] = None
    hybrid_disclosure: Optional[str] = None
    explanation_target_class: Optional[str] = None
    ner_provider: str = "heuristic"
    ner_model: Optional[str] = None
    ner_locations: List[Dict[str, Any]] = []
    scoring_method: str = "heuristic_rubric"
    scoring_disclosure: str = "Significance, sentiment, and framing disclosures."

class ChiSquareTestItem(BaseModel):
    feature: str
    chi2_statistic: float
    p_value: float
    degrees_of_freedom: int
    sample_size: Optional[int] = None
    cramers_v: Optional[float] = None
    effect_size_label: Optional[str] = None
    contingency_table: Dict[str, Dict[Union[str, int], int]]
    reject_null: bool
    interpretation: str
    expected_frequency_min: Optional[float] = None
    expected_cells_below_five: Optional[int] = None
    expected_cells_total: Optional[int] = None
    assumptions_met: Optional[bool] = None
    collapsed_diagnostics: Optional[Dict[str, Any]] = None

class ShannonEntropyItem(BaseModel):
    source: str
    source_domain: str
    article_count: int
    entropy_attack: float
    entropy_industry: float
    entropy_location: float
    composite_entropy: float
    composite_normalized_entropy: float
    confidence_interval: Optional[List[float]] = None  # [lower_bound, upper_bound] via bootstrap
    category: str  # "High Diversity / Generalist", "Moderate", "Niche / Specialized"
    attack_distribution: Dict[str, float]

class KLDivergenceItem(BaseModel):
    source_a: str
    source_b: str
    kl_divergence: float
    jensen_shannon_distance: float
    confidence_interval: Optional[List[float]] = None  # [lower_bound, upper_bound] via bootstrap
    sample_sizes: Optional[List[int]] = None
    dimension: str
    interpretation: str

class BayesianInferenceResponse(BaseModel):
    prior_mode: str
    prior_distribution: Dict[str, float]
    source_conditional_posteriors: Dict[str, Dict[str, float]]
    high_significance_posteriors: Dict[str, float]
    sample_size: int

class BayesianSimulateRequest(BaseModel):
    prior_mode: str = "empirical"  # "uniform", "empirical", or "custom"
    custom_priors: Optional[Dict[str, float]] = None
    simulated_articles: List[Dict[str, Any]] = []

class MLBenchmarkModelMetrics(BaseModel):
    accuracy: float
    precision_macro: float
    recall_macro: float
    f1_macro: float
    f1_weighted: Optional[float] = None
    support: Optional[Dict[str, int]] = None
    confusion_matrix: Optional[List[List[int]]] = None
    per_class_f1: Dict[str, float]
    per_class_precision: Optional[Dict[str, float]] = None
    per_class_recall: Optional[Dict[str, float]] = None
    validation_accuracy: Optional[float] = None
    validation_f1_macro: Optional[float] = None


class MLBenchmarkResponse(BaseModel):
    target_variable: str
    train_set_size: Optional[int] = None
    validation_set_size: Optional[int] = None
    test_set_size: int
    corpus_size: Optional[int] = None
    labeled_samples: Optional[int] = None
    feature_scope: Optional[str] = None
    random_seed: Optional[int] = None
    artifact_path: Optional[str] = None
    class_labels: Optional[List[str]] = None
    leakage_checks: Optional[Dict[str, bool]] = None
    temporal_eval: Optional[Dict[str, Any]] = None
    models: Dict[str, MLBenchmarkModelMetrics]
    top_features_per_class: Dict[str, List[Dict[str, Any]]]
    global_shap_importance: Optional[Dict[str, List[Dict[str, Any]]]] = None
    limitations: Optional[str] = None

class NarrativeBlindSpotItem(BaseModel):
    source: str
    source_domain: str
    article_count: int
    over_reported: List[Dict[str, Any]]
    under_reported: List[Dict[str, Any]]
    blind_spot_severity: str
    primary_bias: str

class StoryClusterView(BaseModel):
    cluster_id: str
    topic: str
    primary_attack: str
    primary_industry: str
    consensus_significance: float
    significance_spread: float
    divergence_score: float  # 0 to 100
    outlets_count: int
    outlets: List[Dict[str, Any]]

class LongitudinalDriftResponse(BaseModel):
    quarters: List[str]
    quarter_article_counts: Optional[List[int]] = None
    attack_trends: Dict[str, List[float]]  # attack_type -> list of counts or %
    industry_trends: Optional[Dict[str, List[int]]] = None
    location_trends: Optional[Dict[str, List[int]]] = None
    significance_trends: Optional[List[float]] = None
    corpus_jsd_drift: Optional[List[Dict[str, Any]]] = None
    source_drift: Dict[str, List[Dict[str, Any]]]  # source -> list of quarter stats


class BiasDimensionDetail(BaseModel):
    jsd_vs_corpus: float
    kl_vs_corpus: float
    bias_score_0_100: float
    normalized_entropy: float
    top_category: str
    top_share_pct: float


class Source4DBiasScorecard(BaseModel):
    source: str
    source_domain: str
    article_count: int
    sparse_source: bool
    uncertainty_note: str
    bias_index_4d: float
    mean_significance: float
    corpus_mean_significance: float
    significance_delta: float
    significance_se: Optional[float] = None
    location_bias: BiasDimensionDetail
    significance_bias: BiasDimensionDetail
    attack_type_bias: BiasDimensionDetail
    industry_bias: BiasDimensionDetail


class FourDimensionalBiasResponse(BaseModel):
    corpus_size: int
    corpus_mean_significance: float
    sources_evaluated: int
    reference_distributions: Dict[str, Dict[str, float]]
    methodology_note: str
    sources: List[Source4DBiasScorecard]

class BalancedRecommendationResponse(BaseModel):
    analyzed_source: str
    source_specialization: str
    recommended_balanced_outlets: List[Dict[str, Any]]
    recommended_counter_angles: List[Dict[str, Any]]

# NEW PRO SCHEMAS

class SourceCredibilityQuadrantItem(BaseModel):
    source: str
    source_domain: str
    diversity_score: float  # 0-100 (Shannon Entropy scaled)
    technical_depth: float  # 0-100 (Avg technical substance)
    statistical_skew: float # 0-100 (Deviation from uniform/corpus baseline)
    alarmist_score: float   # 0-100
    article_count: int
    quadrant: str           # "Authoritative Technical Intel", "Specialized Technical Authority", "Generalist Mainstream", "Sensational Clickbait Skew"
    credibility_tier: str   # "Tier 1: High-Fidelity Intel", "Tier 2: Specialized Deep", "Tier 3: Broad Wire", "Tier 4: Clickbait Skew"
    summary: str

class RegionalNarrativeCoverage(BaseModel):
    outlet: str
    language: str
    region: str
    headline: str
    translated_headline: Optional[str] = None
    framing: str
    key_angle: str
    alarmist_score: float
    technical_score: float

class RegionalNarrativeGapIncident(BaseModel):
    incident_id: str
    title: str
    date: str
    threat_actor: str
    consensus_attack: str
    narrative_gap_score: float  # 0-100
    key_discrepancy: str
    western_coverage: RegionalNarrativeCoverage
    regional_coverage: RegionalNarrativeCoverage

class AuditBriefResponse(BaseModel):
    brief_id: str
    generated_at: str
    title: str
    executive_summary: str
    markdown_content: str
    key_metrics: Dict[str, Any]

# ADVANCED NOVELTY EXTENSIONS SCHEMAS

class MultilingualAnalysisRequest(BaseModel):
    text_or_url: str = Field(min_length=10, max_length=30_000, description="Non-English or regional cybersecurity text / URL")
    source_name: Optional[str] = Field(default="Regional Submission", max_length=255)
    expected_language: Optional[str] = Field(default=None, max_length=12)  # e.g. "zh", "ru", "es", "hi", "te", "de"

class MultilingualAnalysisResponse(BaseModel):
    detected_language: str
    language_name: str
    confidence: float
    original_text_snippet: str
    translated_english_text: str
    translation_method: str = "native_english"
    extracted_attack_type: str
    affected_industry: str
    location: str
    country: Optional[str] = None
    ner_provider: str = "unavailable"
    ner_locations: List[Dict[str, Any]] = []
    significance_score: int
    sentiment_score: Optional[float] = None
    sentiment_label: Optional[str] = None
    sentiment_model: Optional[str] = None
    regional_framing: str
    regional_alarmist_score: float
    regional_technical_score: float
    western_baseline_gap_score: Optional[float] = None
    western_corpus_baseline_alarmist: Optional[float] = None
    framing_discrepancy_explanation: str
    cve_ids: List[str]
    inference_provider: str = "rule_based"


class SocialPostInput(BaseModel):
    platform: str = Field(default="X/Reddit", max_length=40)
    author: str = Field(default="community_user", max_length=80)
    text: str = Field(min_length=5, max_length=5000)


class SocialAnalysisRequest(BaseModel):
    posts: List[SocialPostInput] = Field(default_factory=list, max_length=25)
    reddit_rss_url: Optional[str] = Field(default=None, max_length=2048)
    use_sample_fixture: bool = False


class SocialAnalysisResponse(BaseModel):
    source_mode: str
    api_disclosure: str
    posts_analyzed: int
    aggregate_metrics: Dict[str, Any]
    posts: List[Dict[str, Any]]

class NeutralRewriteRequest(BaseModel):
    headline: str = Field(min_length=3, max_length=500)
    content: str = Field(min_length=10, max_length=30_000)
    source_domain: Optional[str] = Field(default="input-article.com", max_length=255)

class NeutralRewriteResponse(BaseModel):
    original_headline: str
    neutralized_headline: str
    original_summary: str
    neutralized_technical_summary: str
    verified_facts: Dict[str, Any]  # attack_type, industry, location, significance, CVEs
    hype_words_removed: List[str]
    before_alarmist_score: float
    after_alarmist_score: float
    before_technical_score: float
    after_technical_score: float
    bias_reduction_pct: float
    explanation: str

class EchoChamberConsensusItem(BaseModel):
    incident_id: str
    incident_title: str
    echo_chamber_risk: float  # 0 to 100 (high = groupthink / single narrative echo)
    consensus_score: float    # 0 to 100 (high = healthy cross-source factual alignment)
    status: str               # "Healthy Consensus", "Moderate Echo Risk", "Severe Echo Chamber"
    reporting_outlets_count: int
    attack_label_entropy: float
    severity_variance: float
    framing_variance: float
    dominant_narrative: str
    alternative_angles: List[str]
    recommendation: str

class BiasAlertRule(BaseModel):
    rule_id: str
    name: str
    threshold_type: str  # "alarmist_score", "min_entropy", "significance_disparity", "ssti_quadrant"
    operator: str        # ">", "<", "=="
    threshold_value: float
    severity: str        # "High", "Medium", "Critical"
    enabled: bool = True

class ActiveBiasAlert(BaseModel):
    alert_id: str
    timestamp: str
    rule_name: str
    severity: str
    triggered_by: str   # source or article title
    current_value: float
    threshold_value: float
    message: str
    action_item: str

class RSSFeedIngestRequest(BaseModel):
    feed_url: Optional[str] = Field(default=None, max_length=2048)
    max_items: int = Field(default=10, ge=1, le=20)
    auto_recalculate: bool = True

class RSSFeedIngestResponse(BaseModel):
    status: str
    items_fetched: int
    new_articles_added: int
    total_corpus_size: int
    feed_source: str
    recalculated_metrics: Dict[str, Any]

