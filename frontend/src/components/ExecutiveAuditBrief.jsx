import { jsx as _jsx, jsxs as _jsxs } from "react/jsx-runtime";
import React, { useState, useEffect } from 'react';
import { FileText, Copy, Check, Download } from 'lucide-react';
import { api } from '../services/api';
export const ExecutiveAuditBrief = () => {
    const [brief, setBrief] = useState(null);
    const [loading, setLoading] = useState(true);
    const [copied, setCopied] = useState(false);
    useEffect(() => {
        async function loadBrief() {
            try {
                const data = await api.getAuditBrief();
                setBrief(data);
            }
            catch (err) {
                console.error('Failed to load audit brief:', err);
            }
            finally {
                setLoading(false);
            }
        }
        loadBrief();
    }, []);
    const handleCopy = () => {
        if (brief) {
            navigator.clipboard.writeText(brief.markdown_content);
            setCopied(true);
            setTimeout(() => setCopied(false), 2000);
        }
    };
    if (loading || !brief) {
        return (_jsxs("div", { className: "bg-white rounded-3xl p-8 border border-slate-100 shadow-clean flex items-center justify-center space-x-3", children: [_jsx("div", { className: "w-5 h-5 border-2 border-orange-500 border-t-transparent rounded-full animate-spin" }), _jsx("span", { className: "text-sm font-medium text-slate-500", children: "Synthesizing Automated Executive Media Bias Audit..." })] }));
    }
    return (_jsxs("div", { className: "space-y-6", children: [_jsxs("div", { className: "bg-white border border-slate-100 rounded-3xl p-6 sm:p-8 shadow-clean", children: [_jsxs("div", { className: "flex flex-col md:flex-row md:items-center justify-between gap-4", children: [_jsxs("div", { children: [_jsxs("div", { className: "inline-flex items-center space-x-2 px-3 py-1 rounded-full bg-orange-50 border border-orange-200 text-orange-700 text-xs font-bold font-mono uppercase tracking-wider mb-2", children: [_jsx(FileText, { className: "w-3.5 h-3.5 text-orange-600" }), _jsx("span", { children: "Automated Intelligence Documentation" })] }), _jsx("h2", { className: "text-2xl font-extrabold text-slate-900 tracking-tight", children: "Executive Media Bias Audit Brief Generator" }), _jsx("p", { className: "text-sm text-slate-500 mt-1 max-w-2xl", children: "Generates a dynamically computed executive intelligence briefing from active corpus statistics, statistical diagnostics, and SOC triage guidance." })] }), _jsxs("div", { className: "flex flex-wrap items-center gap-2", children: [_jsxs("button", { onClick: handleCopy, className: "flex items-center space-x-1.5 px-4 py-2.5 rounded-full bg-slate-900 hover:bg-slate-800 text-white text-xs font-bold font-mono transition-all shadow-sm", children: [copied ? _jsx(Check, { className: "w-4 h-4 text-emerald-400" }) : _jsx(Copy, { className: "w-4 h-4" }), _jsx("span", { children: copied ? 'Copied to Clipboard!' : 'Copy Markdown' })] }), _jsxs("a", { href: api.getAuditBriefMarkdownUrl(), download: true, className: "flex items-center space-x-1.5 px-4 py-2.5 rounded-full bg-orange-500 hover:bg-orange-600 text-white text-xs font-bold font-mono transition-all shadow-orange-glow", children: [_jsx(Download, { className: "w-4 h-4" }), _jsx("span", { children: "Export .MD Brief" })] }), _jsxs("a", { href: api.getExportCsvUrl(), download: true, className: "flex items-center space-x-1 px-3 py-2.5 rounded-full bg-slate-100 hover:bg-slate-200 text-slate-700 text-xs font-bold font-mono transition-all", children: [_jsx(Download, { className: "w-3.5 h-3.5 text-slate-500" }), _jsx("span", { children: "CSV" })] }), _jsxs("a", { href: api.getExportJsonUrl(), download: true, className: "flex items-center space-x-1 px-3 py-2.5 rounded-full bg-slate-100 hover:bg-slate-200 text-slate-700 text-xs font-bold font-mono transition-all", children: [_jsx(Download, { className: "w-3.5 h-3.5 text-slate-500" }), _jsx("span", { children: "JSON" })] })] })] }), _jsxs("div", { className: "mt-6 pt-6 border-t border-slate-100 grid grid-cols-2 sm:grid-cols-4 gap-3 font-mono", children: [_jsxs("div", { className: "p-3 bg-slate-50 rounded-2xl border border-slate-100", children: [_jsx("span", { className: "text-[10px] text-slate-400 block uppercase", children: "Articles Evaluated" }), _jsxs("span", { className: "text-xl font-bold text-slate-900 mt-0.5 block", children: [brief.key_metrics.total_articles, " Reports"] })] }), _jsxs("div", { className: "p-3 bg-slate-50 rounded-2xl border border-slate-100", children: [_jsx("span", { className: "text-[10px] text-slate-400 block uppercase", children: "Alarmist Hype Rate" }), _jsxs("span", { className: "text-xl font-bold text-rose-600 mt-0.5 block", children: [brief.key_metrics.alarmist_pct, "%"] })] }), _jsxs("div", { className: "p-3 bg-slate-50 rounded-2xl border border-slate-100", children: [_jsx("span", { className: "text-[10px] text-slate-400 block uppercase", children: "Actionable Tech Depth" }), _jsxs("span", { className: "text-xl font-bold text-emerald-600 mt-0.5 block", children: [brief.key_metrics.technical_pct, "%"] })] }), _jsxs("div", { className: "p-3 bg-slate-50 rounded-2xl border border-slate-100", children: [_jsx("span", { className: "text-[10px] text-slate-400 block uppercase", children: "Top Entropy Source" }), _jsx("span", { className: "text-base font-bold text-orange-600 mt-0.5 block truncate", children: brief.key_metrics.highest_entropy_source })] })] })] }), _jsxs("div", { className: "bg-white border border-slate-100 rounded-3xl p-6 sm:p-8 shadow-clean", children: [_jsxs("div", { className: "flex flex-wrap items-center justify-between gap-2 mb-4 pb-3 border-b border-slate-100", children: [_jsxs("span", { className: "font-mono text-xs font-bold text-slate-400 uppercase tracking-wider break-all", children: ["Document Preview: ", brief.brief_id, ".md"] }), _jsx("span", { className: "text-xs font-mono text-slate-400", children: brief.generated_at })] }), _jsx("div", { className: "bg-slate-50 border border-slate-200 rounded-2xl p-4 sm:p-6 overflow-x-auto text-xs font-mono text-slate-800 leading-relaxed whitespace-pre-wrap break-words selection:bg-orange-500 selection:text-white", children: brief.markdown_content })] })] }));
};
