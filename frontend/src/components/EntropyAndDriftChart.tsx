import React, { useState, useEffect } from 'react';
import { Award, TrendingUp, Calendar } from 'lucide-react';
import { api } from '../services/api';
import { ShannonEntropyItem, LongitudinalDriftResponse } from '../types/bias';

export const EntropyAndDriftChart: React.FC = () => {
  const [entropies, setEntropies] = useState<ShannonEntropyItem[]>([]);
  const [drift, setDrift] = useState<LongitudinalDriftResponse | null>(null);
  const [selectedSource, setSelectedSource] = useState<string>('BleepingComputer');
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    async function loadData() {
      try {
        const [entData, driftData] = await Promise.all([
          api.getEntropy(),
          api.getDrift()
        ]);
        setEntropies(entData);
        setDrift(driftData);
        if (entData.length > 0) {
          setSelectedSource(entData[0].source);
        }
      } catch (err) {
        console.error('Error loading entropy & drift data:', err);
      } finally {
        setLoading(false);
      }
    }
    loadData();
  }, []);

  if (loading || !drift) {
    return (
      <div className="bg-white rounded-3xl p-8 border border-slate-100 shadow-clean flex items-center justify-center space-x-3">
        <div className="w-5 h-5 border-2 border-orange-500 border-t-transparent rounded-full animate-spin"></div>
        <span className="text-sm font-medium text-slate-500">Loading Entropy Rankings & Longitudinal Drift...</span>
      </div>
    );
  }

  const selectedDriftData = drift.source_drift[selectedSource] || [];

  return (
    <div className="space-y-6">
      {/* Shannon Entropy Leaderboard */}
      <div className="bg-white border border-slate-100 rounded-3xl p-6 sm:p-8 shadow-clean">
        <div className="flex flex-col md:flex-row md:items-center justify-between gap-2 mb-6 border-b border-slate-100 pb-4">
          <div>
            <h3 className="text-lg font-extrabold text-slate-900 flex items-center space-x-2">
              <Award className="w-5 h-5 text-orange-500" />
              <span>Shannon Entropy (H) & Media Diversity Rankings</span>
            </h3>
            <p className="text-xs text-slate-500 mt-0.5">
              Quantifies reporting scope breadth: high entropy denotes generalist outlets (BBC, Reuters); low entropy denotes niche/specialized outlets.
            </p>
          </div>
          <div className="text-xs font-mono text-orange-600 font-bold px-3 py-1.5 rounded-full bg-orange-50 border border-orange-200">
            H(X) = - Σ P(x) log₂(P(x))
          </div>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {entropies.map((s, idx) => (
            <div
              key={idx}
              onClick={() => setSelectedSource(s.source)}
              className={`p-4 rounded-2xl border transition-all cursor-pointer ${
                selectedSource === s.source
                  ? 'bg-orange-50/40 border-orange-400 shadow-md shadow-orange-500/10'
                  : 'bg-white border-slate-200/80 hover:border-orange-200 hover:bg-slate-50'
              }`}
            >
              <div className="flex items-center justify-between mb-2">
                <span className="font-extrabold text-sm text-slate-900 font-mono flex items-center space-x-2">
                  <span className="text-xs text-slate-400 font-mono">#{idx + 1}</span>
                  <span>{s.source}</span>
                </span>
                <span
                  className={`text-xs font-mono font-bold px-2.5 py-0.5 rounded-full ${
                    s.composite_normalized_entropy >= 0.70
                      ? 'bg-emerald-50 text-emerald-700 border border-emerald-200'
                      : s.composite_normalized_entropy >= 0.50
                      ? 'bg-orange-50 text-orange-700 border border-orange-200'
                      : 'bg-purple-50 text-purple-700 border border-purple-200'
                  }`}
                >
                  H_norm: {(s.composite_normalized_entropy * 100).toFixed(0)}%
                </span>
              </div>

              <p className="text-[11px] text-slate-500 mb-1 truncate font-medium">{s.category}</p>
              
              {s.confidence_interval && (
                <div className="flex justify-between text-[10px] font-mono text-slate-400 mb-1.5">
                  <span>95% Bootstrap CI:</span>
                  <span className="font-bold text-slate-600">[{s.confidence_interval[0]}, {s.confidence_interval[1]}]</span>
                </div>
              )}

              {/* Progress Bar */}
              <div className="w-full bg-slate-100 rounded-full h-2 mb-2 overflow-hidden flex">
                <div
                  className="bg-gradient-to-r from-orange-500 to-amber-400 h-full rounded-full"
                  style={{ width: `${s.composite_normalized_entropy * 100}%` }}
                />
              </div>

              <div className="grid grid-cols-3 gap-1 text-[10px] font-mono text-slate-500 border-t border-slate-100 pt-2 text-center">
                <div>
                  <span className="text-slate-400 block">Att H</span>
                  <span className="text-slate-800 font-bold">{s.entropy_attack.toFixed(2)}</span>
                </div>
                <div>
                  <span className="text-slate-400 block">Ind H</span>
                  <span className="text-slate-800 font-bold">{s.entropy_industry.toFixed(2)}</span>
                </div>
                <div>
                  <span className="text-slate-400 block">Loc H</span>
                  <span className="text-slate-800 font-bold">{s.entropy_location.toFixed(2)}</span>
                </div>
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* Longitudinal Quarter Drift Tracker */}
      <div className="bg-white border border-slate-100 rounded-3xl p-6 sm:p-8 shadow-clean">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 mb-6 border-b border-slate-100 pb-4">
          <div>
            <h3 className="text-lg font-extrabold text-slate-900 flex items-center space-x-2">
              <TrendingUp className="w-5 h-5 text-orange-500" />
              <span>Longitudinal Bias & Coverage Drift (2024–2025)</span>
            </h3>
            <p className="text-xs text-slate-500 mt-0.5">
              Tracks quarter-by-quarter coverage evolution and framing shifts for {selectedSource}
            </p>
          </div>

          <div className="flex items-center space-x-2 font-mono">
            <span className="text-xs font-bold text-slate-500">Source:</span>
            <select
              value={selectedSource}
              onChange={(e) => setSelectedSource(e.target.value)}
              className="bg-slate-50 border border-slate-200 rounded-xl px-3 py-1.5 text-xs text-slate-900 font-bold focus:outline-none focus:border-orange-500"
            >
              {entropies.map((s) => (
                <option key={s.source} value={s.source}>
                  {s.source}
                </option>
              ))}
            </select>
          </div>
        </div>

        {/* Quarterly Cards */}
        <div className="grid grid-cols-2 sm:grid-cols-4 lg:grid-cols-8 gap-2.5 mb-6">
          {selectedDriftData.map((d, i) => (
            <div key={i} className="p-3 rounded-2xl bg-slate-50 border border-slate-100 flex flex-col justify-between">
              <div>
                <span className="text-xs font-mono font-bold text-orange-600 block">{d.quarter}</span>
                <span className="text-[10px] text-slate-400">{d.articles_count} reports</span>
              </div>

              <div className="mt-3 space-y-1 text-[10px] font-mono">
                <div>
                  <span className="text-slate-400 block">Alarm Hype</span>
                  <span className={`font-bold ${d.avg_alarmist_score > 60 ? 'text-rose-600' : 'text-slate-800'}`}>
                    {d.avg_alarmist_score}
                  </span>
                </div>
                <div>
                  <span className="text-slate-400 block">Tech Score</span>
                  <span className="text-emerald-700 font-bold">{d.avg_technical_score}</span>
                </div>
                <div>
                  <span className="text-slate-400 block">Significance</span>
                  <span className="text-orange-600 font-bold">{d.avg_significance} / 5</span>
                </div>
              </div>
            </div>
          ))}
        </div>

        {/* Threat Prevalence Trends */}
        <div className="bg-slate-50 p-6 rounded-2xl border border-slate-100">
          <h4 className="text-xs font-mono uppercase tracking-wider font-bold text-slate-500 mb-3 flex items-center space-x-1.5">
            <Calendar className="w-4 h-4 text-orange-500" />
            <span>Quarterly Threat Prevalence Trends (Full Corpus)</span>
          </h4>

          <div className="space-y-2.5">
            {['Ransomware', 'Supply Chain', 'Zero-Day', 'APT', 'Vulnerability'].map((att) => {
              const counts = drift.attack_trends[att] || [];
              const maxVal = Math.max(...counts, 1);
              return (
                <div key={att} className="flex items-center text-xs">
                  <span className="w-24 font-mono text-slate-800 font-bold truncate">{att}</span>
                  <div className="flex-1 grid grid-cols-8 gap-1.5 mx-3">
                    {counts.map((val, idx) => (
                      <div key={idx} className="flex flex-col items-center">
                        <div className="w-full bg-slate-200/80 h-7 rounded-lg flex items-end overflow-hidden p-0.5">
                          <div
                            className={`w-full rounded-md transition-all ${
                              att === 'Ransomware'
                                ? 'bg-rose-500'
                                : att === 'Supply Chain'
                                ? 'bg-orange-500'
                                : att === 'Zero-Day'
                                ? 'bg-amber-500'
                                : 'bg-emerald-500'
                            }`}
                            style={{ height: `${Math.max(20, (val / maxVal) * 100)}%` }}
                          />
                        </div>
                        <span className="text-[9px] font-mono text-slate-500 font-bold mt-0.5">{val}</span>
                      </div>
                    ))}
                  </div>
                </div>
              );
            })}
          </div>

          <div className="flex items-center justify-between text-[10px] font-mono text-slate-400 pt-2 border-t border-slate-200 mt-3 font-bold">
            <span className="w-24">Threat / Quarter</span>
            <div className="flex-1 grid grid-cols-8 gap-1.5 mx-3 text-center">
              {drift.quarters.map((q) => (
                <span key={q}>{q}</span>
              ))}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};
