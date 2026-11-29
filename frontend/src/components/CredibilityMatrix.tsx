import React, { useState, useEffect } from 'react';
import { ShieldCheck, Award, AlertTriangle, Layers, Target, CheckCircle2, Info } from 'lucide-react';
import { api } from '../services/api';
import { SourceCredibilityQuadrantItem } from '../types/bias';

export const CredibilityMatrix: React.FC = () => {
  const [sources, setSources] = useState<SourceCredibilityQuadrantItem[]>([]);
  const [loading, setLoading] = useState(true);
  const [selectedQuadrant, setSelectedQuadrant] = useState<string>('all');

  useEffect(() => {
    async function loadData() {
      try {
        const data = await api.getCredibilityMatrix();
        setSources(data);
      } catch (err) {
        console.error('Error loading credibility matrix:', err);
      } finally {
        setLoading(false);
      }
    }
    loadData();
  }, []);

  if (loading) {
    return (
      <div className="bg-white rounded-3xl p-8 border border-slate-100 shadow-clean flex items-center justify-center space-x-3">
        <div className="w-5 h-5 border-2 border-orange-500 border-t-transparent rounded-full animate-spin"></div>
        <span className="text-sm font-medium text-slate-500">Mapping Source Credibility & Bias Quadrant Matrix...</span>
      </div>
    );
  }

  const filteredSources = selectedQuadrant === 'all'
    ? sources
    : sources.filter(s => s.quadrant.toLowerCase().includes(selectedQuadrant.toLowerCase()));

  const getTierBadge = (tier: string) => {
    if (tier.includes('Tier 1')) return 'bg-emerald-50 text-emerald-700 border-emerald-200';
    if (tier.includes('Tier 2')) return 'bg-orange-50 text-orange-700 border-orange-200';
    if (tier.includes('Tier 3')) return 'bg-blue-50 text-blue-700 border-blue-200';
    return 'bg-rose-50 text-rose-700 border-rose-200';
  };

  return (
    <div className="space-y-6">
      {/* Header Banner */}
      <div className="bg-white border border-slate-100 rounded-3xl p-6 sm:p-8 shadow-clean">
        <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
          <div>
            <div className="inline-flex items-center space-x-2 px-3 py-1 rounded-full bg-orange-50 border border-orange-200 text-orange-700 text-xs font-bold font-mono uppercase tracking-wider mb-2">
              <Target className="w-3.5 h-3.5 text-orange-600" />
              <span>Multi-Dimensional Credibility Scoring</span>
            </div>
            <h2 className="text-2xl font-extrabold text-slate-900 tracking-tight">
              Source Credibility vs. Bias Quadrant Matrix
            </h2>
            <p className="text-sm text-slate-500 mt-1 max-w-2xl">
              Distinguish specialized technical authorities from sensationalist clickbait outlets by cross-referencing <strong>Reporting Diversity (Shannon Entropy)</strong>, <strong>Technical Depth</strong>, and <strong>Statistical Skew</strong>.
            </p>
          </div>

          {/* Filter Pills */}
          <div className="flex flex-wrap items-center gap-1.5 bg-slate-50 p-1.5 rounded-2xl border border-slate-200">
            {['all', 'Authoritative', 'Specialized', 'Generalist', 'Clickbait'].map((q) => (
              <button
                key={q}
                onClick={() => setSelectedQuadrant(q)}
                className={`px-3 py-1.5 rounded-xl text-xs font-bold transition-all ${
                  selectedQuadrant === q
                    ? 'bg-orange-500 text-white shadow-sm'
                    : 'text-slate-600 hover:text-slate-900 hover:bg-slate-200/50'
                }`}
              >
                {q === 'all' ? 'All Outlets' : q}
              </button>
            ))}
          </div>
        </div>

        {/* 2D Quadrant Matrix Visualization */}
        <div className="mt-8 bg-slate-50 border border-slate-200/80 rounded-3xl p-6 relative overflow-hidden">
          <div className="flex items-center justify-between mb-4">
            <span className="text-xs font-mono font-bold text-slate-500 uppercase tracking-wider">
              Quadrant Plane (X: Reporting Diversity | Y: Technical Substance)
            </span>
            <span className="text-xs text-orange-600 font-mono font-bold">
              Size = Statistical Concentration Skew
            </span>
          </div>

          <div className="relative w-full h-80 bg-white border border-slate-200 rounded-2xl p-4 overflow-hidden shadow-inner">
            {/* Quadrant Watermark Labels */}
            <div className="absolute top-3 left-4 text-xs font-mono font-extrabold text-orange-600/60 uppercase">
              Specialized Technical Authority (Deep CVEs, Focused Scope)
            </div>
            <div className="absolute top-3 right-4 text-xs font-mono font-extrabold text-emerald-600/70 uppercase text-right">
              Authoritative Technical Intel (High Tech & Broad Scope)
            </div>
            <div className="absolute bottom-3 left-4 text-xs font-mono font-extrabold text-rose-500/70 uppercase">
              Sensational Clickbait Skew (Low Tech, High Hype)
            </div>
            <div className="absolute bottom-3 right-4 text-xs font-mono font-extrabold text-blue-600/60 uppercase text-right">
              Generalist Mainstream (Broad Scope, Wire Level)
            </div>

            {/* Crosshairs */}
            <div className="absolute left-1/2 top-0 bottom-0 w-px bg-slate-200 border-r border-dashed border-slate-300"></div>
            <div className="absolute top-1/2 left-0 right-0 h-px bg-slate-200 border-b border-dashed border-slate-300"></div>

            {/* Plotted Outlets */}
            {sources.map((s, idx) => (
              <div
                key={idx}
                className="absolute transform -translate-x-1/2 -translate-y-1/2 group transition-all duration-300 cursor-pointer"
                style={{
                  left: `${Math.min(92, Math.max(8, s.diversity_score))}%`,
                  top: `${Math.min(92, Math.max(8, 100 - s.technical_depth))}%`
                }}
              >
                <div
                  className={`rounded-full border-2 border-white shadow-md flex items-center justify-center transition-transform group-hover:scale-125 ${
                    s.quadrant.includes('Authoritative')
                      ? 'bg-emerald-500 text-white'
                      : s.quadrant.includes('Specialized')
                      ? 'bg-orange-500 text-white'
                      : s.quadrant.includes('Generalist')
                      ? 'bg-blue-500 text-white'
                      : 'bg-rose-500 text-white'
                  }`}
                  style={{
                    width: `${Math.min(28, Math.max(16, s.statistical_skew / 3)) * 1.2}px`,
                    height: `${Math.min(28, Math.max(16, s.statistical_skew / 3)) * 1.2}px`
                  }}
                >
                  <span className="text-[9px] font-bold font-mono">{idx + 1}</span>
                </div>

                {/* Tooltip on Hover */}
                <div className="opacity-0 group-hover:opacity-100 transition-opacity absolute bottom-full left-1/2 transform -translate-x-1/2 mb-2 w-48 p-2.5 bg-slate-900 text-white text-xs rounded-xl shadow-xl z-20 pointer-events-none">
                  <p className="font-bold font-mono text-orange-400">{s.source}</p>
                  <p className="text-[11px] text-slate-300">Tech Depth: {s.technical_depth}%</p>
                  <p className="text-[11px] text-slate-300">Diversity: {s.diversity_score}%</p>
                  <p className="text-[10px] text-slate-400 mt-1 font-mono">{s.quadrant}</p>
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* Outlets Detail Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
        {filteredSources.map((item, idx) => (
          <div
            key={idx}
            className="bg-white border border-slate-100 rounded-3xl p-6 shadow-clean hover:shadow-orange-glow transition-all flex flex-col justify-between"
          >
            <div>
              <div className="flex items-center justify-between mb-2">
                <span className="font-extrabold text-base text-slate-900 font-mono">
                  {item.source}
                </span>
                <span className={`text-[11px] font-bold px-2.5 py-0.5 rounded-full border font-mono ${getTierBadge(item.credibility_tier)}`}>
                  {item.credibility_tier.split(':')[0]}
                </span>
              </div>

              <span className="text-xs font-mono text-orange-600 block mb-2 font-bold">
                {item.quadrant}
              </span>

              <p className="text-xs text-slate-500 leading-relaxed mb-4">
                {item.summary}
              </p>

              <div className="grid grid-cols-3 gap-2 p-3 bg-slate-50 rounded-2xl border border-slate-100 text-center font-mono">
                <div>
                  <span className="text-[10px] text-slate-400 block uppercase">Diversity</span>
                  <span className="text-sm font-bold text-slate-800">{item.diversity_score}%</span>
                </div>
                <div>
                  <span className="text-[10px] text-slate-400 block uppercase">Tech Depth</span>
                  <span className="text-sm font-bold text-orange-600">{item.technical_depth}%</span>
                </div>
                <div>
                  <span className="text-[10px] text-slate-400 block uppercase">Alarm Hype</span>
                  <span className={`text-sm font-bold ${item.alarmist_score > 60 ? 'text-rose-600' : 'text-slate-700'}`}>
                    {item.alarmist_score}%
                  </span>
                </div>
              </div>
            </div>

            <div className="mt-4 pt-3 border-t border-slate-100 flex items-center justify-between text-xs text-slate-400 font-mono">
              <span>{item.source_domain}</span>
              <span>{item.article_count} events indexed</span>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};
