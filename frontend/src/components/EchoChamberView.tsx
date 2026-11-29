import React, { useState, useEffect } from 'react';
import { Radio, Users, AlertTriangle, ShieldCheck, HelpCircle, Layers, ArrowRight, ShieldAlert } from 'lucide-react';
import { api } from '../services/api';
import { EchoChamberConsensusItem } from '../types/bias';

export const EchoChamberView: React.FC = () => {
  const [data, setData] = useState<EchoChamberConsensusItem[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    async function load() {
      try {
        const res = await api.getEchoChamber();
        setData(res);
      } catch (e) {
        console.error(e);
      } finally {
        setLoading(false);
      }
    }
    load();
  }, []);

  return (
    <div className="bg-white border border-slate-200/90 rounded-2xl p-6 sm:p-8 shadow-sm space-y-6">
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-3 pb-4 border-b border-slate-100">
        <div>
          <div className="inline-flex items-center space-x-1.5 px-3 py-1 rounded-md bg-orange-50 border border-orange-200 text-orange-700 font-mono text-xs font-bold mb-2">
            <Radio className="w-3.5 h-3.5 text-orange-600 animate-pulse" />
            <span>CROSS-SOURCE NARRATIVE SYNTHESIS</span>
          </div>
          <h2 className="text-xl sm:text-2xl font-extrabold text-slate-900 tracking-tight">
            Echo-Chamber & Cross-Source Consensus Index (ECCI)
          </h2>
          <p className="text-xs text-slate-500 mt-1 max-w-2xl">
            Quantifies whether cybersecurity media outlets covering breaking incidents are amplifying a narrow, sensationalist echo chamber or maintaining balanced, multifaceted technical consensus.
          </p>
        </div>

        <div className="flex items-center space-x-2 text-xs font-mono">
          <span className="px-2.5 py-1 rounded-md bg-emerald-50 text-emerald-700 border border-emerald-200 font-bold">
            Consensus: High Agreement
          </span>
          <span className="px-2.5 py-1 rounded-md bg-rose-50 text-rose-700 border border-rose-200 font-bold">
            Echo Risk: Groupthink
          </span>
        </div>
      </div>

      {loading ? (
        <div className="text-center py-12 text-xs text-slate-400 font-mono">
          Calculating Echo-Chamber Index across reporting clusters...
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-5">
          {data.map((item) => {
            const isHighRisk = item.echo_chamber_risk >= 65;
            return (
              <div
                key={item.incident_id}
                className={`p-5 rounded-xl border transition-all ${
                  isHighRisk
                    ? 'bg-rose-50/40 border-rose-200 hover:border-rose-300'
                    : 'bg-slate-50/60 border-slate-200/80 hover:border-slate-300'
                }`}
              >
                <div className="flex items-center justify-between gap-2 mb-2">
                  <span
                    className={`px-2.5 py-0.5 rounded-full text-[10px] font-mono font-extrabold tracking-wide uppercase ${
                      isHighRisk
                        ? 'bg-rose-100 text-rose-800 border border-rose-200'
                        : 'bg-emerald-100 text-emerald-800 border border-emerald-200'
                    }`}
                  >
                    {item.status}
                  </span>
                  <span className="text-[11px] font-mono text-slate-400">
                    {item.reporting_outlets_count} Reporting Outlets
                  </span>
                </div>

                <h3 className="text-sm font-extrabold text-slate-900 mb-2 leading-snug">
                  {item.incident_title}
                </h3>

                {/* Progress Indicators */}
                <div className="space-y-2 my-3">
                  <div>
                    <div className="flex justify-between text-[11px] font-mono font-bold mb-1">
                      <span className="text-rose-700">Echo-Chamber Risk Score:</span>
                      <span className="text-rose-700">{item.echo_chamber_risk} / 100</span>
                    </div>
                    <div className="w-full bg-slate-200 rounded-full h-1.5 overflow-hidden">
                      <div
                        className="bg-rose-500 h-1.5 rounded-full transition-all"
                        style={{ width: `${item.echo_chamber_risk}%` }}
                      ></div>
                    </div>
                  </div>

                  <div>
                    <div className="flex justify-between text-[11px] font-mono font-bold mb-1">
                      <span className="text-emerald-700">Cross-Source Factual Consensus:</span>
                      <span className="text-emerald-700">{item.consensus_score} / 100</span>
                    </div>
                    <div className="w-full bg-slate-200 rounded-full h-1.5 overflow-hidden">
                      <div
                        className="bg-emerald-500 h-1.5 rounded-full transition-all"
                        style={{ width: `${item.consensus_score}%` }}
                      ></div>
                    </div>
                  </div>
                </div>

                <div className="bg-white p-3 rounded-lg border border-slate-200 text-xs text-slate-600 space-y-1.5 font-sans mt-3">
                  <p className="text-[11px] font-mono text-slate-500">
                    <strong className="text-slate-800">Dominant Narrative:</strong> {item.dominant_narrative}
                  </p>
                  <p className="text-[11px] font-mono text-slate-500">
                    <strong className="text-slate-800">Remediation:</strong> {item.recommendation}
                  </p>
                </div>
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
};
