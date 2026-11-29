import React, { useState, useEffect } from 'react';
import { Grid, BarChart, Info } from 'lucide-react';
import { api } from '../services/api';
import { HeatmapMatrix, ChiSquareTestItem } from '../types/bias';

export const BiasHeatmaps: React.FC = () => {
  const [heatmaps, setHeatmaps] = useState<HeatmapMatrix | null>(null);
  const [chiSquares, setChiSquares] = useState<ChiSquareTestItem[]>([]);
  const [selectedDimension, setSelectedDimension] = useState<'attack' | 'industry' | 'location' | 'significance'>('attack');
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    async function loadData() {
      try {
        const [hmData, chiData] = await Promise.all([
          api.getHeatmaps(),
          api.getChiSquare()
        ]);
        setHeatmaps(hmData);
        setChiSquares(chiData);
      } catch (err) {
        console.error('Error loading heatmap data:', err);
      } finally {
        setLoading(false);
      }
    }
    loadData();
  }, []);

  if (loading || !heatmaps) {
    return (
      <div className="bg-white rounded-3xl p-8 border border-slate-100 shadow-clean flex items-center justify-center space-x-3">
        <div className="w-5 h-5 border-2 border-orange-500 border-t-transparent rounded-full animate-spin"></div>
        <span className="text-sm font-medium text-slate-500">Computing Contingency Matrices & Chi-Square Tests...</span>
      </div>
    );
  }

  // Active matrix configuration
  let columns: (string | number)[] = [];
  let matrixData: Array<{ source: string; total: number; [key: string]: any }> = [];
  let currentChiKey = 'attack_type';

  if (selectedDimension === 'attack') {
    columns = heatmaps.attack_type_heatmap.columns;
    matrixData = heatmaps.attack_type_heatmap.data;
    currentChiKey = 'attack_type';
  } else if (selectedDimension === 'industry') {
    columns = heatmaps.industry_heatmap.columns;
    matrixData = heatmaps.industry_heatmap.data;
    currentChiKey = 'affected_industry';
  } else if (selectedDimension === 'location') {
    columns = heatmaps.location_heatmap.columns;
    matrixData = heatmaps.location_heatmap.data;
    currentChiKey = 'location';
  } else {
    columns = heatmaps.significance_heatmap.columns;
    matrixData = heatmaps.significance_heatmap.data;
    currentChiKey = 'significance_score';
  }

  const currentChi = chiSquares.find((c) => c.feature === currentChiKey);

  let maxCellVal = 1;
  matrixData.forEach((row) => {
    columns.forEach((col) => {
      const val = Number(row[String(col)] || 0);
      if (val > maxCellVal) maxCellVal = val;
    });
  });

  const getHeatmapColor = (val: number, max: number) => {
    if (val === 0) return 'bg-slate-50 text-slate-400 border border-slate-100';
    const intensity = val / max;
    if (intensity > 0.75) return 'bg-orange-500 text-white font-extrabold border border-orange-600 shadow-sm shadow-orange-500/30';
    if (intensity > 0.50) return 'bg-orange-300 text-slate-900 font-bold border border-orange-400';
    if (intensity > 0.25) return 'bg-orange-100 text-orange-950 font-semibold border border-orange-200';
    return 'bg-orange-50/70 text-slate-700 border border-orange-100';
  };

  return (
    <div className="space-y-6">
      {/* Dimension Selector Tabs */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 bg-white border border-slate-100 rounded-3xl p-6 shadow-clean">
        <div>
          <h3 className="text-lg font-extrabold text-slate-900 flex items-center space-x-2">
            <Grid className="w-5 h-5 text-orange-500" />
            <span>Cross-Source Coverage Heatmaps</span>
          </h3>
          <p className="text-xs text-slate-500 mt-0.5">
            Empirical contingency distributions across news sources and reporting sectors
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-1.5 bg-slate-50 p-1.5 rounded-2xl border border-slate-200">
          <button
            onClick={() => setSelectedDimension('attack')}
            className={`px-3 py-1.5 rounded-xl text-xs font-bold transition-all ${
              selectedDimension === 'attack'
                ? 'bg-orange-500 text-white shadow-sm'
                : 'text-slate-600 hover:text-slate-900'
            }`}
          >
            Attack Type
          </button>
          <button
            onClick={() => setSelectedDimension('industry')}
            className={`px-3 py-1.5 rounded-xl text-xs font-bold transition-all ${
              selectedDimension === 'industry'
                ? 'bg-orange-500 text-white shadow-sm'
                : 'text-slate-600 hover:text-slate-900'
            }`}
          >
            Affected Industry
          </button>
          <button
            onClick={() => setSelectedDimension('location')}
            className={`px-3 py-1.5 rounded-xl text-xs font-bold transition-all ${
              selectedDimension === 'location'
                ? 'bg-orange-500 text-white shadow-sm'
                : 'text-slate-600 hover:text-slate-900'
            }`}
          >
            Location / Region
          </button>
          <button
            onClick={() => setSelectedDimension('significance')}
            className={`px-3 py-1.5 rounded-xl text-xs font-bold transition-all ${
              selectedDimension === 'significance'
                ? 'bg-orange-500 text-white shadow-sm'
                : 'text-slate-600 hover:text-slate-900'
            }`}
          >
            Significance (0–5)
          </button>
        </div>
      </div>

      {/* Chi-Square Test Banner */}
      {currentChi && (
        <div className="bg-white border border-slate-100 rounded-3xl p-6 shadow-clean flex flex-col md:flex-row md:items-center justify-between gap-4">
          <div className="flex items-start space-x-3">
            <div className={`p-2.5 rounded-2xl mt-0.5 ${currentChi.reject_null ? 'bg-orange-50 text-orange-600 border border-orange-200' : 'bg-slate-100 text-slate-500'}`}>
              <BarChart className="w-5 h-5" />
            </div>
            <div>
              <div className="flex items-center space-x-2">
                <span className="text-sm font-extrabold text-slate-900 font-mono">
                  Chi-Square Test of Independence (χ²)
                </span>
                <span
                  className={`text-[11px] font-bold px-2.5 py-0.5 rounded-full font-mono ${
                    currentChi.reject_null
                      ? 'bg-rose-50 text-rose-700 border border-rose-200'
                      : 'bg-slate-100 text-slate-600'
                  }`}
                >
                  {currentChi.reject_null ? 'H₀ REJECTED (p < 0.05)' : 'FAIL TO REJECT H₀'}
                </span>
              </div>
              <p className="text-xs text-slate-600 mt-1 max-w-2xl leading-relaxed">
                {currentChi.interpretation}
              </p>
            </div>
          </div>

          <div className="flex items-center space-x-4 bg-slate-50 px-4 py-2.5 rounded-2xl border border-slate-100 shrink-0 text-xs font-mono">
            <div>
              <span className="text-slate-400 block text-[10px]">χ² STAT</span>
              <span className="text-orange-600 font-bold text-sm">{currentChi.chi2_statistic}</span>
            </div>
            <div className="w-px h-8 bg-slate-200"></div>
            <div>
              <span className="text-slate-400 block text-[10px]">P-VALUE</span>
              <span className="text-emerald-600 font-bold text-sm">
                {currentChi.p_value < 0.0001 ? '< 0.0001' : currentChi.p_value.toFixed(4)}
              </span>
            </div>
            <div className="w-px h-8 bg-slate-200"></div>
            <div>
              <span className="text-slate-400 block text-[10px]">DF</span>
              <span className="text-slate-700 font-bold text-sm">{currentChi.degrees_of_freedom}</span>
            </div>
          </div>
        </div>
      )}

      {/* Heatmap Matrix Table */}
      <div className="bg-white border border-slate-100 rounded-3xl overflow-hidden shadow-clean">
        <div className="overflow-x-auto">
          <table className="w-full text-xs text-left border-collapse">
            <thead>
              <tr className="bg-slate-50 border-b border-slate-100 text-slate-500 font-mono">
                <th className="py-3 px-4 font-bold text-slate-900 sticky left-0 bg-slate-50 z-10 w-44">
                  News Source
                </th>
                <th className="py-3 px-2 text-center text-slate-400">Total</th>
                {columns.map((col, idx) => (
                  <th key={idx} className="py-3 px-3 text-center whitespace-nowrap min-w-[90px] font-bold">
                    {String(col)}
                  </th>
                ))}
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100 font-mono">
              {matrixData.map((row, rIdx) => (
                <tr key={rIdx} className="hover:bg-slate-50/60 transition-colors">
                  <td className="py-2.5 px-4 font-bold text-slate-800 sticky left-0 bg-white hover:bg-slate-50 z-10 border-r border-slate-100 flex items-center justify-between">
                    <span>{row.source}</span>
                  </td>
                  <td className="py-2.5 px-2 text-center font-bold text-slate-500 bg-slate-50/50">
                    {row.total}
                  </td>
                  {columns.map((col, cIdx) => {
                    const count = Number(row[String(col)] || 0);
                    const pct = row.total > 0 ? ((count / row.total) * 100).toFixed(0) : 0;
                    return (
                      <td key={cIdx} className="p-1 text-center">
                        <div
                          className={`py-2 px-1 rounded-xl transition-all cursor-default ${getHeatmapColor(
                            count,
                            maxCellVal
                          )}`}
                          title={`${row.source} reported ${count} times on ${col} (${pct}% of its coverage)`}
                        >
                          <span className="text-xs">{count}</span>
                          {count > 0 && <span className="block text-[9px] opacity-80">{pct}%</span>}
                        </div>
                      </td>
                    );
                  })}
                </tr>
              ))}
            </tbody>
          </table>
        </div>

        {/* Legend */}
        <div className="p-4 bg-slate-50 border-t border-slate-100 flex flex-wrap items-center justify-between gap-3 text-xs text-slate-500">
          <div className="flex items-center space-x-2">
            <span>Coverage Intensity:</span>
            <div className="flex items-center space-x-1 font-mono">
              <span className="w-6 h-5 rounded-lg bg-slate-100 border border-slate-200 inline-block text-[10px] text-center text-slate-400">0</span>
              <span className="w-6 h-5 rounded-lg bg-orange-100 border border-orange-200 inline-block text-[10px] text-center text-orange-800">Low</span>
              <span className="w-6 h-5 rounded-lg bg-orange-300 border border-orange-400 inline-block text-[10px] text-center text-slate-900">Mid</span>
              <span className="w-6 h-5 rounded-lg bg-orange-500 border border-orange-600 inline-block text-[10px] text-center text-white font-bold">High</span>
            </div>
          </div>
          <span className="font-mono text-[11px] text-slate-400">
            Hover over any cell to view exact article count and normalized percentage
          </span>
        </div>
      </div>
    </div>
  );
};
