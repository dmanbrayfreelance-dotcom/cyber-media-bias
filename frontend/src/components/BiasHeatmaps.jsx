import React, { useState, useEffect } from 'react';
import { Grid, BarChart, Layers, AlertTriangle } from 'lucide-react';
import { api } from '../services/api';

export const BiasHeatmaps = () => {
    const [heatmaps, setHeatmaps] = useState(null);
    const [chiSquares, setChiSquares] = useState([]);
    const [bias4d, setBias4d] = useState(null);
    const [selectedDimension, setSelectedDimension] = useState('attack');
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState(null);

    useEffect(() => {
        async function loadData() {
            try {
                const [hmData, chiData, b4dData] = await Promise.all([
                    api.getHeatmaps(),
                    api.getChiSquare(),
                    api.getBias4D(10),
                ]);
                setHeatmaps(hmData);
                setChiSquares(chiData);
                setBias4d(b4dData);
            } catch (err) {
                setError(err.message || 'Failed to load heatmap and 4D bias analytics.');
            } finally {
                setLoading(false);
            }
        }
        loadData();
    }, []);

    if (loading) {
        return (
            <div className="bg-white rounded-3xl p-8 border border-slate-100 shadow-clean flex items-center justify-center space-x-3">
                <div className="w-5 h-5 border-2 border-orange-500 border-t-transparent rounded-full animate-spin" />
                <span className="text-sm font-medium text-slate-500">Computing Contingency Matrices, Chi-Square Tests & 4D Bias Scorecards...</span>
            </div>
        );
    }

    if (error || !heatmaps) {
        return (
            <div className="bg-rose-50 border border-rose-200 rounded-3xl p-6 text-rose-700 text-xs flex items-center space-x-2">
                <AlertTriangle className="w-4 h-4 shrink-0" />
                <span>{error || 'Heatmap analytics are currently unavailable.'}</span>
            </div>
        );
    }

    let columns = [];
    let matrixData = [];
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

    const getHeatmapColor = (val, max) => {
        if (val === 0) return 'bg-slate-50 text-slate-400 border border-slate-100';
        const intensity = val / max;
        if (intensity > 0.75) return 'bg-orange-500 text-white font-extrabold border border-orange-600 shadow-sm shadow-orange-500/30';
        if (intensity > 0.50) return 'bg-orange-300 text-slate-900 font-bold border border-orange-400';
        if (intensity > 0.25) return 'bg-orange-100 text-orange-950 font-semibold border border-orange-200';
        return 'bg-orange-50/70 text-slate-700 border border-orange-100';
    };

    return (
        <div className="space-y-6">
            <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 bg-white border border-slate-100 rounded-3xl p-6 shadow-clean">
                <div>
                    <h3 className="text-lg font-extrabold text-slate-900 flex items-center space-x-2">
                        <Grid className="w-5 h-5 text-orange-500" />
                        <span>Cross-Source Coverage Heatmaps</span>
                    </h3>
                    <p className="text-xs text-slate-500 mt-0.5">Empirical contingency distributions across news sources and reporting sectors</p>
                </div>
                <div className="flex flex-wrap items-center gap-1.5 bg-slate-50 p-1.5 rounded-2xl border border-slate-200">
                    {[
                        ['attack', 'Attack Type'],
                        ['industry', 'Affected Industry'],
                        ['location', 'Location / Region'],
                        ['significance', 'Significance (0–5)'],
                    ].map(([key, label]) => (
                        <button
                            key={key}
                            onClick={() => setSelectedDimension(key)}
                            className={`px-3 py-1.5 rounded-xl text-xs font-bold transition-all ${
                                selectedDimension === key ? 'bg-orange-500 text-white shadow-sm' : 'text-slate-600 hover:text-slate-900'
                            }`}
                        >
                            {label}
                        </button>
                    ))}
                </div>
            </div>

            {currentChi && (
                <div className="bg-white border border-slate-100 rounded-3xl p-6 shadow-clean flex flex-col md:flex-row md:items-center justify-between gap-4">
                    <div className="flex items-start space-x-3 min-w-0">
                        <div className={`p-2.5 rounded-2xl mt-0.5 shrink-0 ${currentChi.reject_null ? 'bg-orange-50 text-orange-600 border border-orange-200' : 'bg-slate-100 text-slate-500'}`}>
                            <BarChart className="w-5 h-5" />
                        </div>
                        <div className="min-w-0">
                            <div className="flex flex-wrap items-center gap-2">
                                <span className="text-sm font-extrabold text-slate-900 font-mono">Chi-Square Test of Independence (χ²)</span>
                                <span className={`text-[11px] font-bold px-2.5 py-0.5 rounded-full font-mono ${
                                    currentChi.reject_null ? 'bg-rose-50 text-rose-700 border border-rose-200' : 'bg-slate-100 text-slate-600'
                                }`}>
                                    {currentChi.reject_null ? 'H₀ REJECTED (p < 0.05)' : 'FAIL TO REJECT H₀ (p ≥ 0.05)'}
                                </span>
                                {currentChi.cramers_v != null && (
                                    <span className="text-[10px] font-bold px-2 py-0.5 rounded-full font-mono bg-orange-50 text-orange-700 border border-orange-200">
                                        Cramér's V: {currentChi.cramers_v} ({currentChi.effect_size_label})
                                    </span>
                                )}
                                {currentChi.expected_cells_total != null && currentChi.expected_cells_below_five != null && (
                                    <span className={`text-[10px] font-bold px-2 py-0.5 rounded-full font-mono ${
                                        currentChi.assumptions_met ? 'bg-emerald-50 text-emerald-700 border border-emerald-200' : 'bg-amber-50 text-amber-700 border border-amber-200'
                                    }`}>
                                        Expected &lt; 5: {currentChi.expected_cells_below_five}/{currentChi.expected_cells_total}
                                    </span>
                                )}
                            </div>
                            <p className="text-xs text-slate-600 mt-1 max-w-2xl leading-relaxed break-words">{currentChi.interpretation}</p>
                            {currentChi.collapsed_diagnostics && (
                                <p className="text-[11px] font-mono text-slate-500 mt-1 break-words">
                                    Collapsed sparse-category diagnostic: χ²={currentChi.collapsed_diagnostics.chi2_statistic}, p={currentChi.collapsed_diagnostics.p_value.toExponential(2)}, Cramér's V={currentChi.collapsed_diagnostics.cramers_v}, cells&lt;5={currentChi.collapsed_diagnostics.expected_cells_below_five}/{currentChi.collapsed_diagnostics.expected_cells_total}
                                </p>
                            )}
                        </div>
                    </div>
                    <div className="flex items-center space-x-4 bg-slate-50 px-4 py-2.5 rounded-2xl border border-slate-100 shrink-0 text-xs font-mono">
                        <div>
                            <span className="text-slate-400 block text-[10px]">χ² STAT</span>
                            <span className="text-orange-600 font-bold text-sm">{currentChi.chi2_statistic}</span>
                        </div>
                        <div className="w-px h-8 bg-slate-200" />
                        <div>
                            <span className="text-slate-400 block text-[10px]">P-VALUE</span>
                            <span className="text-emerald-600 font-bold text-sm">{currentChi.p_value < 0.0001 ? '< 0.0001' : currentChi.p_value.toFixed(4)}</span>
                        </div>
                        <div className="w-px h-8 bg-slate-200" />
                        <div>
                            <span className="text-slate-400 block text-[10px]">DF</span>
                            <span className="text-slate-700 font-bold text-sm">{currentChi.degrees_of_freedom}</span>
                        </div>
                    </div>
                </div>
            )}

            <div className="bg-white border border-slate-100 rounded-3xl overflow-hidden shadow-clean">
                <div className="overflow-x-auto">
                    <table className="w-full text-xs text-left border-collapse">
                        <thead>
                            <tr className="bg-slate-50 border-b border-slate-100 text-slate-500 font-mono">
                                <th className="py-2.5 px-3 font-bold text-slate-900 sticky left-0 bg-slate-50 z-10 min-w-[140px] w-40">News Source</th>
                                <th className="py-2.5 px-2 text-center text-slate-400 whitespace-nowrap">Total</th>
                                {columns.map((col, idx) => (
                                    <th key={idx} className="py-2.5 px-1.5 text-center whitespace-normal break-words leading-tight min-w-[72px] max-w-[110px] text-[11px] font-bold">{String(col)}</th>
                                ))}
                            </tr>
                        </thead>
                        <tbody className="divide-y divide-slate-100 font-mono">
                            {matrixData.map((row, rIdx) => (
                                <tr key={rIdx} className="hover:bg-slate-50/60 transition-colors">
                                    <td className="py-2.5 px-3 font-bold text-slate-800 sticky left-0 bg-white hover:bg-slate-50 z-10 border-r border-slate-100 whitespace-nowrap">
                                        {row.source}
                                    </td>
                                    <td className="py-2.5 px-2 text-center font-bold text-slate-500 bg-slate-50/50">{row.total}</td>
                                    {columns.map((col, cIdx) => {
                                        const count = Number(row[String(col)] || 0);
                                        const pct = row.total > 0 ? ((count / row.total) * 100).toFixed(0) : 0;
                                        return (
                                            <td key={cIdx} className="p-1 text-center">
                                                <div
                                                    className={`py-2 px-1 rounded-xl transition-all cursor-default ${getHeatmapColor(count, maxCellVal)}`}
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
                    <span className="font-mono text-[11px] text-slate-400">Hover over any cell to view exact article count and normalized percentage</span>
                </div>
            </div>

            {bias4d && bias4d.sources && bias4d.sources.length > 0 && (
                <div className="bg-white border border-slate-100 rounded-3xl p-6 sm:p-8 shadow-clean space-y-4">
                    <div className="flex flex-col md:flex-row md:items-center justify-between gap-2 pb-4 border-b border-slate-100">
                        <div>
                            <h3 className="text-lg font-extrabold text-slate-900 flex items-center space-x-2">
                                <Layers className="w-5 h-5 text-orange-500" />
                                <span>Four-Dimensional Source Bias Scorecard</span>
                            </h3>
                            <p className="text-xs text-slate-500 mt-0.5">{bias4d.methodology_note}</p>
                        </div>
                        <span className="text-xs font-mono font-bold px-3 py-1 rounded-full bg-slate-50 border border-slate-200 text-slate-600 self-start md:self-auto shrink-0">
                            Corpus Mean Sig: {bias4d.corpus_mean_significance}/5 ({bias4d.sources_evaluated} outlets ≥10 articles)
                        </span>
                    </div>
                    <div className="overflow-x-auto">
                        <table className="w-full text-xs text-left font-mono border-collapse">
                            <thead>
                                <tr className="bg-slate-50 border-b border-slate-200 text-slate-500">
                                    <th className="py-2.5 px-3 font-bold text-slate-800">Source (n)</th>
                                    <th className="py-2.5 px-3 text-center">4D Index</th>
                                    <th className="py-2.5 px-3 text-center">Location Bias</th>
                                    <th className="py-2.5 px-3 text-center">Significance (Δ)</th>
                                    <th className="py-2.5 px-3 text-center">Attack Bias</th>
                                    <th className="py-2.5 px-3 text-center">Industry Bias</th>
                                    <th className="py-2.5 px-3 text-center">Uncertainty</th>
                                </tr>
                            </thead>
                            <tbody className="divide-y divide-slate-100">
                                {bias4d.sources.slice(0, 15).map((s) => (
                                    <tr key={s.source} className="hover:bg-slate-50/70">
                                        <td className="py-2.5 px-3 font-bold text-slate-900">
                                            {s.source} <span className="text-slate-400 font-normal">({s.article_count})</span>
                                        </td>
                                        <td className="py-2.5 px-3 text-center font-extrabold text-orange-600">{s.bias_index_4d}</td>
                                        <td className="py-2.5 px-3 text-center">
                                            <span className="font-bold text-slate-800">{s.location_bias.bias_score_0_100}</span>
                                            <span className="block text-[10px] text-slate-400">{s.location_bias.top_category} ({s.location_bias.top_share_pct}%)</span>
                                        </td>
                                        <td className="py-2.5 px-3 text-center">
                                            <span className="font-bold text-slate-800">{s.significance_bias.bias_score_0_100}</span>
                                            <span className={`block text-[10px] ${s.significance_delta >= 0 ? 'text-rose-600' : 'text-emerald-600'}`}>
                                                μ={s.mean_significance} ({s.significance_delta >= 0 ? '+' : ''}{s.significance_delta})
                                            </span>
                                        </td>
                                        <td className="py-2.5 px-3 text-center">
                                            <span className="font-bold text-slate-800">{s.attack_type_bias.bias_score_0_100}</span>
                                            <span className="block text-[10px] text-slate-400">{s.attack_type_bias.top_category} ({s.attack_type_bias.top_share_pct}%)</span>
                                        </td>
                                        <td className="py-2.5 px-3 text-center">
                                            <span className="font-bold text-slate-800">{s.industry_bias.bias_score_0_100}</span>
                                            <span className="block text-[10px] text-slate-400">{s.industry_bias.top_category} ({s.industry_bias.top_share_pct}%)</span>
                                        </td>
                                        <td className="py-2.5 px-3 text-center">
                                            <span className={`px-2 py-0.5 rounded-full text-[10px] font-bold ${
                                                s.sparse_source ? 'bg-amber-50 text-amber-700 border border-amber-200' : 'bg-emerald-50 text-emerald-700 border border-emerald-200'
                                            }`}>
                                                {s.sparse_source ? 'Sparse (n<20)' : 'Adequate'}
                                            </span>
                                        </td>
                                    </tr>
                                ))}
                            </tbody>
                        </table>
                    </div>
                </div>
            )}
        </div>
    );
};
