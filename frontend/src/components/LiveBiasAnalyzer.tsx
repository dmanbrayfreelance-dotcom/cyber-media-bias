import React, { useState } from 'react';
import {
  Search,
  Globe,
  FileText,
  MessageSquare,
  Sparkles,
  AlertTriangle,
  Cpu,
  ShieldAlert,
  BarChart2,
  CheckCircle,
  ExternalLink,
  Layers,
  ArrowRight
} from 'lucide-react';
import { api } from '../services/api';
import { LiveAnalysisResponse } from '../types/bias';
import { BalancedSourcePanel } from './BalancedSourcePanel';

export const LiveBiasAnalyzer: React.FC = () => {
  const [inputType, setInputType] = useState<'url' | 'text' | 'social'>('text');
  const [content, setContent] = useState<string>('');
  const [customSource, setCustomSource] = useState<string>('');
  const [loading, setLoading] = useState<boolean>(false);
  const [error, setError] = useState<string | null>(null);
  const [result, setResult] = useState<LiveAnalysisResponse | null>(null);

  // Instant Presets
  const presets = [
    {
      name: 'Alarmist Breaking Hype',
      type: 'text' as const,
      source: 'CNN Tech',
      text: 'CATASTROPHIC CYBER APOCALYPSE! Paralyzed hospitals and nationwide prescription terror as evil ransomware gang cripples health network in horrific devastating nightmare!'
    },
    {
      name: 'Deep Technical Intel (CVE)',
      type: 'text' as const,
      source: 'Krebs on Security',
      text: 'Advisory: CVE-2024-3094 upstream liblzma supply chain backdoor allows unauthenticated SSH remote code execution via forged payload opcodes. Patch immediately.'
    },
    {
      name: 'Nation-State APT Warning',
      type: 'text' as const,
      source: 'Wired',
      text: 'Volt Typhoon state-sponsored actors pre-positioning living-off-the-land implants inside American water filtration and electricity grid substations ahead of geopolitical escalation.'
    }
  ];

  const handleAnalyze = async () => {
    if (!content.trim()) {
      setError('Please enter a URL or paste text to analyze.');
      return;
    }
    setError(null);
    setLoading(true);
    try {
      const data = await api.analyzeContent(inputType, content, customSource.trim() || undefined);
      setResult(data);
    } catch (err: any) {
      setError(err.message || 'Analysis failed. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  const loadPreset = (p: typeof presets[0]) => {
    setInputType(p.type);
    setCustomSource(p.source);
    setContent(p.text);
    setError(null);
  };

  const getSigBadge = (score: number) => {
    if (score >= 5) return 'bg-rose-50 text-rose-700 border-rose-200';
    if (score === 4) return 'bg-orange-50 text-orange-700 border-orange-200';
    if (score === 3) return 'bg-amber-50 text-amber-700 border-amber-200';
    return 'bg-emerald-50 text-emerald-700 border-emerald-200';
  };

  const getSigLabel = (score: number) => {
    switch (score) {
      case 5: return 'Tier 5: Catastrophic Global / National Security Crisis';
      case 4: return 'Tier 4: Critical Infrastructure / Systemic Disruption';
      case 3: return 'Tier 3: Major Enterprise Breach / Multi-Org Impact';
      case 2: return 'Tier 2: Moderate Single Firm Incident';
      case 1: return 'Tier 1: Minor Routine Security Patch';
      default: return 'Tier 0: Negligible / Informational Notice';
    }
  };

  return (
    <div className="space-y-6">
      {/* Input Workspace Banner */}
      <div className="bg-white border border-slate-100 rounded-3xl p-6 sm:p-8 shadow-clean">
        <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
          <div>
            <div className="inline-flex items-center space-x-2 px-3 py-1 rounded-full bg-orange-50 border border-orange-200 text-orange-700 text-xs font-bold font-mono uppercase tracking-wider mb-2">
              <Sparkles className="w-3.5 h-3.5 text-orange-600" />
              <span>Real-Time Threat Intelligence Scoring</span>
            </div>
            <h2 className="text-2xl font-extrabold text-slate-900 tracking-tight">
              Real-Time Cybersecurity Bias Analyzer
            </h2>
            <p className="text-sm text-slate-500 mt-1 max-w-2xl">
              Inspect any cybersecurity news article, paste URL, or social media post. Computes multi-dimensional bias attributes, Sensationalism vs Technical Substance Index (SSTI), and SHAP attribution values.
            </p>
          </div>

          {/* Quick Presets */}
          <div className="flex flex-wrap items-center gap-1.5">
            <span className="text-xs text-slate-400 font-mono font-bold">Presets:</span>
            {presets.map((p, idx) => (
              <button
                key={idx}
                onClick={() => loadPreset(p)}
                className="px-3 py-1 text-xs font-bold rounded-full bg-slate-100 hover:bg-orange-50 hover:text-orange-600 text-slate-700 border border-slate-200/80 transition-colors cursor-pointer"
              >
                {p.name}
              </button>
            ))}
          </div>
        </div>

        {/* Input Form */}
        <div className="mt-6 space-y-4">
          <div className="flex items-center space-x-2 border-b border-slate-100 pb-3">
            <button
              onClick={() => setInputType('text')}
              className={`flex items-center space-x-1.5 px-4 py-1.5 rounded-full text-xs font-bold transition-all ${
                inputType === 'text'
                  ? 'bg-orange-500 text-white shadow-sm'
                  : 'text-slate-600 hover:text-slate-900 hover:bg-slate-100'
              }`}
            >
              <FileText className="w-3.5 h-3.5" />
              <span>Raw Article Text</span>
            </button>
            <button
              onClick={() => setInputType('url')}
              className={`flex items-center space-x-1.5 px-4 py-1.5 rounded-full text-xs font-bold transition-all ${
                inputType === 'url'
                  ? 'bg-orange-500 text-white shadow-sm'
                  : 'text-slate-600 hover:text-slate-900 hover:bg-slate-100'
              }`}
            >
              <Globe className="w-3.5 h-3.5" />
              <span>News URL Scraper</span>
            </button>
            <button
              onClick={() => setInputType('social')}
              className={`flex items-center space-x-1.5 px-4 py-1.5 rounded-full text-xs font-bold transition-all ${
                inputType === 'social'
                  ? 'bg-orange-500 text-white shadow-sm'
                  : 'text-slate-600 hover:text-slate-900 hover:bg-slate-100'
              }`}
            >
              <MessageSquare className="w-3.5 h-3.5" />
              <span>Social Post (X/Reddit)</span>
            </button>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-4 gap-3">
            <div className="md:col-span-3">
              {inputType === 'url' ? (
                <input
                  type="url"
                  placeholder="https://www.bleepingcomputer.com/news/security/..."
                  value={content}
                  onChange={(e) => setContent(e.target.value)}
                  className="w-full px-4 py-3 bg-slate-50 border border-slate-200 rounded-2xl text-slate-900 placeholder-slate-400 text-sm focus:outline-none focus:border-orange-500 font-mono"
                />
              ) : (
                <textarea
                  rows={4}
                  placeholder={
                    inputType === 'social'
                      ? "Paste social media headline, tweet, or Reddit post regarding a cyber attack..."
                      : "Paste cybersecurity article text or news excerpt here..."
                  }
                  value={content}
                  onChange={(e) => setContent(e.target.value)}
                  className="w-full px-4 py-3 bg-slate-50 border border-slate-200 rounded-2xl text-slate-900 placeholder-slate-400 text-sm focus:outline-none focus:border-orange-500 leading-relaxed font-sans"
                />
              )}
            </div>

            <div className="flex flex-col justify-between space-y-2">
              <div>
                <label className="text-xs font-bold text-slate-500 mb-1 block">Source / Outlet (Optional)</label>
                <input
                  type="text"
                  placeholder="e.g. CNN Tech, Krebs, BBC"
                  value={customSource}
                  onChange={(e) => setCustomSource(e.target.value)}
                  className="w-full px-3 py-2 bg-slate-50 border border-slate-200 rounded-xl text-slate-900 placeholder-slate-400 text-xs focus:outline-none focus:border-orange-500 font-sans"
                />
              </div>

              <button
                onClick={handleAnalyze}
                disabled={loading}
                className="w-full py-3.5 px-4 bg-orange-500 hover:bg-orange-600 text-white font-bold rounded-2xl shadow-orange-glow flex items-center justify-center space-x-2 transition-all disabled:opacity-50 cursor-pointer"
              >
                {loading ? (
                  <>
                    <div className="w-4 h-4 border-2 border-white border-t-transparent rounded-full animate-spin"></div>
                    <span className="text-xs font-mono font-bold">Quantifying Bias...</span>
                  </>
                ) : (
                  <>
                    <Search className="w-4 h-4" />
                    <span className="text-sm">Run Bias Analysis</span>
                  </>
                )}
              </button>
            </div>
          </div>

          {error && (
            <div className="p-3 bg-rose-50 border border-rose-200 rounded-2xl text-rose-700 text-xs flex items-center space-x-2">
              <AlertTriangle className="w-4 h-4 shrink-0 text-rose-600" />
              <span>{error}</span>
            </div>
          )}
        </div>
      </div>

      {/* Analysis Result Scorecard */}
      {result && (
        <div className="space-y-6 animate-fadeIn">
          {/* Main Attributes Grid */}
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            {/* Classification & Threat Card */}
            <div className="bg-white border border-slate-100 rounded-3xl p-6 shadow-clean flex flex-col justify-between">
              <div>
                <div className="flex items-center justify-between mb-3">
                  <span className="text-xs font-mono font-bold uppercase tracking-wider text-slate-400">Classified Threat</span>
                  <span className="text-[11px] font-mono font-bold px-2.5 py-0.5 rounded-full bg-orange-50 border border-orange-200 text-orange-700">
                    {(result.attack_type_confidence * 100).toFixed(0)}% Confidence
                  </span>
                </div>
                <div className="text-2xl font-extrabold text-slate-900 tracking-tight flex items-center space-x-2">
                  <Cpu className="w-6 h-6 text-orange-500" />
                  <span>{result.attack_type}</span>
                </div>
                <p className="text-xs text-slate-500 mt-2">
                  Industry: <strong className="text-slate-800">{result.affected_industry}</strong>
                </p>
                <p className="text-xs text-slate-500 mt-1">
                  Region: <strong className="text-slate-800">{result.country} ({result.location})</strong>
                </p>
              </div>

              <div className="mt-4 pt-3 border-t border-slate-100 flex items-center justify-between text-xs">
                <span className="text-slate-400">Source Domain:</span>
                <span className="font-mono text-orange-600 font-bold">{result.source_domain}</span>
              </div>
            </div>

            {/* Significance Score Meter (0-5) */}
            <div className="bg-white border border-slate-100 rounded-3xl p-6 shadow-clean flex flex-col justify-between">
              <div>
                <div className="flex items-center justify-between mb-3">
                  <span className="text-xs font-mono font-bold uppercase tracking-wider text-slate-400">Impact Significance</span>
                  <span className={`text-xs font-bold font-mono px-2.5 py-0.5 rounded-full border ${getSigBadge(result.significance_score)}`}>
                    Score {result.significance_score} / 5
                  </span>
                </div>

                <div className="flex items-center space-x-1.5 my-3">
                  {[1, 2, 3, 4, 5].map((lvl) => (
                    <div
                      key={lvl}
                      className={`h-3 flex-1 rounded-full transition-all ${
                        lvl <= result.significance_score
                          ? result.significance_score >= 4
                            ? 'bg-rose-500'
                            : result.significance_score === 3
                            ? 'bg-orange-500'
                            : 'bg-emerald-500'
                          : 'bg-slate-100'
                      }`}
                    />
                  ))}
                </div>

                <p className="text-xs font-bold text-slate-700 mt-1">
                  {getSigLabel(result.significance_score)}
                </p>
              </div>

              <div className="mt-4 pt-3 border-t border-slate-100 flex items-center justify-between text-xs">
                <span className="text-slate-400">CVEs Referenced:</span>
                <span className="font-mono font-bold text-slate-800">
                  {result.cve_ids.length > 0 ? result.cve_ids.join(', ') : 'None referenced'}
                </span>
              </div>
            </div>

            {/* SSTI Quadrant & Framing */}
            <div className="bg-white border border-slate-100 rounded-3xl p-6 shadow-clean flex flex-col justify-between">
              <div>
                <div className="flex items-center justify-between mb-3">
                  <span className="text-xs font-mono font-bold uppercase tracking-wider text-slate-400">SSTI Framing</span>
                  <span
                    className={`text-xs font-bold px-2.5 py-0.5 rounded-full border ${
                      result.framing === 'Sensational/Alarmist'
                        ? 'bg-rose-50 text-rose-700 border-rose-200'
                        : result.framing === 'Technical/Substantive'
                        ? 'bg-emerald-50 text-emerald-700 border-emerald-200'
                        : 'bg-slate-100 text-slate-700 border-slate-200'
                    }`}
                  >
                    {result.framing}
                  </span>
                </div>

                <div className="text-lg font-bold text-slate-900 mt-1">
                  {result.ssti_quadrant}
                </div>

                <div className="grid grid-cols-2 gap-2 mt-3 text-xs">
                  <div className="p-2.5 rounded-2xl bg-rose-50/50 border border-rose-100 text-center">
                    <span className="text-slate-500 block text-[11px]">Alarmist Hype</span>
                    <span className="text-base font-extrabold text-rose-600 font-mono">{result.alarmist_score}</span>
                    <span className="text-[10px] text-slate-400"> / 100</span>
                  </div>
                  <div className="p-2.5 rounded-2xl bg-emerald-50/50 border border-emerald-100 text-center">
                    <span className="text-slate-500 block text-[11px]">Tech Substance</span>
                    <span className="text-base font-extrabold text-emerald-600 font-mono">{result.technical_score}</span>
                    <span className="text-[10px] text-slate-400"> / 100</span>
                  </div>
                </div>
              </div>

              <div className="mt-4 pt-3 border-t border-slate-100 flex items-center justify-between text-xs">
                <span className="text-slate-400">Sentiment Score:</span>
                <span className={`font-mono font-bold ${result.sentiment_score < -0.3 ? 'text-rose-600' : 'text-slate-700'}`}>
                  {result.sentiment_score}
                </span>
              </div>
            </div>
          </div>

          {/* SSTI 2D Quadrant Matrix & Trigger Cues */}
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            {/* 2D Plane Visualization */}
            <div className="bg-white border border-slate-100 rounded-3xl p-6 shadow-clean">
              <div className="flex items-center justify-between mb-4">
                <h3 className="text-sm font-bold text-slate-900 flex items-center space-x-2">
                  <BarChart2 className="w-4 h-4 text-orange-500" />
                  <span>Sensationalism vs Technical Substance Plane</span>
                </h3>
                <span className="text-xs text-slate-400 font-mono font-bold">X: Alarmist | Y: Technical</span>
              </div>

              {/* 2D Coordinate Grid */}
              <div className="relative w-full h-64 bg-slate-50 border border-slate-200 rounded-2xl p-2 overflow-hidden shadow-inner">
                {/* Quadrant labels */}
                <div className="absolute top-2 left-3 text-[10px] font-mono font-extrabold text-emerald-600 uppercase">
                  Dry Cyber Intel (High Tech, Low Alarm)
                </div>
                <div className="absolute top-2 right-3 text-[10px] font-mono font-extrabold text-orange-600 uppercase text-right">
                  Balanced Threat Intel (High Tech & Context)
                </div>
                <div className="absolute bottom-2 left-3 text-[10px] font-mono font-bold text-slate-400 uppercase">
                  Surface Fluff
                </div>
                <div className="absolute bottom-2 right-3 text-[10px] font-mono font-extrabold text-rose-500 uppercase text-right">
                  Clickbait Alarmism (Low Tech, High Hype)
                </div>

                {/* Center crosshairs */}
                <div className="absolute left-1/2 top-0 bottom-0 w-px bg-slate-300 border-r border-dashed border-slate-300"></div>
                <div className="absolute top-1/2 left-0 right-0 h-px bg-slate-300 border-b border-dashed border-slate-300"></div>

                {/* Point plotted on plane */}
                <div
                  className="absolute transform -translate-x-1/2 -translate-y-1/2 flex flex-col items-center z-10 transition-all duration-700"
                  style={{
                    left: `${Math.min(95, Math.max(5, result.alarmist_score))}%`,
                    top: `${Math.min(95, Math.max(5, 100 - result.technical_score))}%`
                  }}
                >
                  <div className="w-4 h-4 rounded-full bg-orange-500 border-2 border-white shadow-lg shadow-orange-500/80 animate-ping"></div>
                  <div className="w-3.5 h-3.5 rounded-full bg-orange-500 absolute top-0.5"></div>
                  <span className="mt-1 px-2 py-0.5 rounded-full bg-slate-900 text-white text-[10px] font-mono font-bold whitespace-nowrap shadow-md">
                    Article ({result.alarmist_score}, {result.technical_score})
                  </span>
                </div>
              </div>
            </div>

            {/* Extracted Trigger Phrases & Linguistic Cues */}
            <div className="bg-white border border-slate-100 rounded-3xl p-6 shadow-clean flex flex-col justify-between">
              <div>
                <h3 className="text-sm font-bold text-slate-900 mb-3 flex items-center space-x-2">
                  <ShieldAlert className="w-4 h-4 text-orange-500" />
                  <span>Detected Linguistic Cues & Triggers</span>
                </h3>

                <div className="space-y-3">
                  <div>
                    <span className="text-xs text-rose-600 font-bold block mb-1">
                      Alarmist / Hype Cues Found ({result.alarmist_cues.length}):
                    </span>
                    {result.alarmist_cues.length > 0 ? (
                      <div className="flex flex-wrap gap-1.5">
                        {result.alarmist_cues.map((cue, i) => (
                          <span
                            key={i}
                            className="px-2.5 py-1 rounded-full bg-rose-50 border border-rose-200 text-rose-700 text-xs font-mono font-bold"
                          >
                            "{cue}"
                          </span>
                        ))}
                      </div>
                    ) : (
                      <span className="text-xs text-slate-400 italic">No alarmist trigger words detected.</span>
                    )}
                  </div>

                  <div>
                    <span className="text-xs text-emerald-600 font-bold block mb-1">
                      Technical & Actionable Cues ({result.technical_cues.length}):
                    </span>
                    {result.technical_cues.length > 0 ? (
                      <div className="flex flex-wrap gap-1.5">
                        {result.technical_cues.map((cue, i) => (
                          <span
                            key={i}
                            className="px-2.5 py-1 rounded-full bg-emerald-50 border border-emerald-200 text-emerald-700 text-xs font-mono font-bold"
                          >
                            {cue}
                          </span>
                        ))}
                      </div>
                    ) : (
                      <span className="text-xs text-slate-400 italic">No granular CVEs or technical terms detected.</span>
                    )}
                  </div>
                </div>
              </div>

              {result.divergence_flag && (
                <div className="mt-4 p-3 rounded-2xl bg-amber-50 border border-amber-200 text-amber-800 text-xs flex items-center space-x-2">
                  <AlertTriangle className="w-4 h-4 shrink-0 text-amber-600" />
                  <span>Notice: High divergence from neutral technical baseline detected.</span>
                </div>
              )}
            </div>
          </div>

          {/* SHAP Feature Explainability Attributions */}
          <div className="bg-white border border-slate-100 rounded-3xl p-6 shadow-clean">
            <div className="flex items-center justify-between mb-2">
              <h3 className="text-sm font-bold text-slate-900 flex items-center space-x-2">
                <Layers className="w-4 h-4 text-orange-500" />
                <span>Explainable AI (SHAP) Feature Attribution Weights</span>
              </h3>
              <span className="text-xs font-mono text-slate-400">Additive Feature Contributions</span>
            </div>

            <p className="text-xs text-slate-500 mb-4">
              Local token contributions driving the classification model toward {result.attack_type} or specific framing cues.
            </p>

            <div className="space-y-2">
              {result.shap_attributions.map((attr, idx) => (
                <div key={idx} className="flex items-center text-xs font-mono">
                  <span className="w-28 text-slate-800 font-bold truncate">{attr.feature}</span>
                  <div className="flex-1 mx-3 bg-slate-100 rounded-full h-2.5 overflow-hidden flex items-center">
                    <div
                      className={`h-full rounded-full transition-all duration-500 ${
                        attr.category.includes('Alarm')
                          ? 'bg-rose-500'
                          : attr.category.includes('Tech')
                          ? 'bg-emerald-500'
                          : 'bg-orange-500'
                      }`}
                      style={{ width: `${Math.min(100, Math.max(15, Math.abs(attr.weight) * 90))}%` }}
                    />
                  </div>
                  <span className="w-16 text-right font-bold text-slate-600">{attr.weight > 0 ? `+${attr.weight}` : attr.weight}</span>
                  <span className="w-32 text-right text-[11px] text-slate-400 truncate ml-2">{attr.category}</span>
                </div>
              ))}
            </div>
          </div>

          {/* Balanced Outlet Recommendations */}
          <BalancedSourcePanel
            analyzedSource={result.detected_source}
            sourceCategory={result.source_entropy_context?.category}
            recommendations={result.counter_narrative_sources}
          />
        </div>
      )}
    </div>
  );
};
