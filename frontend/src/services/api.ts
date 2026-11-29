import {
  LiveAnalysisResponse,
  ChiSquareTestItem,
  ShannonEntropyItem,
  KLDivergenceItem,
  BayesianInferenceResponse,
  MLBenchmarkResponse,
  NarrativeBlindSpotItem,
  StoryClusterView,
  LongitudinalDriftResponse,
  HeatmapMatrix,
  ArticleItem,
  SourceCredibilityQuadrantItem,
  RegionalNarrativeGapIncident,
  AuditBriefResponse,
  MultilingualAnalysisResponse,
  NeutralRewriteResponse,
  EchoChamberConsensusItem,
  ActiveBiasAlert,
  RSSFeedIngestResponse
} from '../types/bias';

// eslint-disable-next-line @typescript-eslint/no-explicit-any
const API_BASE = (import.meta as any).env?.VITE_API_URL ? `${(import.meta as any).env.VITE_API_URL}/api` : '/api';

export const api = {
  async getHealth() {
    const res = await fetch(`${API_BASE}/health`);
    if (!res.ok) throw new Error('Health check failed');
    return res.json();
  },

  async analyzeContent(inputType: 'url' | 'text' | 'social', content: string, customSource?: string): Promise<LiveAnalysisResponse> {
    const res = await fetch(`${API_BASE}/analyze`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        input_type: inputType,
        content,
        custom_source: customSource
      })
    });
    if (!res.ok) {
      const err = await res.json().catch(() => ({ detail: 'Failed to analyze content' }));
      throw new Error(err.detail || 'Analysis error');
    }
    return res.json();
  },

  async getArticles(limit = 100): Promise<ArticleItem[]> {
    const res = await fetch(`${API_BASE}/analyze/articles?limit=${limit}`);
    if (!res.ok) throw new Error('Failed to fetch articles');
    return res.json();
  },

  async getChiSquare(): Promise<ChiSquareTestItem[]> {
    const res = await fetch(`${API_BASE}/analytics/chi-square`);
    if (!res.ok) throw new Error('Failed to fetch Chi-Square test data');
    return res.json();
  },

  async getEntropy(): Promise<ShannonEntropyItem[]> {
    const res = await fetch(`${API_BASE}/analytics/entropy`);
    if (!res.ok) throw new Error('Failed to fetch Shannon entropy data');
    return res.json();
  },

  async getKLDivergence(dimension = 'attack_type'): Promise<KLDivergenceItem[]> {
    const res = await fetch(`${API_BASE}/analytics/kl-divergence?dimension=${dimension}`);
    if (!res.ok) throw new Error('Failed to fetch KL divergence');
    return res.json();
  },

  async getBayesian(priorMode = 'empirical'): Promise<BayesianInferenceResponse> {
    const res = await fetch(`${API_BASE}/analytics/bayesian?prior_mode=${priorMode}`);
    if (!res.ok) throw new Error('Failed to fetch Bayesian inference posteriors');
    return res.json();
  },

  async simulateBayesian(priorMode: string, customPriors?: Record<string, number>, simulatedArticles?: any[]): Promise<BayesianInferenceResponse> {
    const res = await fetch(`${API_BASE}/analytics/bayesian/simulate`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        prior_mode: priorMode,
        custom_priors: customPriors,
        simulated_articles: simulatedArticles || []
      })
    });
    if (!res.ok) throw new Error('Failed to simulate Bayesian update');
    return res.json();
  },

  async getMLBenchmark(): Promise<MLBenchmarkResponse> {
    const res = await fetch(`${API_BASE}/analytics/ml-benchmark`);
    if (!res.ok) throw new Error('Failed to fetch ML benchmark metrics');
    return res.json();
  },

  async getBlindSpots(): Promise<NarrativeBlindSpotItem[]> {
    const res = await fetch(`${API_BASE}/analytics/blind-spots`);
    if (!res.ok) throw new Error('Failed to fetch narrative blind spots');
    return res.json();
  },

  async getConvergence(): Promise<StoryClusterView[]> {
    const res = await fetch(`${API_BASE}/analytics/convergence`);
    if (!res.ok) throw new Error('Failed to fetch story convergence clusters');
    return res.json();
  },

  async getDrift(): Promise<LongitudinalDriftResponse> {
    const res = await fetch(`${API_BASE}/analytics/drift`);
    if (!res.ok) throw new Error('Failed to fetch longitudinal drift');
    return res.json();
  },

  async getHeatmaps(): Promise<HeatmapMatrix> {
    const res = await fetch(`${API_BASE}/analytics/heatmaps`);
    if (!res.ok) throw new Error('Failed to fetch heatmap data');
    return res.json();
  },

  async getCredibilityMatrix(): Promise<SourceCredibilityQuadrantItem[]> {
    const res = await fetch(`${API_BASE}/analytics/credibility-matrix`);
    if (!res.ok) throw new Error('Failed to fetch credibility matrix');
    return res.json();
  },

  async getRegionalGaps(): Promise<RegionalNarrativeGapIncident[]> {
    const res = await fetch(`${API_BASE}/analytics/regional-gaps`);
    if (!res.ok) throw new Error('Failed to fetch regional narrative gaps');
    return res.json();
  },

  async getAuditBrief(): Promise<AuditBriefResponse> {
    const res = await fetch(`${API_BASE}/recommendations/audit-brief`);
    if (!res.ok) throw new Error('Failed to fetch audit brief');
    return res.json();
  },

  async getRecommendations(source = 'CNN Tech') {
    const res = await fetch(`${API_BASE}/recommendations/balanced?source=${encodeURIComponent(source)}`);
    if (!res.ok) throw new Error('Failed to fetch balanced recommendations');
    return res.json();
  },

  getAuditBriefMarkdownUrl(): string {
    return `${API_BASE}/recommendations/audit-brief/markdown`;
  },

  async analyzeMultilingual(text_or_url: string, expected_language?: string): Promise<MultilingualAnalysisResponse> {
    const res = await fetch(`${API_BASE}/analyze/multilingual`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ text_or_url, expected_language })
    });
    if (!res.ok) throw new Error('Failed to analyze multilingual text');
    return res.json();
  },

  async rewriteNeutral(headline: string, content: string, source_domain?: string): Promise<NeutralRewriteResponse> {
    const res = await fetch(`${API_BASE}/analyze/rewrite`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ headline, content, source_domain })
    });
    if (!res.ok) throw new Error('Failed to generate neutral rewrite');
    return res.json();
  },

  async getEchoChamber(): Promise<EchoChamberConsensusItem[]> {
    const res = await fetch(`${API_BASE}/analytics/echo-chamber`);
    if (!res.ok) throw new Error('Failed to fetch echo-chamber consensus metrics');
    return res.json();
  },

  async getBiasAlerts(alarmist_threshold = 60, min_entropy = 0.65): Promise<ActiveBiasAlert[]> {
    const res = await fetch(`${API_BASE}/analytics/alerts?alarmist_threshold=${alarmist_threshold}&min_entropy=${min_entropy}`);
    if (!res.ok) throw new Error('Failed to fetch active bias alerts');
    return res.json();
  },

  async harvestRSS(feed_url?: string, max_items = 10): Promise<RSSFeedIngestResponse> {
    const res = await fetch(`${API_BASE}/recommendations/harvest-rss`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ feed_url, max_items })
    });
    if (!res.ok) throw new Error('Failed to harvest RSS feed');
    return res.json();
  },

  getExportCsvUrl(): string {
    return `${API_BASE}/recommendations/export/csv`;
  },

  getExportJsonUrl(): string {
    return `${API_BASE}/recommendations/export/json`;
  }
};
