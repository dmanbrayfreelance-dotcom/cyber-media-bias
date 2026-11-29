export interface ArticleItem {
  id: string;
  title: string;
  source: string;
  source_domain: string;
  url?: string;
  publication_date: string;
  quarter: string;
  attack_type: string;
  affected_industry: string;
  location: string;
  country?: string;
  significance_score: number;
  framing: 'Sensational/Alarmist' | 'Technical/Substantive' | 'Balanced/Neutral';
  alarmist_score: number;
  technical_score: number;
  cve_ids: string[];
  story_cluster?: string;
  cluster_topic?: string;
  summary?: string;
  word_count?: number;
  sentiment_score?: number;
  language?: string;
}

export interface FeatureAttribution {
  feature: string;
  weight: number;
  direction: string;
  category: string;
}

export interface LiveAnalysisResponse {
  extracted_title: string;
  source_domain: string;
  detected_source: string;
  attack_type: string;
  attack_type_confidence: number;
  affected_industry: string;
  location: string;
  country: string;
  significance_score: number;
  cve_ids: string[];
  framing: string;
  alarmist_score: number;
  technical_score: number;
  ssti_quadrant: string;
  sentiment_score: number;
  alarmist_cues: string[];
  technical_cues: string[];
  shap_attributions: FeatureAttribution[];
  source_entropy_context?: {
    source: string;
    composite_normalized_entropy: number;
    category: string;
    top_attack_bias: string;
  };
  divergence_flag?: string;
  counter_narrative_sources: Array<{
    source: string;
    source_domain: string;
    reason: string;
    composite_entropy: number;
    coverage_highlight: string;
  }>;
}

export interface ChiSquareTestItem {
  feature: string;
  chi2_statistic: number;
  p_value: number;
  degrees_of_freedom: number;
  contingency_table: Record<string, Record<string, number>>;
  reject_null: boolean;
  interpretation: string;
}

export interface ShannonEntropyItem {
  source: string;
  source_domain: string;
  article_count: number;
  entropy_attack: number;
  entropy_industry: number;
  entropy_location: number;
  composite_entropy: number;
  composite_normalized_entropy: number;
  confidence_interval?: [number, number];
  category: string;
  attack_distribution: Record<string, number>;
}

export interface KLDivergenceItem {
  source_a: string;
  source_b: string;
  kl_divergence: number;
  jensen_shannon_distance: number;
  confidence_interval?: [number, number];
  dimension: string;
  interpretation: string;
}

export interface BayesianInferenceResponse {
  prior_mode: string;
  prior_distribution: Record<string, number>;
  source_conditional_posteriors: Record<string, Record<string, number>>;
  high_significance_posteriors: Record<string, number>;
  sample_size: number;
}

export interface MLBenchmarkModelMetrics {
  accuracy: number;
  precision_macro: number;
  recall_macro: number;
  f1_macro: number;
  per_class_f1: Record<string, number>;
}

export interface MLBenchmarkResponse {
  target_variable: string;
  test_set_size: number;
  models: Record<string, MLBenchmarkModelMetrics>;
  top_features_per_class: Record<string, Array<{ word: string; weight: number }>>;
}

export interface NarrativeBlindSpotItem {
  source: string;
  source_domain: string;
  article_count: number;
  over_reported: Array<{
    topic: string;
    observed_pct: number;
    baseline_pct: number;
    delta_pct: number;
    description: string;
  }>;
  under_reported: Array<{
    topic: string;
    observed_pct: number;
    baseline_pct: number;
    delta_pct: number;
    description: string;
  }>;
  blind_spot_severity: 'High' | 'Medium' | 'Low';
  primary_bias: string;
}

export interface StoryClusterView {
  cluster_id: string;
  topic: string;
  primary_attack: string;
  primary_industry: string;
  consensus_significance: number;
  significance_spread: number;
  divergence_score: number;
  outlets_count: number;
  outlets: Array<{
    source: string;
    source_domain: string;
    title: string;
    significance_score: number;
    framing: string;
    alarmist_score: number;
    technical_score: number;
    url?: string;
  }>;
}

export interface LongitudinalDriftResponse {
  quarters: string[];
  attack_trends: Record<string, number[]>;
  source_drift: Record<string, Array<{
    quarter: string;
    articles_count: number;
    avg_alarmist_score: number;
    avg_technical_score: number;
    avg_significance: number;
  }>>;
}

export interface HeatmapMatrix {
  sources: string[];
  attack_type_heatmap: {
    columns: string[];
    data: Array<{ source: string; total: number; [key: string]: any }>;
  };
  industry_heatmap: {
    columns: string[];
    data: Array<{ source: string; total: number; [key: string]: any }>;
  };
  location_heatmap: {
    columns: string[];
    data: Array<{ source: string; total: number; [key: string]: any }>;
  };
  significance_heatmap: {
    columns: number[];
    data: Array<{ source: string; total: number; [key: string]: any }>;
  };
}

export interface SourceCredibilityQuadrantItem {
  source: string;
  source_domain: string;
  diversity_score: number;
  technical_depth: number;
  statistical_skew: number;
  alarmist_score: number;
  article_count: number;
  quadrant: string;
  credibility_tier: string;
  summary: string;
}

export interface RegionalNarrativeCoverage {
  outlet: string;
  language: string;
  region: string;
  headline: string;
  translated_headline?: string;
  framing: string;
  key_angle: string;
  alarmist_score: number;
  technical_score: number;
}

export interface RegionalNarrativeGapIncident {
  incident_id: string;
  title: string;
  date: string;
  threat_actor: string;
  consensus_attack: string;
  narrative_gap_score: number;
  key_discrepancy: string;
  western_coverage: RegionalNarrativeCoverage;
  regional_coverage: RegionalNarrativeCoverage;
}

export interface AuditBriefResponse {
  brief_id: string;
  generated_at: string;
  title: string;
  executive_summary: string;
  markdown_content: string;
  key_metrics: Record<string, any>;
}

export interface MultilingualAnalysisResponse {
  detected_language: string;
  language_name: string;
  confidence: number;
  original_text_snippet: string;
  translated_english_text: string;
  extracted_attack_type: string;
  affected_industry: string;
  location: string;
  significance_score: number;
  regional_framing: string;
  regional_alarmist_score: number;
  regional_technical_score: number;
  western_baseline_gap_score: number;
  framing_discrepancy_explanation: string;
  cve_ids: string[];
}

export interface NeutralRewriteResponse {
  original_headline: string;
  neutralized_headline: string;
  original_summary: string;
  neutralized_technical_summary: string;
  verified_facts: {
    attack_type: string;
    affected_industry: string;
    location: string;
    significance_score: number;
    cve_ids: string[];
  };
  hype_words_removed: string[];
  before_alarmist_score: number;
  after_alarmist_score: number;
  before_technical_score: number;
  after_technical_score: number;
  bias_reduction_pct: number;
  explanation: string;
}

export interface EchoChamberConsensusItem {
  incident_id: string;
  incident_title: string;
  echo_chamber_risk: number;
  consensus_score: number;
  status: string;
  reporting_outlets_count: number;
  attack_label_entropy: number;
  severity_variance: number;
  framing_variance: number;
  dominant_narrative: string;
  alternative_angles: string[];
  recommendation: string;
}

export interface ActiveBiasAlert {
  alert_id: string;
  timestamp: string;
  rule_name: string;
  severity: string;
  triggered_by: string;
  current_value: number;
  threshold_value: number;
  message: string;
  action_item: string;
}

export interface RSSFeedIngestResponse {
  status: string;
  items_fetched: number;
  new_articles_added: number;
  total_corpus_size: number;
  feed_source: string;
  recalculated_metrics: {
    total_articles: number;
    top_source_entropy: number;
    active_sources_count: number;
  };
}
