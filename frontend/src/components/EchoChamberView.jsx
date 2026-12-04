import { jsx as _jsx, jsxs as _jsxs } from "react/jsx-runtime";
import React, { useState, useEffect } from 'react';
import { Radio } from 'lucide-react';
import { api } from '../services/api';
export const EchoChamberView = () => {
    const [data, setData] = useState([]);
    const [loading, setLoading] = useState(true);
    useEffect(() => {
        async function load() {
            try {
                const res = await api.getEchoChamber();
                setData(res);
            }
            catch (e) {
                console.error(e);
            }
            finally {
                setLoading(false);
            }
        }
        load();
    }, []);
    return (_jsxs("div", { className: "bg-white border border-slate-200/90 rounded-2xl p-6 sm:p-8 shadow-sm space-y-6", children: [_jsxs("div", { className: "flex flex-col md:flex-row md:items-center justify-between gap-3 pb-4 border-b border-slate-100", children: [_jsxs("div", { className: "min-w-0", children: [_jsxs("div", { className: "inline-flex items-center space-x-1.5 px-3 py-1 rounded-md bg-orange-50 border border-orange-200 text-orange-700 font-mono text-xs font-bold mb-2", children: [_jsx(Radio, { className: "w-3.5 h-3.5 text-orange-600 animate-pulse" }), _jsx("span", { children: "CROSS-SOURCE NARRATIVE SYNTHESIS" })] }), _jsx("h2", { className: "text-xl sm:text-2xl font-extrabold text-slate-900 tracking-tight", children: "Echo-Chamber & Cross-Source Consensus Index (ECCI)" }), _jsx("p", { className: "text-xs text-slate-500 mt-1 max-w-2xl", children: "Quantifies whether cybersecurity media outlets covering breaking incidents are amplifying a narrow, sensationalist echo chamber or maintaining balanced, multifaceted technical consensus." })] }), _jsxs("div", { className: "flex flex-wrap items-center gap-2 text-xs font-mono shrink-0", children: [_jsx("span", { className: "px-2.5 py-1 rounded-md bg-emerald-50 text-emerald-700 border border-emerald-200 font-bold", children: "Consensus: High Agreement" }), _jsx("span", { className: "px-2.5 py-1 rounded-md bg-rose-50 text-rose-700 border border-rose-200 font-bold", children: "Echo Risk: Groupthink" })] })] }), loading ? (_jsx("div", { className: "text-center py-12 text-xs text-slate-400 font-mono", children: "Calculating Echo-Chamber Index across reporting clusters..." })) : (_jsx("div", { className: "grid grid-cols-1 md:grid-cols-2 gap-5", children: data.map((item) => {
                    const isHighRisk = item.echo_chamber_risk >= 65;
                    return (_jsxs("div", { className: `p-5 rounded-xl border transition-all min-w-0 ${isHighRisk
                            ? 'bg-rose-50/40 border-rose-200 hover:border-rose-300'
                            : 'bg-slate-50/60 border-slate-200/80 hover:border-slate-300'}`, children: [_jsxs("div", { className: "flex flex-wrap items-center justify-between gap-2 mb-2", children: [_jsx("span", { className: `px-2.5 py-0.5 rounded-full text-[10px] font-mono font-extrabold tracking-wide uppercase ${isHighRisk
                                            ? 'bg-rose-100 text-rose-800 border border-rose-200'
                                            : 'bg-emerald-100 text-emerald-800 border border-emerald-200'}`, children: item.status }), _jsxs("span", { className: "text-[11px] font-mono text-slate-400", children: [item.reporting_outlets_count, " Reporting Outlets"] })] }), _jsx("h3", { className: "text-sm font-extrabold text-slate-900 mb-2 leading-snug break-words", children: item.incident_title }), _jsxs("div", { className: "space-y-2 my-3", children: [_jsxs("div", { children: [_jsxs("div", { className: "flex justify-between text-[11px] font-mono font-bold mb-1", children: [_jsx("span", { className: "text-rose-700", children: "Echo-Chamber Risk Score:" }), _jsxs("span", { className: "text-rose-700", children: [item.echo_chamber_risk, " / 100"] })] }), _jsx("div", { className: "w-full bg-slate-200 rounded-full h-1.5 overflow-hidden", children: _jsx("div", { className: "bg-rose-500 h-1.5 rounded-full transition-all", style: { width: `${item.echo_chamber_risk}%` } }) })] }), _jsxs("div", { children: [_jsxs("div", { className: "flex justify-between text-[11px] font-mono font-bold mb-1", children: [_jsx("span", { className: "text-emerald-700", children: "Cross-Source Factual Consensus:" }), _jsxs("span", { className: "text-emerald-700", children: [item.consensus_score, " / 100"] })] }), _jsx("div", { className: "w-full bg-slate-200 rounded-full h-1.5 overflow-hidden", children: _jsx("div", { className: "bg-emerald-500 h-1.5 rounded-full transition-all", style: { width: `${item.consensus_score}%` } }) })] })] }), _jsxs("div", { className: "bg-white p-3 rounded-lg border border-slate-200 text-xs text-slate-600 space-y-1.5 font-sans mt-3", children: [_jsxs("p", { className: "text-[11px] font-mono text-slate-500 break-words", children: [_jsx("strong", { className: "text-slate-800", children: "Dominant Narrative:" }), " ", item.dominant_narrative] }), _jsxs("p", { className: "text-[11px] font-mono text-slate-500 break-words", children: [_jsx("strong", { className: "text-slate-800", children: "Remediation:" }), " ", item.recommendation] })] })] }, item.incident_id));
                }) }))] }));
};
