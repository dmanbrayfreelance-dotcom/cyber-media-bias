import { jsx as _jsx, jsxs as _jsxs } from "react/jsx-runtime";
import React, { useState, useEffect } from 'react';
import { Target } from 'lucide-react';
import { api } from '../services/api';
export const CredibilityMatrix = () => {
    const [sources, setSources] = useState([]);
    const [loading, setLoading] = useState(true);
    const [selectedQuadrant, setSelectedQuadrant] = useState('all');
    useEffect(() => {
        async function loadData() {
            try {
                const data = await api.getCredibilityMatrix();
                setSources(data);
            }
            catch (err) {
                console.error('Error loading credibility matrix:', err);
            }
            finally {
                setLoading(false);
            }
        }
        loadData();
    }, []);
    if (loading) {
        return (_jsxs("div", { className: "bg-white rounded-3xl p-8 border border-slate-100 shadow-clean flex items-center justify-center space-x-3", children: [_jsx("div", { className: "w-5 h-5 border-2 border-orange-500 border-t-transparent rounded-full animate-spin" }), _jsx("span", { className: "text-sm font-medium text-slate-500", children: "Mapping Source Credibility & Bias Quadrant Matrix..." })] }));
    }
    const filteredSources = selectedQuadrant === 'all'
        ? sources
        : sources.filter(s => s.quadrant.toLowerCase().includes(selectedQuadrant.toLowerCase()));
    const getTierBadge = (tier) => {
        if (tier.includes('Tier 1'))
            return 'bg-emerald-50 text-emerald-700 border-emerald-200';
        if (tier.includes('Tier 2'))
            return 'bg-orange-50 text-orange-700 border-orange-200';
        if (tier.includes('Tier 3'))
            return 'bg-blue-50 text-blue-700 border-blue-200';
        return 'bg-rose-50 text-rose-700 border-rose-200';
    };
    return (_jsxs("div", { className: "space-y-6", children: [_jsxs("div", { className: "bg-white border border-slate-100 rounded-3xl p-6 sm:p-8 shadow-clean", children: [_jsxs("div", { className: "flex flex-col md:flex-row md:items-center justify-between gap-4", children: [_jsxs("div", { children: [_jsxs("div", { className: "inline-flex items-center space-x-2 px-3 py-1 rounded-full bg-orange-50 border border-orange-200 text-orange-700 text-xs font-bold font-mono uppercase tracking-wider mb-2", children: [_jsx(Target, { className: "w-3.5 h-3.5 text-orange-600" }), _jsx("span", { children: "Multi-Dimensional Credibility Scoring" })] }), _jsx("h2", { className: "text-2xl font-extrabold text-slate-900 tracking-tight", children: "Source Credibility vs. Bias Quadrant Matrix" }), _jsxs("p", { className: "text-sm text-slate-500 mt-1 max-w-2xl", children: ["Distinguish specialized technical authorities from sensationalist clickbait outlets by cross-referencing ", _jsx("strong", { children: "Reporting Diversity (Shannon Entropy)" }), ", ", _jsx("strong", { children: "Technical Depth" }), ", and ", _jsx("strong", { children: "Statistical Skew" }), "."] })] }), _jsx("div", { className: "flex flex-wrap items-center gap-1.5 bg-slate-50 p-1.5 rounded-2xl border border-slate-200", children: ['all', 'Authoritative', 'Specialized', 'Generalist', 'Clickbait'].map((q) => (_jsx("button", { onClick: () => setSelectedQuadrant(q), className: `px-3 py-1.5 rounded-xl text-xs font-bold transition-all ${selectedQuadrant === q
                                        ? 'bg-orange-500 text-white shadow-sm'
                                        : 'text-slate-600 hover:text-slate-900 hover:bg-slate-200/50'}`, children: q === 'all' ? 'All Outlets' : q }, q))) })] }), _jsxs("div", { className: "mt-8 bg-slate-50 border border-slate-200/80 rounded-3xl p-4 sm:p-6 relative", children: [_jsxs("div", { className: "flex flex-wrap items-center justify-between gap-2 mb-4", children: [_jsx("span", { className: "text-xs font-mono font-bold text-slate-500 uppercase tracking-wider", children: "Quadrant Plane (X: Reporting Diversity | Y: Technical Substance)" }), _jsx("span", { className: "text-xs text-orange-600 font-mono font-bold", children: "Size = Statistical Concentration Skew" })] }), _jsxs("div", { className: "relative w-full h-80 bg-white border border-slate-200 rounded-2xl p-4 shadow-inner", children: [_jsx("div", { className: "absolute top-2.5 left-3 max-w-[44%] text-[10px] sm:text-xs leading-tight font-mono font-extrabold text-orange-600/60 uppercase pointer-events-none", children: "Specialized Technical Authority (Deep CVEs, Focused Scope)" }), _jsx("div", { className: "absolute top-2.5 right-3 max-w-[44%] text-[10px] sm:text-xs leading-tight font-mono font-extrabold text-emerald-600/70 uppercase text-right pointer-events-none", children: "Authoritative Technical Intel (High Tech & Broad Scope)" }), _jsx("div", { className: "absolute bottom-2.5 left-3 max-w-[44%] text-[10px] sm:text-xs leading-tight font-mono font-extrabold text-rose-500/70 uppercase pointer-events-none", children: "Sensational Clickbait Skew (Low Tech, High Hype)" }), _jsx("div", { className: "absolute bottom-2.5 right-3 max-w-[44%] text-[10px] sm:text-xs leading-tight font-mono font-extrabold text-blue-600/60 uppercase text-right pointer-events-none", children: "Generalist Mainstream (Broad Scope, Wire Level)" }), _jsx("div", { className: "absolute left-1/2 top-0 bottom-0 w-px bg-slate-200 border-r border-dashed border-slate-300 pointer-events-none" }), _jsx("div", { className: "absolute top-1/2 left-0 right-0 h-px bg-slate-200 border-b border-dashed border-slate-300 pointer-events-none" }), sources.map((s, idx) => {
                                    const xPct = Math.min(92, Math.max(8, s.diversity_score));
                                    const yPct = Math.min(92, Math.max(8, 100 - s.technical_depth));
                                    const tooltipPos = `${yPct < 35 ? 'top-full mt-2' : 'bottom-full mb-2'} ${xPct > 70 ? 'right-0' : xPct < 30 ? 'left-0' : 'left-1/2 -translate-x-1/2'}`;
                                    return (_jsxs("div", { className: "absolute transform -translate-x-1/2 -translate-y-1/2 group transition-all duration-300 cursor-pointer hover:z-30", style: {
                                            left: `${xPct}%`,
                                            top: `${yPct}%`
                                        }, children: [_jsx("div", { className: `rounded-full border-2 border-white shadow-md flex items-center justify-center transition-transform group-hover:scale-125 ${s.quadrant.includes('Authoritative')
                                                    ? 'bg-emerald-500 text-white'
                                                    : s.quadrant.includes('Specialized')
                                                        ? 'bg-orange-500 text-white'
                                                        : s.quadrant.includes('Generalist')
                                                            ? 'bg-blue-500 text-white'
                                                            : 'bg-rose-500 text-white'}`, style: {
                                                    width: `${Math.min(28, Math.max(16, s.statistical_skew / 3)) * 1.2}px`,
                                                    height: `${Math.min(28, Math.max(16, s.statistical_skew / 3)) * 1.2}px`
                                                }, children: _jsx("span", { className: "text-[9px] font-bold font-mono", children: idx + 1 }) }), _jsxs("div", { className: `hidden group-hover:block absolute ${tooltipPos} w-44 p-2.5 bg-slate-900 text-white text-xs rounded-xl shadow-xl z-30 pointer-events-none`, children: [_jsx("p", { className: "font-bold font-mono text-orange-400 break-words", children: s.source }), _jsxs("p", { className: "text-[11px] text-slate-300", children: ["Tech Depth: ", s.technical_depth, "%"] }), _jsxs("p", { className: "text-[11px] text-slate-300", children: ["Diversity: ", s.diversity_score, "%"] }), _jsx("p", { className: "text-[10px] text-slate-400 mt-1 font-mono", children: s.quadrant })] })] }, idx));
                                })] })] })] }), _jsx("div", { className: "grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4", children: filteredSources.map((item, idx) => (_jsxs("div", { className: "bg-white border border-slate-100 rounded-3xl p-6 shadow-clean hover:shadow-orange-glow transition-all flex flex-col justify-between min-w-0", children: [_jsxs("div", { className: "min-w-0", children: [_jsxs("div", { className: "flex flex-wrap items-center justify-between gap-2 mb-2", children: [_jsx("span", { className: "font-extrabold text-base text-slate-900 font-mono min-w-0 truncate", children: item.source }), _jsx("span", { className: `text-[11px] font-bold px-2.5 py-0.5 rounded-full border font-mono shrink-0 ${getTierBadge(item.credibility_tier)}`, children: item.credibility_tier.split(':')[0] })] }), _jsx("span", { className: "text-xs font-mono text-orange-600 block mb-2 font-bold", children: item.quadrant }), _jsx("p", { className: "text-xs text-slate-500 leading-relaxed mb-4", children: item.summary }), _jsxs("div", { className: "grid grid-cols-3 gap-2 p-3 bg-slate-50 rounded-2xl border border-slate-100 text-center font-mono", children: [_jsxs("div", { children: [_jsx("span", { className: "text-[10px] text-slate-400 block uppercase", children: "Diversity" }), _jsxs("span", { className: "text-sm font-bold text-slate-800", children: [item.diversity_score, "%"] })] }), _jsxs("div", { children: [_jsx("span", { className: "text-[10px] text-slate-400 block uppercase", children: "Tech Depth" }), _jsxs("span", { className: "text-sm font-bold text-orange-600", children: [item.technical_depth, "%"] })] }), _jsxs("div", { children: [_jsx("span", { className: "text-[10px] text-slate-400 block uppercase", children: "Alarm Hype" }), _jsxs("span", { className: `text-sm font-bold ${item.alarmist_score > 60 ? 'text-rose-600' : 'text-slate-700'}`, children: [item.alarmist_score, "%"] })] })] })] }), _jsxs("div", { className: "mt-4 pt-3 border-t border-slate-100 flex flex-wrap items-center justify-between gap-2 text-xs text-slate-400 font-mono", children: [_jsx("span", { className: "min-w-0 truncate", children: item.source_domain }), _jsxs("span", { className: "shrink-0", children: [item.article_count, " events indexed"] })] })] }, idx))) })] }));
};
