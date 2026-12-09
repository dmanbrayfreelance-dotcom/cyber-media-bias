import { jsx as _jsx, jsxs as _jsxs } from "react/jsx-runtime";
import React, { useState, useEffect } from 'react';
import { ArrowRight, Activity } from 'lucide-react';
import { BiasHeatmaps } from '../components/BiasHeatmaps';
import { EntropyAndDriftChart } from '../components/EntropyAndDriftChart';
import { BlindSpotDetector } from '../components/BlindSpotDetector';
import { ShapExplainability } from '../components/ShapExplainability';
import { ReportingTendencyPanel } from '../components/ReportingTendencyPanel';
import { api } from '../services/api';
export const DashboardPage = ({ onNavigate }) => {
    const [stats, setStats] = useState({
        totalArticles: '...',
        quartersLabel: 'Loading corpus span...',
        chiRejection: '...',
        chiSubtitle: 'Checking expected-cell diagnostics...',
        topEntropyScore: '...',
        topEntropySource: 'Loading Shannon H...',
        mlMacroF1: '...',
        mlSubtitle: 'Loading held-out evaluation...',
    });
    useEffect(() => {
        async function loadSummary() {
            try {
                const [health, chi, ent, bench] = await Promise.all([
                    api.getHealth(),
                    api.getChiSquare(),
                    api.getEntropy(),
                    api.getMLBenchmark(),
                ]);
                const totalArticles = typeof health?.total_articles === 'number' ? health.total_articles.toLocaleString() : 'N/A';
                const quarters = Array.isArray(health?.quarters) ? health.quarters : [];
                const totalSources = typeof health?.total_sources === 'number' ? health.total_sources : ent.length;
                const quartersLabel = quarters.length > 0
                    ? `${quarters.length} Quarters (${quarters[0]}–${quarters[quarters.length - 1]}) • ${totalSources} Sources`
                    : `${totalSources} Sources Loaded`;
                const rejectedCount = chi.filter((c) => c.reject_null).length;
                const assumptionsMetCount = chi.filter((c) => c.assumptions_met).length;
                const chiPct = chi.length > 0 ? Math.round((rejectedCount / chi.length) * 100) : 0;
                const topEntropyScore = ent.length > 0 ? `${(ent[0].composite_normalized_entropy * 100).toFixed(1)}%` : 'N/A';
                const topEntropySource = ent.length > 0 ? `${ent[0].source} (Shannon H)` : 'No sources loaded';
                const proposed = bench?.models?.['Multinomial Logistic Regression (Proposed)'];
                const mlMacroF1 = proposed ? `${(proposed.f1_macro * 100).toFixed(1)}%` : 'N/A';
                const mlWeighted = proposed?.f1_weighted != null ? ` • W-F1 ${(proposed.f1_weighted * 100).toFixed(1)}%` : '';
                const mlScope = bench?.feature_scope ? ` (${bench.feature_scope})` : '';
                setStats({
                    totalArticles,
                    quartersLabel,
                    chiRejection: `${chiPct}%`,
                    chiSubtitle: `${rejectedCount}/${chi.length} rejected (${assumptionsMetCount}/${chi.length} assumptions met)`,
                    topEntropyScore,
                    topEntropySource,
                    mlMacroF1,
                    mlSubtitle: proposed ? `Multinomial LogReg${mlWeighted}${mlScope}` : 'Requires evaluation',
                });
            }
            catch (e) {
                setStats((prev) => ({
                    ...prev,
                    totalArticles: 'N/A',
                    quartersLabel: 'Backend unavailable',
                    chiRejection: 'N/A',
                    chiSubtitle: 'Could not compute chi-square',
                    topEntropyScore: 'N/A',
                    topEntropySource: 'Could not load entropy',
                    mlMacroF1: 'N/A',
                    mlSubtitle: 'Evaluation unavailable',
                }));
            }
        }
        loadSummary();
    }, []);
    return (_jsxs("div", { className: "space-y-6 animate-fadeIn", children: [_jsxs("div", { className: "bg-white border border-slate-200/90 rounded-2xl p-6 sm:p-8 shadow-sm", children: [_jsxs("div", { className: "flex flex-col lg:flex-row lg:items-center justify-between gap-6 pb-6 border-b border-slate-100", children: [_jsxs("div", { children: [_jsxs("div", { className: "inline-flex items-center space-x-2 px-3 py-1 rounded-md bg-orange-50 border border-orange-200 text-orange-700 text-xs font-bold font-mono tracking-wide mb-2.5", children: [_jsx(Activity, { className: "w-3.5 h-3.5 text-orange-600 animate-pulse" }), _jsx("span", { children: "LIVE MEDIA INTELLIGENCE & DE-BIASING CONSOLE" })] }), _jsx("h1", { className: "text-2xl sm:text-3xl font-extrabold text-slate-900 tracking-tight", children: "Cybersecurity Media Bias & Distortion Analytics" }), _jsx("p", { className: "text-sm text-slate-500 mt-1 max-w-3xl", children: "Real-time statistical quantification of reporting bias across cybersecurity journalism. Measures source dependency, information diversity entropy, narrative blind spots, and sensationalism framing." })] }), _jsxs("div", { className: "flex flex-wrap items-center gap-2.5 shrink-0", children: [_jsxs("button", { onClick: () => onNavigate && onNavigate('analyzer'), className: "inline-flex items-center space-x-2 px-4 py-2.5 rounded-xl bg-orange-500 hover:bg-orange-600 text-white font-bold text-xs shadow-sm transition-all cursor-pointer", children: [_jsx("span", { children: "Launch Live Analyzer" }), _jsx(ArrowRight, { className: "w-3.5 h-3.5" })] }), _jsx("button", { onClick: () => onNavigate && onNavigate('credibility'), className: "inline-flex items-center space-x-2 px-4 py-2.5 rounded-xl bg-slate-100 hover:bg-slate-200 text-slate-700 font-bold text-xs transition-all cursor-pointer", children: _jsx("span", { children: "Credibility Quadrants" }) }), _jsx("button", { onClick: () => onNavigate && onNavigate('audit'), className: "inline-flex items-center space-x-2 px-4 py-2.5 rounded-xl bg-slate-100 hover:bg-slate-200 text-slate-700 font-bold text-xs transition-all cursor-pointer", children: _jsx("span", { children: "Audit Brief" }) })] })] }), _jsxs("div", { className: "grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4 mt-6", children: [_jsxs("div", { className: "p-4 rounded-xl bg-slate-50/80 border border-slate-100 min-w-0", children: [_jsx("span", { className: "text-2xl sm:text-3xl font-black text-slate-900 font-mono block", children: stats.totalArticles }), _jsx("span", { className: "text-xs font-bold text-slate-600 mt-1 block", children: "Threat Events Ingested" }), _jsx("span", { className: "text-[11px] text-slate-400 font-mono block mt-0.5 break-words", children: stats.quartersLabel })] }), _jsxs("div", { className: "p-4 rounded-xl bg-orange-50/60 border border-orange-200 min-w-0", children: [_jsx("span", { className: "text-2xl sm:text-3xl font-black text-orange-600 font-mono block", children: stats.chiRejection }), _jsx("span", { className: "text-xs font-bold text-slate-700 mt-1 block", children: "Chi-Square H\u2080 Rejected" }), _jsx("span", { className: "text-[11px] text-slate-600 font-mono font-medium block mt-0.5 break-words", children: stats.chiSubtitle })] }), _jsxs("div", { className: "p-4 rounded-xl bg-slate-50/80 border border-slate-100 min-w-0", children: [_jsx("span", { className: "text-2xl sm:text-3xl font-black text-slate-900 font-mono block", children: stats.topEntropyScore }), _jsx("span", { className: "text-xs font-bold text-slate-600 mt-1 block", children: "Peak Reporting Diversity" }), _jsx("span", { className: "text-[11px] text-emerald-600 font-mono font-medium block mt-0.5 break-words", children: stats.topEntropySource })] }), _jsxs("div", { className: "p-4 rounded-xl bg-slate-50/80 border border-slate-100 min-w-0", children: [_jsx("span", { className: "text-2xl sm:text-3xl font-black text-slate-900 font-mono block", children: stats.mlMacroF1 }), _jsx("span", { className: "text-xs font-bold text-slate-600 mt-1 block", children: "Held-Out Macro F1" }), _jsx("span", { className: "text-[11px] text-slate-500 font-mono block mt-0.5 break-words", children: stats.mlSubtitle })] })] })] }), _jsx(BiasHeatmaps, {}), _jsx(EntropyAndDriftChart, {}), _jsx(BlindSpotDetector, {}), _jsx(ShapExplainability, {}), _jsx(ReportingTendencyPanel, {})] }));
};

//.......
