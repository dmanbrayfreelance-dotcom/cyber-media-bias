import { jsx as _jsx, jsxs as _jsxs } from "react/jsx-runtime";
import React, { useState, useEffect } from 'react';
import { EyeOff } from 'lucide-react';
import { api } from '../services/api';
export const BlindSpotDetector = () => {
    const [blindSpots, setBlindSpots] = useState([]);
    const [loading, setLoading] = useState(true);
    useEffect(() => {
        async function loadData() {
            try {
                const data = await api.getBlindSpots();
                setBlindSpots(data);
            }
            catch (err) {
                console.error('Error loading blind spots:', err);
            }
            finally {
                setLoading(false);
            }
        }
        loadData();
    }, []);
    if (loading) {
        return (_jsxs("div", { className: "bg-white rounded-3xl p-8 border border-slate-100 shadow-clean flex items-center justify-center space-x-3", children: [_jsx("div", { className: "w-5 h-5 border-2 border-orange-500 border-t-transparent rounded-full animate-spin" }), _jsx("span", { className: "text-sm font-medium text-slate-500", children: "Computing Threat Narrative Blind-Spots..." })] }));
    }
    return (_jsx("div", { className: "space-y-6", children: _jsxs("div", { className: "bg-white border border-slate-100 rounded-3xl p-6 sm:p-8 shadow-clean", children: [_jsxs("div", { className: "flex flex-col md:flex-row md:items-center justify-between gap-2 mb-6 border-b border-slate-100 pb-4", children: [_jsxs("div", { className: "min-w-0", children: [_jsxs("h3", { className: "text-lg font-extrabold text-slate-900 flex items-center space-x-2", children: [_jsx(EyeOff, { className: "w-5 h-5 text-rose-500 shrink-0" }), _jsx("span", { children: "Narrative Blind-Spot & Under-Reported Threat Detector" })] }), _jsx("p", { className: "text-xs text-slate-500 mt-0.5", children: "Identifies severe media omissions where news outlets over-index on sensational hype while neglecting critical cyber risks." })] }), _jsx("span", { className: "text-xs font-mono font-bold text-slate-400 bg-slate-50 px-3 py-1 rounded-full border border-slate-200 self-start md:self-auto shrink-0", children: "Baseline Delta Benchmark (\u00B16% threshold)" })] }), _jsx("div", { className: "grid grid-cols-1 md:grid-cols-2 gap-4", children: blindSpots.map((item, idx) => (_jsxs("div", { className: "p-5 rounded-2xl bg-slate-50 border border-slate-100 hover:border-orange-200 hover:bg-orange-50/20 transition-all flex flex-col justify-between min-w-0", children: [_jsxs("div", { className: "min-w-0", children: [_jsxs("div", { className: "flex flex-wrap items-center justify-between gap-2 mb-3", children: [_jsx("span", { className: "font-extrabold text-base text-slate-900 font-mono min-w-0 break-all", children: item.source }), _jsxs("span", { className: `text-[10px] uppercase font-extrabold px-2.5 py-0.5 rounded-full font-mono border shrink-0 ${item.blind_spot_severity === 'High'
                                                    ? 'bg-rose-50 text-rose-700 border-rose-200'
                                                    : item.blind_spot_severity === 'Medium'
                                                        ? 'bg-amber-50 text-amber-700 border-amber-200'
                                                        : 'bg-emerald-50 text-emerald-700 border-emerald-200'}`, children: [item.blind_spot_severity, " Severity Blind Spot"] })] }), _jsxs("div", { className: "space-y-3 text-xs", children: [_jsxs("div", { children: [_jsx("span", { className: "text-[11px] font-mono text-rose-600 font-bold block mb-1", children: "Critical Blind Spots (Under-Reported):" }), item.under_reported.length > 0 ? (_jsx("div", { className: "space-y-1", children: item.under_reported.map((u, i) => (_jsxs("div", { className: "p-2.5 rounded-xl bg-white border border-rose-100 text-slate-800 flex items-center justify-between gap-2 shadow-sm", children: [_jsx("span", { className: "font-mono font-bold min-w-0 break-words", children: u.topic }), _jsxs("span", { className: "font-mono text-rose-600 font-bold shrink-0", children: [u.delta_pct, "% vs baseline"] })] }, i))) })) : (_jsx("span", { className: "text-slate-400 text-xs italic", children: "No severe under-reporting identified." }))] }), _jsxs("div", { children: [_jsx("span", { className: "text-[11px] font-mono text-orange-600 font-bold block mb-1", children: "Sensational Concentration (Over-Reported):" }), item.over_reported.length > 0 ? (_jsx("div", { className: "space-y-1", children: item.over_reported.map((o, i) => (_jsxs("div", { className: "p-2.5 rounded-xl bg-white border border-orange-100 text-slate-800 flex items-center justify-between gap-2 shadow-sm", children: [_jsx("span", { className: "font-mono font-bold min-w-0 break-words", children: o.topic }), _jsxs("span", { className: "font-mono text-orange-600 font-bold shrink-0", children: ["+", o.delta_pct, "% vs baseline"] })] }, i))) })) : (_jsx("span", { className: "text-slate-400 text-xs italic", children: "No disproportionate hype identified." }))] })] })] }), _jsxs("div", { className: "mt-4 pt-3 border-t border-slate-200/80 flex flex-wrap items-center justify-between gap-2 text-[11px] text-slate-400 font-mono", children: [_jsx("span", { className: "min-w-0 break-all", children: item.source_domain }), _jsxs("span", { className: "shrink-0", children: [item.article_count, " events analyzed"] })] })] }, idx))) })] }) }));
};
