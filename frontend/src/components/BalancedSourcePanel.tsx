import React from 'react';
import { Compass, CheckCircle2, ShieldCheck, AlertCircle } from 'lucide-react';

interface BalancedSourcePanelProps {
  analyzedSource: string;
  sourceCategory?: string;
  recommendations: Array<{
    source: string;
    source_domain: string;
    reason: string;
    composite_entropy: number;
    coverage_highlight: string;
  }>;
}

export const BalancedSourcePanel: React.FC<BalancedSourcePanelProps> = ({
  analyzedSource,
  sourceCategory,
  recommendations
}) => {
  return (
    <div className="bg-white border border-slate-100 rounded-3xl p-6 sm:p-8 shadow-clean">
      <div className="flex items-center justify-between mb-4 border-b border-slate-100 pb-3">
        <div className="flex items-center space-x-2.5">
          <div className="p-2.5 bg-emerald-50 rounded-2xl text-emerald-600 border border-emerald-200">
            <Compass className="w-5 h-5" />
          </div>
          <div>
            <h3 className="text-base font-extrabold text-slate-900">Cognitive De-Biasing & Balanced Outlets</h3>
            <p className="text-xs text-slate-500">
              Cross-coverage suggestions to mitigate echo-chamber and alarmist blind spots
            </p>
          </div>
        </div>
        {sourceCategory && (
          <span className="text-xs px-3 py-1 rounded-full bg-slate-100 text-slate-700 font-mono font-bold">
            Origin: {sourceCategory.split('(')[0]}
          </span>
        )}
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-4 mb-4">
        {recommendations.map((rec, idx) => (
          <div
            key={idx}
            className="p-4 rounded-2xl bg-slate-50 border border-slate-100 hover:border-orange-200 hover:bg-orange-50/20 transition-all flex flex-col justify-between"
          >
            <div>
              <div className="flex items-center justify-between mb-1.5">
                <span className="font-extrabold text-sm text-slate-900 font-mono flex items-center space-x-1.5">
                  <ShieldCheck className="w-4 h-4 text-emerald-600" />
                  <span>{rec.source}</span>
                </span>
                <span className="text-[11px] font-mono font-bold px-2.5 py-0.5 rounded-full bg-emerald-50 text-emerald-700 border border-emerald-200">
                  H_norm: {(rec.composite_entropy * 100).toFixed(0)}%
                </span>
              </div>
              <p className="text-xs font-bold text-orange-600 mb-1">{rec.reason}</p>
              <p className="text-xs text-slate-600 leading-relaxed">{rec.coverage_highlight}</p>
            </div>

            <div className="mt-3 pt-2.5 border-t border-slate-200/60 flex items-center justify-between text-[11px] text-slate-400 font-mono">
              <span>{rec.source_domain}</span>
              <span className="text-emerald-700 font-bold flex items-center space-x-1">
                <CheckCircle2 className="w-3.5 h-3.5" />
                <span>Recommended Counter-Angle</span>
              </span>
            </div>
          </div>
        ))}
      </div>

      <div className="p-3.5 bg-orange-50/60 border border-orange-200 rounded-2xl flex items-start space-x-2.5 text-xs text-slate-700 leading-relaxed">
        <AlertCircle className="w-4 h-4 text-orange-600 mt-0.5 shrink-0" />
        <p>
          <strong className="text-orange-900">Analytical Methodology:</strong> High-entropy news sources maintain broader reporting coverage across diverse industry sectors and global regions, significantly attenuating the availability heuristic that overestimates ransomware frequency.
        </p>
      </div>
    </div>
  );
};
