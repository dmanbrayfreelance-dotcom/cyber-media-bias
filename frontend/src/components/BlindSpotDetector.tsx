import React, { useState, useEffect } from 'react';
import { EyeOff, AlertOctagon, TrendingDown } from 'lucide-react';
import { api } from '../services/api';
import { NarrativeBlindSpotItem } from '../types/bias';

export const BlindSpotDetector: React.FC = () => {
  const [blindSpots, setBlindSpots] = useState<NarrativeBlindSpotItem[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    async function loadData() {
      try {
        const data = await api.getBlindSpots();
        setBlindSpots(data);
      } catch (err) {
        console.error('Error loading blind spots:', err);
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
        <span className="text-sm font-medium text-slate-500">Computing Threat Narrative Blind-Spots...</span>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <div className="bg-white border border-slate-100 rounded-3xl p-6 sm:p-8 shadow-clean">
        <div className="flex flex-col md:flex-row md:items-center justify-between gap-2 mb-6 border-b border-slate-100 pb-4">
          <div>
            <h3 className="text-lg font-extrabold text-slate-900 flex items-center space-x-2">
              <EyeOff className="w-5 h-5 text-rose-500" />
              <span>Narrative Blind-Spot & Under-Reported Threat Detector</span>
            </h3>
            <p className="text-xs text-slate-500 mt-0.5">
              Identifies severe media omissions where news outlets over-index on sensational hype while neglecting critical cyber risks.
            </p>
          </div>
          <span className="text-xs font-mono font-bold text-slate-400 bg-slate-50 px-3 py-1 rounded-full border border-slate-200">
            Baseline Delta Benchmark (±6% threshold)
          </span>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {blindSpots.map((item, idx) => (
            <div
              key={idx}
              className="p-5 rounded-2xl bg-slate-50 border border-slate-100 hover:border-orange-200 hover:bg-orange-50/20 transition-all flex flex-col justify-between"
            >
              <div>
                <div className="flex items-center justify-between mb-3">
                  <span className="font-extrabold text-base text-slate-900 font-mono">
                    {item.source}
                  </span>
                  <span
                    className={`text-[10px] uppercase font-extrabold px-2.5 py-0.5 rounded-full font-mono border ${
                      item.blind_spot_severity === 'High'
                        ? 'bg-rose-50 text-rose-700 border-rose-200'
                        : item.blind_spot_severity === 'Medium'
                        ? 'bg-amber-50 text-amber-700 border-amber-200'
                        : 'bg-emerald-50 text-emerald-700 border-emerald-200'
                    }`}
                  >
                    {item.blind_spot_severity} Severity Blind Spot
                  </span>
                </div>

                <div className="space-y-3 text-xs">
                  {/* Under-reported items */}
                  <div>
                    <span className="text-[11px] font-mono text-rose-600 font-bold block mb-1">
                      Critical Blind Spots (Under-Reported):
                    </span>
                    {item.under_reported.length > 0 ? (
                      <div className="space-y-1">
                        {item.under_reported.map((u, i) => (
                          <div
                            key={i}
                            className="p-2.5 rounded-xl bg-white border border-rose-100 text-slate-800 flex items-center justify-between shadow-sm"
                          >
                            <span className="font-mono font-bold">{u.topic}</span>
                            <span className="font-mono text-rose-600 font-bold">
                              {u.delta_pct}% vs baseline
                            </span>
                          </div>
                        ))}
                      </div>
                    ) : (
                      <span className="text-slate-400 text-xs italic">No severe under-reporting identified.</span>
                    )}
                  </div>

                  {/* Over-reported items */}
                  <div>
                    <span className="text-[11px] font-mono text-orange-600 font-bold block mb-1">
                      Sensational Concentration (Over-Reported):
                    </span>
                    {item.over_reported.length > 0 ? (
                      <div className="space-y-1">
                        {item.over_reported.map((o, i) => (
                          <div
                            key={i}
                            className="p-2.5 rounded-xl bg-white border border-orange-100 text-slate-800 flex items-center justify-between shadow-sm"
                          >
                            <span className="font-mono font-bold">{o.topic}</span>
                            <span className="font-mono text-orange-600 font-bold">
                              +{o.delta_pct}% vs baseline
                            </span>
                          </div>
                        ))}
                      </div>
                    ) : (
                      <span className="text-slate-400 text-xs italic">No disproportionate hype identified.</span>
                    )}
                  </div>
                </div>
              </div>

              <div className="mt-4 pt-3 border-t border-slate-200/80 flex items-center justify-between text-[11px] text-slate-400 font-mono">
                <span>{item.source_domain}</span>
                <span>{item.article_count} events analyzed</span>
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
};
