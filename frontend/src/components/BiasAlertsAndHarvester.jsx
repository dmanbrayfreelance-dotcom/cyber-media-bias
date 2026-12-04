import { jsx as _jsx, jsxs as _jsxs, Fragment as _Fragment } from "react/jsx-runtime";
import React, { useState, useEffect } from 'react';
import { Bell, CheckCircle, RefreshCw, Rss, Zap } from 'lucide-react';
import { api } from '../services/api';
export const BiasAlertsAndHarvester = () => {
    const [alerts, setAlerts] = useState([]);
    const [alarmistThreshold, setAlarmistThreshold] = useState(65);
    const [minEntropy, setMinEntropy] = useState(0.65);
    const [loadingAlerts, setLoadingAlerts] = useState(false);
    // RSS Harvester state
    const [rssUrl, setRssUrl] = useState('https://www.bleepingcomputer.com/feed/');
    const [harvesting, setHarvesting] = useState(false);
    const [harvestResult, setHarvestResult] = useState(null);
    const [harvestError, setHarvestError] = useState(null);
    const fetchAlerts = async () => {
        setLoadingAlerts(true);
        try {
            const res = await api.getBiasAlerts(alarmistThreshold, minEntropy);
            setAlerts(res);
        }
        catch (e) {
            console.error(e);
        }
        finally {
            setLoadingAlerts(false);
        }
    };
    useEffect(() => {
        fetchAlerts();
    }, [alarmistThreshold, minEntropy]);
    const handleHarvestRSS = async () => {
        setHarvesting(true);
        setHarvestError(null);
        setHarvestResult(null);
        try {
            const res = await api.harvestRSS(rssUrl, 8);
            setHarvestResult(res);
            fetchAlerts();
        }
        catch (e) {
            setHarvestError(e.message || 'RSS ingestion request failed.');
        }
        finally {
            setHarvesting(false);
        }
    };
    return (_jsxs("div", { className: "space-y-6", children: [_jsxs("div", { className: "bg-white border border-slate-200/90 rounded-2xl p-6 shadow-sm", children: [_jsxs("div", { className: "flex flex-col xl:flex-row xl:items-center justify-between gap-4", children: [_jsxs("div", { className: "flex items-start space-x-3 min-w-0", children: [_jsx("div", { className: "w-10 h-10 shrink-0 rounded-xl bg-orange-100 flex items-center justify-center text-orange-600", children: _jsx(Rss, { className: "w-5 h-5" }) }), _jsxs("div", { className: "min-w-0", children: [_jsx("h3", { className: "text-base font-extrabold text-slate-900", children: "Live RSS Cybersecurity Feed Harvester" }), _jsx("p", { className: "text-xs text-slate-500 break-words", children: "Poll free lawful RSS feeds (e.g. CISA Advisories, BleepingComputer) when ALLOW_DATA_MUTATIONS=true; read-only deployments reject mutations with HTTP 403." })] })] }), _jsxs("div", { className: "flex flex-wrap items-center gap-2 shrink-0", children: [_jsx("button", { type: "button", onClick: () => setRssUrl('https://www.cisa.gov/cybersecurity-advisories/all.xml'), className: "px-2.5 py-1.5 rounded-lg bg-slate-100 hover:bg-slate-200 text-[11px] font-mono text-slate-700 cursor-pointer whitespace-nowrap", children: "CISA XML" }), _jsx("button", { type: "button", onClick: () => setRssUrl('https://www.bleepingcomputer.com/feed/'), className: "px-2.5 py-1.5 rounded-lg bg-slate-100 hover:bg-slate-200 text-[11px] font-mono text-slate-700 cursor-pointer whitespace-nowrap", children: "BleepingComputer" }), _jsx("input", { type: "text", value: rssUrl, onChange: (e) => setRssUrl(e.target.value), className: "w-full sm:w-64 px-3 py-2 text-xs font-mono rounded-xl border border-slate-200 focus:outline-none focus:ring-2 focus:ring-orange-500 min-w-0", placeholder: "RSS Feed URL..." }), _jsx("button", { onClick: handleHarvestRSS, disabled: harvesting, className: "w-full sm:w-auto px-4 py-2 rounded-xl bg-orange-500 hover:bg-orange-600 disabled:opacity-50 text-white font-bold text-xs shadow-sm flex items-center justify-center space-x-1.5 transition-all cursor-pointer whitespace-nowrap", children: harvesting ? (_jsx(RefreshCw, { className: "w-4 h-4 animate-spin" })) : (_jsxs(_Fragment, { children: [_jsx(Zap, { className: "w-4 h-4" }), _jsx("span", { children: "Harvest & Recalculate" })] })) })] })] }), harvestError && (_jsx("div", { className: "mt-4 p-3 bg-rose-50 border border-rose-200 rounded-xl text-xs text-rose-700 font-mono break-words", children: harvestError })), harvestResult && (_jsxs("div", { className: "mt-4 p-3 bg-emerald-50 border border-emerald-200 rounded-xl flex flex-wrap items-center justify-between gap-2 text-xs text-emerald-800 font-mono", children: [_jsxs("div", { className: "flex items-center space-x-2 min-w-0", children: [_jsx(CheckCircle, { className: "w-4 h-4 text-emerald-600 shrink-0" }), _jsxs("span", { className: "break-words", children: ["Harvest Complete: ", harvestResult.new_articles_added, " new articles ingested. Total corpus size: ", harvestResult.total_corpus_size, "."] })] }), _jsxs("span", { className: "font-bold text-emerald-900 shrink-0", children: ["Top Entropy: ", (harvestResult.recalculated_metrics.top_source_entropy * 100).toFixed(1), "%"] })] }))] }), _jsxs("div", { className: "bg-white border border-slate-200/90 rounded-2xl p-6 sm:p-8 shadow-sm space-y-6", children: [_jsxs("div", { className: "flex flex-col md:flex-row md:items-center justify-between gap-4 pb-4 border-b border-slate-100", children: [_jsxs("div", { children: [_jsxs("div", { className: "inline-flex items-center space-x-1.5 px-3 py-1 rounded-md bg-orange-50 border border-orange-200 text-orange-700 font-mono text-xs font-bold mb-2", children: [_jsx(Bell, { className: "w-3.5 h-3.5 text-orange-600" }), _jsx("span", { children: "REAL-TIME THRESHOLD SURVEILLANCE" })] }), _jsx("h2", { className: "text-xl sm:text-2xl font-extrabold text-slate-900 tracking-tight", children: "Active Media Bias & Alarmism Alert Monitor" }), _jsx("p", { className: "text-xs text-slate-500 mt-1 max-w-2xl", children: "Configurable automated risk threshold monitor. Triggers immediate alerts when outlets cross sensationalism ceilings or drop below diversity floors." })] }), _jsxs("div", { className: "flex flex-wrap items-center gap-4 bg-slate-50 p-3 rounded-xl border border-slate-200", children: [_jsxs("div", { className: "flex items-center space-x-2", children: [_jsx("span", { className: "text-[11px] font-mono text-slate-600 font-bold", children: "Alarmism Threshold:" }), _jsx("input", { type: "number", min: "40", max: "95", value: alarmistThreshold, onChange: (e) => setAlarmistThreshold(Number(e.target.value)), className: "w-16 px-2 py-1 text-xs font-mono font-bold rounded-lg border border-slate-300 text-center" })] }), _jsxs("div", { className: "flex items-center space-x-2", children: [_jsx("span", { className: "text-[11px] font-mono text-slate-600 font-bold", children: "Entropy Floor:" }), _jsx("input", { type: "number", step: "0.05", min: "0.3", max: "0.9", value: minEntropy, onChange: (e) => setMinEntropy(Number(e.target.value)), className: "w-16 px-2 py-1 text-xs font-mono font-bold rounded-lg border border-slate-300 text-center" })] })] })] }), loadingAlerts ? (_jsx("div", { className: "text-center py-8 text-xs font-mono text-slate-400", children: "Evaluating alert rules..." })) : (_jsx("div", { className: "grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4", children: alerts.map((alt) => (_jsxs("div", { className: "p-4 rounded-xl border border-rose-200 bg-rose-50/40 flex flex-col justify-between space-y-3 min-w-0", children: [_jsxs("div", { className: "min-w-0", children: [_jsxs("div", { className: "flex flex-wrap items-center justify-between gap-2 mb-1.5", children: [_jsxs("span", { className: "px-2 py-0.5 rounded text-[10px] font-mono font-extrabold uppercase bg-rose-100 text-rose-800 border border-rose-200", children: [alt.severity, " ALERT"] }), _jsx("span", { className: "text-[10px] font-mono text-slate-400", children: alt.timestamp })] }), _jsx("h4", { className: "text-xs font-bold text-slate-900 leading-snug break-words", children: alt.rule_name }), _jsxs("p", { className: "text-[11px] text-slate-600 mt-1 font-mono break-words", children: [_jsx("strong", { children: "Trigger:" }), " ", alt.triggered_by] }), _jsx("p", { className: "text-[11px] text-rose-700 mt-0.5 font-mono break-words", children: alt.message })] }), _jsxs("div", { className: "p-2.5 bg-white rounded-lg border border-rose-100 text-[11px] text-slate-600 font-sans break-words", children: [_jsx("strong", { className: "text-slate-800 font-mono block mb-0.5", children: "Recommended Directive:" }), alt.action_item] })] }, alt.alert_id))) }))] })] }));
};
