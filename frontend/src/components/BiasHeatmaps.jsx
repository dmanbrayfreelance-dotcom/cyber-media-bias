import { jsx as _jsx, jsxs as _jsxs } from "react/jsx-runtime";
import React, { useState, useEffect } from 'react';
import { Grid, BarChart } from 'lucide-react';
import { api } from '../services/api';
export const BiasHeatmaps = () => {
    const [heatmaps, setHeatmaps] = useState(null);
    const [chiSquares, setChiSquares] = useState([]);
    const [selectedDimension, setSelectedDimension] = useState('attack');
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
            }
            catch (err) {
                console.error('Error loading heatmap data:', err);
            }
            finally {
                setLoading(false);
            }
        }
        loadData();
    }, []);
    if (loading || !heatmaps) {
        return (_jsxs("div", { className: "bg-white rounded-3xl p-8 border border-slate-100 shadow-clean flex items-center justify-center space-x-3", children: [_jsx("div", { className: "w-5 h-5 border-2 border-orange-500 border-t-transparent rounded-full animate-spin" }), _jsx("span", { className: "text-sm font-medium text-slate-500", children: "Computing Contingency Matrices & Chi-Square Tests..." })] }));
    }
    // Active matrix configuration
    let columns = [];
    let matrixData = [];
    let currentChiKey = 'attack_type';
    if (selectedDimension === 'attack') {
        columns = heatmaps.attack_type_heatmap.columns;
        matrixData = heatmaps.attack_type_heatmap.data;
        currentChiKey = 'attack_type';
    }
    else if (selectedDimension === 'industry') {
        columns = heatmaps.industry_heatmap.columns;
        matrixData = heatmaps.industry_heatmap.data;
        currentChiKey = 'affected_industry';
    }
    else if (selectedDimension === 'location') {
        columns = heatmaps.location_heatmap.columns;
        matrixData = heatmaps.location_heatmap.data;
        currentChiKey = 'location';
    }
    else {
        columns = heatmaps.significance_heatmap.columns;
        matrixData = heatmaps.significance_heatmap.data;
        currentChiKey = 'significance_score';
    }
    const currentChi = chiSquares.find((c) => c.feature === currentChiKey);
    let maxCellVal = 1;
    matrixData.forEach((row) => {
        columns.forEach((col) => {
            const val = Number(row[String(col)] || 0);
            if (val > maxCellVal)
                maxCellVal = val;
        });
    });
    const getHeatmapColor = (val, max) => {
        if (val === 0)
            return 'bg-slate-50 text-slate-400 border border-slate-100';
        const intensity = val / max;
        if (intensity > 0.75)
            return 'bg-orange-500 text-white font-extrabold border border-orange-600 shadow-sm shadow-orange-500/30';
        if (intensity > 0.50)
            return 'bg-orange-300 text-slate-900 font-bold border border-orange-400';
        if (intensity > 0.25)
            return 'bg-orange-100 text-orange-950 font-semibold border border-orange-200';
        return 'bg-orange-50/70 text-slate-700 border border-orange-100';
    };
    return (_jsxs("div", { className: "space-y-6", children: [_jsxs("div", { className: "flex flex-col sm:flex-row sm:items-center justify-between gap-3 bg-white border border-slate-100 rounded-3xl p-6 shadow-clean", children: [_jsxs("div", { children: [_jsxs("h3", { className: "text-lg font-extrabold text-slate-900 flex items-center space-x-2", children: [_jsx(Grid, { className: "w-5 h-5 text-orange-500" }), _jsx("span", { children: "Cross-Source Coverage Heatmaps" })] }), _jsx("p", { className: "text-xs text-slate-500 mt-0.5", children: "Empirical contingency distributions across news sources and reporting sectors" })] }), _jsxs("div", { className: "flex flex-wrap items-center gap-1.5 bg-slate-50 p-1.5 rounded-2xl border border-slate-200", children: [_jsx("button", { onClick: () => setSelectedDimension('attack'), className: `px-3 py-1.5 rounded-xl text-xs font-bold transition-all ${selectedDimension === 'attack'
                                    ? 'bg-orange-500 text-white shadow-sm'
                                    : 'text-slate-600 hover:text-slate-900'}`, children: "Attack Type" }), _jsx("button", { onClick: () => setSelectedDimension('industry'), className: `px-3 py-1.5 rounded-xl text-xs font-bold transition-all ${selectedDimension === 'industry'
                                    ? 'bg-orange-500 text-white shadow-sm'
                                    : 'text-slate-600 hover:text-slate-900'}`, children: "Affected Industry" }), _jsx("button", { onClick: () => setSelectedDimension('location'), className: `px-3 py-1.5 rounded-xl text-xs font-bold transition-all ${selectedDimension === 'location'
                                    ? 'bg-orange-500 text-white shadow-sm'
                                    : 'text-slate-600 hover:text-slate-900'}`, children: "Location / Region" }), _jsx("button", { onClick: () => setSelectedDimension('significance'), className: `px-3 py-1.5 rounded-xl text-xs font-bold transition-all ${selectedDimension === 'significance'
                                    ? 'bg-orange-500 text-white shadow-sm'
                                    : 'text-slate-600 hover:text-slate-900'}`, children: "Significance (0\u20135)" })] })] }), currentChi && (_jsxs("div", { className: "bg-white border border-slate-100 rounded-3xl p-6 shadow-clean flex flex-col md:flex-row md:items-center justify-between gap-4", children: [_jsxs("div", { className: "flex items-start space-x-3", children: [_jsx("div", { className: `p-2.5 rounded-2xl mt-0.5 ${currentChi.reject_null ? 'bg-orange-50 text-orange-600 border border-orange-200' : 'bg-slate-100 text-slate-500'}`, children: _jsx(BarChart, { className: "w-5 h-5" }) }), _jsxs("div", { children: [_jsxs("div", { className: "flex items-center space-x-2", children: [_jsx("span", { className: "text-sm font-extrabold text-slate-900 font-mono", children: "Chi-Square Test of Independence (\u03C7\u00B2)" }), _jsx("span", { className: `text-[11px] font-bold px-2.5 py-0.5 rounded-full font-mono ${currentChi.reject_null
                                                    ? 'bg-rose-50 text-rose-700 border border-rose-200'
                                                    : 'bg-slate-100 text-slate-600'}`, children: currentChi.reject_null ? 'H₀ REJECTED (p < 0.05)' : 'EXPLORATORY / NOT REJECTED' }), currentChi.expected_cells_total != null && currentChi.expected_cells_below_five != null && (_jsxs("span", { className: `text-[10px] font-bold px-2 py-0.5 rounded-full font-mono ${currentChi.assumptions_met
                                                    ? 'bg-emerald-50 text-emerald-700 border border-emerald-200'
                                                    : 'bg-amber-50 text-amber-700 border border-amber-200'}`, children: ["Expected < 5: ", currentChi.expected_cells_below_five, "/", currentChi.expected_cells_total] }))] }), _jsx("p", { className: "text-xs text-slate-600 mt-1 max-w-2xl leading-relaxed", children: currentChi.interpretation })] })] }), _jsxs("div", { className: "flex items-center space-x-4 bg-slate-50 px-4 py-2.5 rounded-2xl border border-slate-100 shrink-0 text-xs font-mono", children: [_jsxs("div", { children: [_jsx("span", { className: "text-slate-400 block text-[10px]", children: "\u03C7\u00B2 STAT" }), _jsx("span", { className: "text-orange-600 font-bold text-sm", children: currentChi.chi2_statistic })] }), _jsx("div", { className: "w-px h-8 bg-slate-200" }), _jsxs("div", { children: [_jsx("span", { className: "text-slate-400 block text-[10px]", children: "P-VALUE" }), _jsx("span", { className: "text-emerald-600 font-bold text-sm", children: currentChi.p_value < 0.0001 ? '< 0.0001' : currentChi.p_value.toFixed(4) })] }), _jsx("div", { className: "w-px h-8 bg-slate-200" }), _jsxs("div", { children: [_jsx("span", { className: "text-slate-400 block text-[10px]", children: "DF" }), _jsx("span", { className: "text-slate-700 font-bold text-sm", children: currentChi.degrees_of_freedom })] })] })] })), _jsxs("div", { className: "bg-white border border-slate-100 rounded-3xl overflow-hidden shadow-clean", children: [_jsx("div", { className: "overflow-x-auto", children: _jsxs("table", { className: "w-full text-xs text-left border-collapse", children: [_jsx("thead", { children: _jsxs("tr", { className: "bg-slate-50 border-b border-slate-100 text-slate-500 font-mono", children: [_jsx("th", { className: "py-3 px-4 font-bold text-slate-900 sticky left-0 bg-slate-50 z-10 w-44", children: "News Source" }), _jsx("th", { className: "py-3 px-2 text-center text-slate-400", children: "Total" }), columns.map((col, idx) => (_jsx("th", { className: "py-3 px-3 text-center whitespace-nowrap min-w-[90px] font-bold", children: String(col) }, idx)))] }) }), _jsx("tbody", { className: "divide-y divide-slate-100 font-mono", children: matrixData.map((row, rIdx) => (_jsxs("tr", { className: "hover:bg-slate-50/60 transition-colors", children: [_jsx("td", { className: "py-2.5 px-4 font-bold text-slate-800 sticky left-0 bg-white hover:bg-slate-50 z-10 border-r border-slate-100 flex items-center justify-between", children: _jsx("span", { children: row.source }) }), _jsx("td", { className: "py-2.5 px-2 text-center font-bold text-slate-500 bg-slate-50/50", children: row.total }), columns.map((col, cIdx) => {
                                                const count = Number(row[String(col)] || 0);
                                                const pct = row.total > 0 ? ((count / row.total) * 100).toFixed(0) : 0;
                                                return (_jsx("td", { className: "p-1 text-center", children: _jsxs("div", { className: `py-2 px-1 rounded-xl transition-all cursor-default ${getHeatmapColor(count, maxCellVal)}`, title: `${row.source} reported ${count} times on ${col} (${pct}% of its coverage)`, children: [_jsx("span", { className: "text-xs", children: count }), count > 0 && _jsxs("span", { className: "block text-[9px] opacity-80", children: [pct, "%"] })] }) }, cIdx));
                                            })] }, rIdx))) })] }) }), _jsxs("div", { className: "p-4 bg-slate-50 border-t border-slate-100 flex flex-wrap items-center justify-between gap-3 text-xs text-slate-500", children: [_jsxs("div", { className: "flex items-center space-x-2", children: [_jsx("span", { children: "Coverage Intensity:" }), _jsxs("div", { className: "flex items-center space-x-1 font-mono", children: [_jsx("span", { className: "w-6 h-5 rounded-lg bg-slate-100 border border-slate-200 inline-block text-[10px] text-center text-slate-400", children: "0" }), _jsx("span", { className: "w-6 h-5 rounded-lg bg-orange-100 border border-orange-200 inline-block text-[10px] text-center text-orange-800", children: "Low" }), _jsx("span", { className: "w-6 h-5 rounded-lg bg-orange-300 border border-orange-400 inline-block text-[10px] text-center text-slate-900", children: "Mid" }), _jsx("span", { className: "w-6 h-5 rounded-lg bg-orange-500 border border-orange-600 inline-block text-[10px] text-center text-white font-bold", children: "High" })] })] }), _jsx("span", { className: "font-mono text-[11px] text-slate-400", children: "Hover over any cell to view exact article count and normalized percentage" })] })] })] }));
};
