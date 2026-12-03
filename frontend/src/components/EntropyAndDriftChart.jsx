import { jsx as _jsx, jsxs as _jsxs } from "react/jsx-runtime";
import React, { useState, useEffect } from 'react';
import { Award, TrendingUp, Calendar } from 'lucide-react';
import { api } from '../services/api';
export const EntropyAndDriftChart = () => {
    const [entropies, setEntropies] = useState([]);
    const [drift, setDrift] = useState(null);
    const [selectedSource, setSelectedSource] = useState('BleepingComputer');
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
            }
            catch (err) {
                console.error('Error loading entropy & drift data:', err);
            }
            finally {
                setLoading(false);
            }
        }
        loadData();
    }, []);
    if (loading || !drift) {
        return (_jsxs("div", { className: "bg-white rounded-3xl p-8 border border-slate-100 shadow-clean flex items-center justify-center space-x-3", children: [_jsx("div", { className: "w-5 h-5 border-2 border-orange-500 border-t-transparent rounded-full animate-spin" }), _jsx("span", { className: "text-sm font-medium text-slate-500", children: "Loading Entropy Rankings & Longitudinal Drift..." })] }));
    }
    const selectedDriftData = drift.source_drift[selectedSource] || [];
    const quarterSpan = drift.quarters.length > 0
        ? `${drift.quarters[0]}–${drift.quarters[drift.quarters.length - 1]}`
        : 'Active Corpus';
    const displayedEntropies = entropies.slice(0, 12);
    return (_jsxs("div", { className: "space-y-6", children: [_jsxs("div", { className: "bg-white border border-slate-100 rounded-3xl p-6 sm:p-8 shadow-clean", children: [_jsxs("div", { className: "flex flex-col md:flex-row md:items-center justify-between gap-2 mb-6 border-b border-slate-100 pb-4", children: [_jsxs("div", { children: [_jsxs("h3", { className: "text-lg font-extrabold text-slate-900 flex items-center space-x-2", children: [_jsx(Award, { className: "w-5 h-5 text-orange-500" }), _jsx("span", { children: "Shannon Entropy (H) & Media Diversity Rankings" })] }), _jsx("p", { className: "text-xs text-slate-500 mt-0.5", children: "Quantifies reporting scope breadth: high entropy denotes generalist outlets (BBC, Reuters); low entropy denotes niche/specialized outlets." })] }), _jsx("div", { className: "text-xs font-mono text-orange-600 font-bold px-3 py-1.5 rounded-full bg-orange-50 border border-orange-200", children: "H(X) = - \u03A3 P(x) log\u2082(P(x))" })] }), _jsx("div", { className: "grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4", children: displayedEntropies.map((s, idx) => (_jsxs("div", { onClick: () => setSelectedSource(s.source), className: `p-4 rounded-2xl border transition-all cursor-pointer ${selectedSource === s.source
                                ? 'bg-orange-50/40 border-orange-400 shadow-md shadow-orange-500/10'
                                : 'bg-white border-slate-200/80 hover:border-orange-200 hover:bg-slate-50'}`, children: [_jsxs("div", { className: "flex items-center justify-between mb-2", children: [_jsxs("span", { className: "font-extrabold text-sm text-slate-900 font-mono flex items-center space-x-2", children: [_jsxs("span", { className: "text-xs text-slate-400 font-mono", children: ["#", idx + 1] }), _jsx("span", { children: s.source })] }), _jsxs("span", { className: `text-xs font-mono font-bold px-2.5 py-0.5 rounded-full ${s.composite_normalized_entropy >= 0.70
                                                ? 'bg-emerald-50 text-emerald-700 border border-emerald-200'
                                                : s.composite_normalized_entropy >= 0.50
                                                    ? 'bg-orange-50 text-orange-700 border border-orange-200'
                                                    : 'bg-purple-50 text-purple-700 border border-purple-200'}`, children: ["H_norm: ", (s.composite_normalized_entropy * 100).toFixed(0), "%"] })] }), _jsx("p", { className: "text-[11px] text-slate-500 mb-1 truncate font-medium", children: s.category }), s.confidence_interval && (_jsxs("div", { className: "flex justify-between text-[10px] font-mono text-slate-400 mb-1.5", children: [_jsx("span", { children: "95% Bootstrap CI:" }), _jsxs("span", { className: "font-bold text-slate-600", children: ["[", s.confidence_interval[0], ", ", s.confidence_interval[1], "]"] })] })), _jsx("div", { className: "w-full bg-slate-100 rounded-full h-2 mb-2 overflow-hidden flex", children: _jsx("div", { className: "bg-gradient-to-r from-orange-500 to-amber-400 h-full rounded-full", style: { width: `${s.composite_normalized_entropy * 100}%` } }) }), _jsxs("div", { className: "grid grid-cols-3 gap-1 text-[10px] font-mono text-slate-500 border-t border-slate-100 pt-2 text-center", children: [_jsxs("div", { children: [_jsx("span", { className: "text-slate-400 block", children: "Att H" }), _jsx("span", { className: "text-slate-800 font-bold", children: s.entropy_attack.toFixed(2) })] }), _jsxs("div", { children: [_jsx("span", { className: "text-slate-400 block", children: "Ind H" }), _jsx("span", { className: "text-slate-800 font-bold", children: s.entropy_industry.toFixed(2) })] }), _jsxs("div", { children: [_jsx("span", { className: "text-slate-400 block", children: "Loc H" }), _jsx("span", { className: "text-slate-800 font-bold", children: s.entropy_location.toFixed(2) })] })] })] }, idx))) })] }), _jsxs("div", { className: "bg-white border border-slate-100 rounded-3xl p-6 sm:p-8 shadow-clean", children: [_jsxs("div", { className: "flex flex-col sm:flex-row sm:items-center justify-between gap-3 mb-6 border-b border-slate-100 pb-4", children: [_jsxs("div", { children: [_jsxs("h3", { className: "text-lg font-extrabold text-slate-900 flex items-center space-x-2", children: [_jsx(TrendingUp, { className: "w-5 h-5 text-orange-500" }), _jsxs("span", { children: ["Longitudinal Bias & Coverage Drift (", quarterSpan, ")"] })] }), _jsxs("p", { className: "text-xs text-slate-500 mt-0.5", children: ["Tracks quarter-by-quarter coverage evolution and framing shifts for ", selectedSource] })] }), _jsxs("div", { className: "flex items-center space-x-2 font-mono", children: [_jsx("span", { className: "text-xs font-bold text-slate-500", children: "Source:" }), _jsx("select", { value: selectedSource, onChange: (e) => setSelectedSource(e.target.value), className: "bg-slate-50 border border-slate-200 rounded-xl px-3 py-1.5 text-xs text-slate-900 font-bold focus:outline-none focus:border-orange-500", children: entropies.map((s) => (_jsx("option", { value: s.source, children: s.source }, s.source))) })] })] }), _jsx("div", { className: "grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-5 gap-2.5 mb-6", style: drift.quarters.length > 5
                            ? { gridTemplateColumns: `repeat(${Math.min(8, drift.quarters.length)}, minmax(0, 1fr))` }
                            : undefined, children: selectedDriftData.map((d, i) => (_jsxs("div", { className: "p-3 rounded-2xl bg-slate-50 border border-slate-100 flex flex-col justify-between", children: [_jsxs("div", { children: [_jsx("span", { className: "text-xs font-mono font-bold text-orange-600 block", children: d.quarter }), _jsxs("span", { className: "text-[10px] text-slate-400", children: [d.articles_count, " reports"] })] }), _jsxs("div", { className: "mt-3 space-y-1 text-[10px] font-mono", children: [_jsxs("div", { children: [_jsx("span", { className: "text-slate-400 block", children: "Alarm Hype" }), _jsx("span", { className: `font-bold ${d.avg_alarmist_score > 60 ? 'text-rose-600' : 'text-slate-800'}`, children: d.avg_alarmist_score })] }), _jsxs("div", { children: [_jsx("span", { className: "text-slate-400 block", children: "Tech Score" }), _jsx("span", { className: "text-emerald-700 font-bold", children: d.avg_technical_score })] }), _jsxs("div", { children: [_jsx("span", { className: "text-slate-400 block", children: "Significance" }), _jsxs("span", { className: "text-orange-600 font-bold", children: [d.avg_significance, " / 5"] })] })] })] }, i))) }), _jsxs("div", { className: "bg-slate-50 p-6 rounded-2xl border border-slate-100", children: [_jsxs("h4", { className: "text-xs font-mono uppercase tracking-wider font-bold text-slate-500 mb-3 flex items-center space-x-1.5", children: [_jsx(Calendar, { className: "w-4 h-4 text-orange-500" }), _jsx("span", { children: "Quarterly Threat Prevalence Trends (Full Corpus)" })] }), _jsx("div", { className: "space-y-2.5", children: ['Ransomware', 'Supply Chain', 'Zero-Day', 'APT', 'Vulnerability'].map((att) => {
                                    const counts = drift.attack_trends[att] || [];
                                    const maxVal = Math.max(...counts, 1);
                                    return (_jsxs("div", { className: "flex items-center text-xs", children: [_jsx("span", { className: "w-24 font-mono text-slate-800 font-bold truncate", children: att }), _jsx("div", { className: "flex-1 grid gap-1.5 mx-3", style: { gridTemplateColumns: `repeat(${Math.max(1, drift.quarters.length)}, minmax(0, 1fr))` }, children: counts.map((val, idx) => (_jsxs("div", { className: "flex flex-col items-center", children: [_jsx("div", { className: "w-full bg-slate-200/80 h-7 rounded-lg flex items-end overflow-hidden p-0.5", children: _jsx("div", { className: `w-full rounded-md transition-all ${att === 'Ransomware'
                                                                    ? 'bg-rose-500'
                                                                    : att === 'Supply Chain'
                                                                        ? 'bg-orange-500'
                                                                        : att === 'Zero-Day'
                                                                            ? 'bg-amber-500'
                                                                            : 'bg-emerald-500'}`, style: { height: `${Math.max(20, (val / maxVal) * 100)}%` } }) }), _jsx("span", { className: "text-[9px] font-mono text-slate-500 font-bold mt-0.5", children: val })] }, idx))) })] }, att));
                                }) }), _jsxs("div", { className: "flex items-center justify-between text-[10px] font-mono text-slate-400 pt-2 border-t border-slate-200 mt-3 font-bold", children: [_jsx("span", { className: "w-24", children: "Threat / Quarter" }), _jsx("div", { className: "flex-1 grid gap-1.5 mx-3 text-center", style: { gridTemplateColumns: `repeat(${Math.max(1, drift.quarters.length)}, minmax(0, 1fr))` }, children: drift.quarters.map((q) => (_jsx("span", { children: q }, q))) })] })] })] })] }));
};
