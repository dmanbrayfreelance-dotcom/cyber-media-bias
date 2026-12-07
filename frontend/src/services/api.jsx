// eslint-disable-next-line @typescript-eslint/no-explicit-any
const API_BASE = import.meta.env?.VITE_API_URL ? `${import.meta.env.VITE_API_URL}/api` : '/api';
export const api = {
    async getHealth() {
        const res = await fetch(`${API_BASE}/health`);
        if (!res.ok)
            throw new Error('Health check failed');
        return res.json();
    },
    async analyzeContent(inputType, content, customSource) {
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
    async getArticles(limit = 100) {
        const res = await fetch(`${API_BASE}/analyze/articles?limit=${limit}`);
        if (!res.ok)
            throw new Error('Failed to fetch articles');
        return res.json();
    },
    async getChiSquare() {
        const res = await fetch(`${API_BASE}/analytics/chi-square`);
        if (!res.ok)
            throw new Error('Failed to fetch Chi-Square test data');
        return res.json();
    },
    async getEntropy() {
        const res = await fetch(`${API_BASE}/analytics/entropy`);
        if (!res.ok)
            throw new Error('Failed to fetch Shannon entropy data');
        return res.json();
    },
    async getKLDivergence(dimension = 'attack_type') {
        const res = await fetch(`${API_BASE}/analytics/kl-divergence?dimension=${dimension}`);
        if (!res.ok)
            throw new Error('Failed to fetch KL divergence');
        return res.json();
    },
    async getBayesian(priorMode = 'empirical') {
        const res = await fetch(`${API_BASE}/analytics/bayesian?prior_mode=${priorMode}`);
        if (!res.ok)
            throw new Error('Failed to fetch Bayesian inference posteriors');
        return res.json();
    },
    async simulateBayesian(priorMode, customPriors, simulatedArticles) {
        const res = await fetch(`${API_BASE}/analytics/bayesian/simulate`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                prior_mode: priorMode,
                custom_priors: customPriors,
                simulated_articles: simulatedArticles || []
            })
        });
        if (!res.ok) {
            const err = await res.json().catch(() => ({}));
            throw new Error(err.detail || 'Failed to simulate Bayesian update');
        }
        return res.json();
    },
    async getMLBenchmark() {
        const res = await fetch(`${API_BASE}/analytics/ml-benchmark`);
        if (!res.ok)
            throw new Error('Failed to fetch ML benchmark metrics');
        return res.json();
    },
    async getReportingTendency() {
        const res = await fetch(`${API_BASE}/analytics/reporting-tendency`);
        if (!res.ok)
            throw new Error('Failed to fetch reporting-tendency model');
        return res.json();
    },
    async explainReportingTendency(sourceDomain, location, significance) {
        const q = new URLSearchParams({ source_domain: sourceDomain, location, significance: String(significance) });
        const res = await fetch(`${API_BASE}/analytics/reporting-tendency/explain?${q.toString()}`);
        if (!res.ok)
            throw new Error('Failed to explain reporting tendency');
        return res.json();
    },
    async getIncidentMatches(params) {
        const q = new URLSearchParams(params);
        const res = await fetch(`${API_BASE}/recommendations/incident-matches?${q.toString()}`);
        if (!res.ok)
            throw new Error('Failed to fetch incident matches');
        return res.json();
    },
    async getBlindSpots() {
        const res = await fetch(`${API_BASE}/analytics/blind-spots`);
        if (!res.ok)
            throw new Error('Failed to fetch narrative blind spots');
        return res.json();
    },
    async getConvergence() {
        const res = await fetch(`${API_BASE}/analytics/convergence`);
        if (!res.ok)
            throw new Error('Failed to fetch story convergence clusters');
        return res.json();
    },
    async getDrift() {
        const res = await fetch(`${API_BASE}/analytics/drift`);
        if (!res.ok)
            throw new Error('Failed to fetch longitudinal drift');
        return res.json();
    },
    async getHeatmaps() {
        const res = await fetch(`${API_BASE}/analytics/heatmaps`);
        if (!res.ok)
            throw new Error('Failed to fetch heatmap data');
        return res.json();
    },
    async getBias4D(minArticles = 5) {
        const res = await fetch(`${API_BASE}/analytics/bias-4d?min_articles=${minArticles}`);
        if (!res.ok)
            throw new Error('Failed to fetch 4D bias scorecards');
        return res.json();
    },
    async getRegionalCorpus() {
        const res = await fetch(`${API_BASE}/analytics/regional-corpus`);
        if (!res.ok)
            throw new Error('Failed to fetch corpus regional breakdown');
        return res.json();
    },
    async analyzeSocial(payload) {
        const res = await fetch(`${API_BASE}/analyze/social`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(payload || {})
        });
        if (!res.ok) {
            const err = await res.json().catch(() => ({ detail: 'Failed to analyze social feed' }));
            throw new Error(err.detail || 'Social analysis error');
        }
        return res.json();
    },
    async getCredibilityMatrix() {
        const res = await fetch(`${API_BASE}/analytics/credibility-matrix`);
        if (!res.ok)
            throw new Error('Failed to fetch credibility matrix');
        return res.json();
    },
    async getRegionalGaps() {
        const res = await fetch(`${API_BASE}/analytics/regional-gaps`);
        if (!res.ok)
            throw new Error('Failed to fetch regional narrative gaps');
        return res.json();
    },
    async getAuditBrief() {
        const res = await fetch(`${API_BASE}/recommendations/audit-brief`);
        if (!res.ok)
            throw new Error('Failed to fetch audit brief');
        return res.json();
    },
    async getRecommendations(source = 'CNN Tech') {
        const res = await fetch(`${API_BASE}/recommendations/balanced?source=${encodeURIComponent(source)}`);
        if (!res.ok)
            throw new Error('Failed to fetch balanced recommendations');
        return res.json();
    },
    getAuditBriefMarkdownUrl() {
        return `${API_BASE}/recommendations/audit-brief/markdown`;
    },
    async analyzeMultilingual(text_or_url, expected_language) {
        const res = await fetch(`${API_BASE}/analyze/multilingual`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ text_or_url, expected_language })
        });
        if (!res.ok) {
            const err = await res.json().catch(() => ({}));
            throw new Error(err.detail || 'Failed to analyze multilingual text');
        }
        return res.json();
    },
    async rewriteNeutral(headline, content, source_domain) {
        const res = await fetch(`${API_BASE}/analyze/rewrite`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ headline, content, source_domain })
        });
        if (!res.ok) {
            const err = await res.json().catch(() => ({}));
            throw new Error(err.detail || 'Failed to generate neutral rewrite');
        }
        return res.json();
    },
    async getEchoChamber() {
        const res = await fetch(`${API_BASE}/analytics/echo-chamber`);
        if (!res.ok)
            throw new Error('Failed to fetch echo-chamber consensus metrics');
        return res.json();
    },
    async getBiasAlerts(alarmist_threshold = 60, min_entropy = 0.65) {
        const res = await fetch(`${API_BASE}/analytics/alerts?alarmist_threshold=${alarmist_threshold}&min_entropy=${min_entropy}`);
        if (!res.ok)
            throw new Error('Failed to fetch active bias alerts');
        return res.json();
    },
    async harvestRSS(feed_url, max_items = 10) {
        const res = await fetch(`${API_BASE}/recommendations/harvest-rss`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ feed_url, max_items })
        });
        if (!res.ok) {
            const err = await res.json().catch(() => ({}));
            throw new Error(err.detail || 'Failed to harvest RSS feed');
        }
        return res.json();
    },
    getExportCsvUrl() {
        return `${API_BASE}/recommendations/export/csv`;
    },
    getExportJsonUrl() {
        return `${API_BASE}/recommendations/export/json`;
    }
};
