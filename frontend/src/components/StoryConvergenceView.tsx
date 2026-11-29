import React, { useState, useEffect } from 'react';
import { Layers, ExternalLink } from 'lucide-react';
import { api } from '../services/api';
import { StoryClusterView } from '../types/bias';

export const StoryConvergenceView: React.FC = () => {
  const [clusters, setClusters] = useState<StoryClusterView[]>([]);
  const [selectedClusterId, setSelectedClusterId] = useState<string>('');
  const [loading, setLoading] = useState<boolean>(true);

  useEffect(() => {
    async function loadData() {
      try {
        const data = await api.getConvergence();
        setClusters(data);
        if (data.length > 0) {
          setSelectedClusterId(data[0].cluster_id);
        }
      } catch (err) {
        console.error('Error loading story convergence clusters:', err);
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
        <span className="text-sm font-medium text-slate-500">Clustering Cross-Source Threat Narratives...</span>
      </div>
    );
  }

  const selectedCluster = clusters.find((c) => c.cluster_id === selectedClusterId) || clusters[0];

  return (
    <div className="space-y-6">
      {/* Header Banner */}
      <div className="bg-white border border-slate-100 rounded-3xl p-6 sm:p-8 shadow-clean">
        <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
          <div>
            <div className="inline-flex items-center space-x-2 px-3 py-1 rounded-full bg-orange-50 border border-orange-200 text-orange-700 text-xs font-bold font-mono uppercase tracking-wider mb-2">
              <Layers className="w-3.5 h-3.5 text-orange-600" />
              <span>Multi-Source Cluster Consensus</span>
            </div>
            <h2 className="text-2xl font-extrabold text-slate-900 tracking-tight">
              Cross-Source Story Convergence & Divergence View
            </h2>
            <p className="text-sm text-slate-500 mt-1 max-w-2xl">
              Inspect how distinct news outlets framed the <em>exact same</em> cybersecurity incident. Highlights significant variance in impact severity, framing hype, and technical substance.
            </p>
          </div>

          <div className="flex items-center space-x-2 font-mono">
            <span className="text-xs font-bold text-slate-500">Incident:</span>
            <select
              value={selectedClusterId}
              onChange={(e) => setSelectedClusterId(e.target.value)}
              className="bg-slate-50 border border-slate-200 rounded-xl px-3 py-2 text-xs font-bold text-slate-900 focus:outline-none focus:border-orange-500"
            >
              {clusters.map((c) => (
                <option key={c.cluster_id} value={c.cluster_id}>
                  {c.topic}
                </option>
              ))}
            </select>
          </div>
        </div>

        {/* Selected Incident Statistics */}
        {selectedCluster && (
          <div className="grid grid-cols-2 md:grid-cols-4 gap-3 mt-6 pt-6 border-t border-slate-100 font-mono">
            <div className="p-4 bg-slate-50 rounded-2xl border border-slate-100">
              <span className="text-[10px] text-slate-400 block uppercase font-bold">Source Divergence Score</span>
              <span className={`text-2xl font-extrabold ${selectedCluster.divergence_score > 60 ? 'text-rose-600' : 'text-orange-600'}`}>
                {selectedCluster.divergence_score} <span className="text-xs text-slate-400">/ 100</span>
              </span>
              <span className="text-[10px] text-slate-500 block mt-0.5">
                {selectedCluster.divergence_score > 60 ? 'Extreme Framing Disparity' : 'Moderate Convergence'}
              </span>
            </div>

            <div className="p-4 bg-slate-50 rounded-2xl border border-slate-100">
              <span className="text-[10px] text-slate-400 block uppercase font-bold">Consensus Significance</span>
              <span className="text-2xl font-extrabold text-slate-900">
                {selectedCluster.consensus_significance} <span className="text-xs text-slate-400">/ 5</span>
              </span>
              <span className="text-[10px] text-slate-500 block mt-0.5">
                ±{selectedCluster.significance_spread} Std Dev
              </span>
            </div>

            <div className="p-4 bg-slate-50 rounded-2xl border border-slate-100">
              <span className="text-[10px] text-slate-400 block uppercase font-bold">Primary Threat Class</span>
              <span className="text-base font-extrabold text-orange-600 block truncate">
                {selectedCluster.primary_attack}
              </span>
              <span className="text-[10px] text-slate-500 block mt-0.5 truncate">
                {selectedCluster.primary_industry}
              </span>
            </div>

            <div className="p-4 bg-slate-50 rounded-2xl border border-slate-100">
              <span className="text-[10px] text-slate-400 block uppercase font-bold">Reporting Outlets</span>
              <span className="text-2xl font-extrabold text-emerald-600">
                {selectedCluster.outlets_count} <span className="text-xs text-slate-400">Sources</span>
              </span>
              <span className="text-[10px] text-slate-500 block mt-0.5">
                Evaluated
              </span>
            </div>
          </div>
        )}
      </div>

      {/* Outlets Side-by-Side Comparison Grid */}
      {selectedCluster && (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {selectedCluster.outlets.map((outlet, idx) => (
            <div
              key={idx}
              className="bg-white border border-slate-100 rounded-3xl p-6 shadow-clean flex flex-col justify-between hover:shadow-orange-glow transition-all"
            >
              <div>
                <div className="flex items-center justify-between mb-2">
                  <span className="font-extrabold text-sm text-slate-900 font-mono">{outlet.source}</span>
                  <span
                    className={`text-[10px] font-bold px-2.5 py-0.5 rounded-full border font-mono ${
                      outlet.framing === 'Sensational/Alarmist'
                        ? 'bg-rose-50 text-rose-700 border-rose-200'
                        : outlet.framing === 'Technical/Substantive'
                        ? 'bg-emerald-50 text-emerald-700 border-emerald-200'
                        : 'bg-slate-100 text-slate-700 border-slate-200'
                    }`}
                  >
                    {outlet.framing}
                  </span>
                </div>

                <h4 className="text-xs font-bold text-slate-800 line-clamp-2 leading-relaxed mb-3">
                  "{outlet.title}"
                </h4>

                <div className="grid grid-cols-3 gap-1.5 p-3 rounded-2xl bg-slate-50 border border-slate-100 text-[10px] font-mono mb-2 text-center">
                  <div>
                    <span className="text-slate-400 block uppercase">Sig</span>
                    <span className="font-bold text-slate-800">{outlet.significance_score} / 5</span>
                  </div>
                  <div>
                    <span className="text-slate-400 block uppercase">Alarm</span>
                    <span className={`font-bold ${outlet.alarmist_score > 60 ? 'text-rose-600' : 'text-slate-800'}`}>
                      {outlet.alarmist_score}
                    </span>
                  </div>
                  <div>
                    <span className="text-slate-400 block uppercase">Tech</span>
                    <span className="font-bold text-emerald-600">{outlet.technical_score}</span>
                  </div>
                </div>
              </div>

              <div className="pt-3 border-t border-slate-100 flex items-center justify-between text-[11px] text-slate-400 font-mono">
                <span className="truncate">{outlet.source_domain}</span>
                {outlet.url && (
                  <a
                    href={outlet.url}
                    target="_blank"
                    rel="noreferrer"
                    className="text-orange-600 hover:text-orange-700 font-bold flex items-center space-x-1"
                  >
                    <span>View Article</span>
                    <ExternalLink className="w-3 h-3" />
                  </a>
                )}
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
};
