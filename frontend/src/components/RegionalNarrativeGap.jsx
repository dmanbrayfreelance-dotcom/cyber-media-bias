import React, { useState, useEffect } from 'react';
import { Globe2, Languages, AlertTriangle, MapPin } from 'lucide-react';
import { api } from '../services/api';

export const RegionalNarrativeGap = () => {
    const [incidents, setIncidents] = useState([]);
    const [corpusRegions, setCorpusRegions] = useState([]);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState(null);
    const [selectedIncident, setSelectedIncident] = useState(null);

    useEffect(() => {
        async function loadData() {
            try {
                const [data, regData] = await Promise.all([
                    api.getRegionalGaps(),
                    api.getRegionalCorpus(),
                ]);
                setIncidents(data);
                setCorpusRegions(regData);
                if (data.length > 0) {
                    setSelectedIncident(data[0]);
                }
            } catch (err) {
                setError(err.message || 'Failed to load regional gap data.');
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
                <span className="text-sm font-medium text-slate-500">Loading Multi-Language & Regional Telemetry...</span>
            </div>
        );
    }

    if (error || !selectedIncident) {
        return (
            <div className="bg-rose-50 border border-rose-200 rounded-3xl p-6 text-rose-700 text-xs flex items-center space-x-2">
                <AlertTriangle className="w-4 h-4 shrink-0" />
                <span>{error || 'Regional gap analysis is unavailable.'}</span>
            </div>
        );
    }

    return (
        <div className="space-y-6">
            {corpusRegions.length > 0 && (
                <div className="bg-white border border-slate-100 rounded-3xl p-6 sm:p-8 shadow-clean">
                    <h3 className="text-lg font-extrabold text-slate-900 mb-1">Active Corpus Regional Coverage Distribution</h3>
                    <p className="text-xs text-slate-500 mb-4">Computed directly from all normalized real corpus articles across geographic regions.</p>
                    <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-7 gap-3 font-mono text-xs">
                        {corpusRegions.map((r) => (
                            <div key={r.region} className="p-3 rounded-2xl bg-slate-50 border border-slate-100">
                                <span className="font-bold text-slate-900 block truncate">{r.region}</span>
                                <span className="text-lg font-extrabold text-orange-600 block">{r.article_count}</span>
                                <span className="text-[10px] text-slate-500 block">{r.share_pct}% • Sig {r.mean_significance}/5</span>
                                <span className="text-[10px] text-slate-400 block truncate">Top: {r.top_attack_type}</span>
                            </div>
                        ))}
                    </div>
                </div>
            )}

            <div className="bg-white border border-slate-100 rounded-3xl p-6 sm:p-8 shadow-clean">
                <div className="flex flex-col lg:flex-row lg:items-center justify-between gap-4">
                    <div className="min-w-0">
                        <div className="inline-flex items-center space-x-2 px-3 py-1 rounded-full bg-orange-50 border border-orange-200 text-orange-700 text-xs font-bold font-mono uppercase tracking-wider mb-2">
                            <Languages className="w-3.5 h-3.5 text-orange-600" />
                            <span>Illustrative Cross-Lingual Reference Vignettes</span>
                        </div>
                        <h2 className="text-2xl font-extrabold text-slate-900 tracking-tight">Multi-Language & Regional Narrative Gap Analyzer</h2>
                        <p className="text-sm text-slate-500 mt-1 max-w-2xl">
                            Illustrative curated vignettes comparing Western wire framing with regional reporting alongside the live multilingual NER + sentiment + translation pipeline below.
                        </p>
                    </div>
                    <div className="flex flex-col sm:flex-row sm:items-center gap-2 min-w-0 lg:shrink-0">
                        <span className="text-xs font-mono text-slate-500 font-bold shrink-0">Select Vignette:</span>
                        <select
                            value={selectedIncident.incident_id}
                            onChange={(e) => {
                                const found = incidents.find((i) => i.incident_id === e.target.value);
                                if (found) setSelectedIncident(found);
                            }}
                            className="bg-slate-50 border border-slate-200 rounded-xl px-3 py-2 text-xs font-bold font-mono text-slate-800 focus:outline-none focus:border-orange-500 w-full sm:w-72 max-w-full min-w-0"
                        >
                            {incidents.map((inc) => (
                                <option key={inc.incident_id} value={inc.incident_id}>{inc.title}</option>
                            ))}
                        </select>
                    </div>
                </div>
                <div className="mt-6 pt-6 border-t border-slate-100 grid grid-cols-1 sm:grid-cols-4 gap-3 font-mono">
                    <div className="p-3 bg-slate-50 rounded-2xl border border-slate-100">
                        <span className="text-[10px] text-slate-400 block uppercase">Reference Gap Score</span>
                        <span className="text-xl font-extrabold text-orange-600 mt-0.5 block">{selectedIncident.narrative_gap_score} <span className="text-xs text-slate-400">/ 100</span></span>
                        <span className="text-[10px] text-rose-500 font-bold block mt-0.5">Case-Study Vignette</span>
                    </div>
                    <div className="p-3 bg-slate-50 rounded-2xl border border-slate-100">
                        <span className="text-[10px] text-slate-400 block uppercase">Threat Actor</span>
                        <span className="text-sm font-bold text-slate-900 mt-0.5 block truncate">{selectedIncident.threat_actor}</span>
                        <span className="text-[10px] text-slate-500 block mt-0.5">{selectedIncident.date}</span>
                    </div>
                    <div className="p-3 bg-slate-50 rounded-2xl border border-slate-100 sm:col-span-2">
                        <span className="text-[10px] text-slate-400 block uppercase">Core Discrepancy</span>
                        <p className="text-xs text-slate-700 font-sans mt-0.5 leading-relaxed">{selectedIncident.key_discrepancy}</p>
                    </div>
                </div>
            </div>

            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
                <div className="bg-white border-2 border-slate-100 rounded-3xl p-6 shadow-clean flex flex-col justify-between">
                    <div>
                        <div className="flex flex-wrap items-center justify-between gap-2 mb-3">
                            <span className="inline-flex items-center space-x-1.5 px-3 py-1 rounded-full bg-blue-50 text-blue-700 text-xs font-bold font-mono">
                                <Globe2 className="w-3.5 h-3.5" /><span>Western Global Wire Perspective</span>
                            </span>
                            <span className="text-xs font-mono font-bold text-slate-400 uppercase">Lang: {selectedIncident.western_coverage.language.toUpperCase()}</span>
                        </div>
                        <h4 className="text-lg font-bold text-slate-900 leading-snug mb-3 font-sans">"{selectedIncident.western_coverage.headline}"</h4>
                        <div className="space-y-2 text-xs mb-4">
                            <div className="p-3 rounded-2xl bg-slate-50 border border-slate-100">
                                <span className="text-slate-400 block font-mono text-[10px] uppercase">Reporting Source</span>
                                <span className="font-bold text-slate-900 font-mono text-sm">{selectedIncident.western_coverage.outlet}</span>
                            </div>
                            <div className="p-3 rounded-2xl bg-slate-50 border border-slate-100">
                                <span className="text-slate-400 block font-mono text-[10px] uppercase">Narrative Angle & Framing</span>
                                <span className="font-semibold text-rose-600 block mt-0.5">{selectedIncident.western_coverage.framing}</span>
                                <p className="text-slate-600 mt-1 leading-relaxed">{selectedIncident.western_coverage.key_angle}</p>
                            </div>
                        </div>
                    </div>
                    <div className="grid grid-cols-2 gap-2 pt-3 border-t border-slate-100 font-mono text-center">
                        <div className="p-2 bg-rose-50 rounded-xl text-rose-700"><span className="text-[10px] block">Alarmist Hype</span><span className="text-base font-bold">{selectedIncident.western_coverage.alarmist_score}</span></div>
                        <div className="p-2 bg-slate-100 rounded-xl text-slate-700"><span className="text-[10px] block">Tech Detail</span><span className="text-base font-bold">{selectedIncident.western_coverage.technical_score}</span></div>
                    </div>
                </div>

                <div className="bg-white border-2 border-orange-100 rounded-3xl p-6 shadow-clean flex flex-col justify-between">
                    <div>
                        <div className="flex flex-wrap items-center justify-between gap-2 mb-3">
                            <span className="inline-flex items-center space-x-1.5 px-3 py-1 rounded-full bg-orange-50 text-orange-700 text-xs font-bold font-mono">
                                <Languages className="w-3.5 h-3.5" /><span>Regional / Local Native Perspective</span>
                            </span>
                            <span className="text-xs font-mono font-bold text-orange-600 uppercase">
                                Lang: {selectedIncident.regional_coverage.language.toUpperCase()} ({selectedIncident.regional_coverage.region})
                            </span>
                        </div>
                        <div className="mb-3">
                            <p className="text-base font-bold text-slate-800 italic leading-snug mb-1">"{selectedIncident.regional_coverage.headline}"</p>
                            {selectedIncident.regional_coverage.translated_headline && (
                                <p className="text-xs text-orange-700 font-semibold font-sans">Translated: "{selectedIncident.regional_coverage.translated_headline}"</p>
                            )}
                        </div>
                        <div className="space-y-2 text-xs mb-4">
                            <div className="p-3 rounded-2xl bg-orange-50/50 border border-orange-100">
                                <span className="text-slate-400 block font-mono text-[10px] uppercase">Regional Outlet</span>
                                <span className="font-bold text-slate-900 font-mono text-sm">{selectedIncident.regional_coverage.outlet}</span>
                            </div>
                            <div className="p-3 rounded-2xl bg-orange-50/50 border border-orange-100">
                                <span className="text-slate-400 block font-mono text-[10px] uppercase">Regional Framing Angle</span>
                                <span className="font-semibold text-emerald-700 block mt-0.5">{selectedIncident.regional_coverage.framing}</span>
                                <p className="text-slate-600 mt-1 leading-relaxed">{selectedIncident.regional_coverage.key_angle}</p>
                            </div>
                        </div>
                    </div>
                    <div className="grid grid-cols-2 gap-2 pt-3 border-t border-slate-100 font-mono text-center">
                        <div className="p-2 bg-slate-100 rounded-xl text-slate-700"><span className="text-[10px] block">Alarmist Hype</span><span className="text-base font-bold">{selectedIncident.regional_coverage.alarmist_score}</span></div>
                        <div className="p-2 bg-emerald-50 rounded-xl text-emerald-700"><span className="text-[10px] block">Tech Detail</span><span className="text-base font-bold">{selectedIncident.regional_coverage.technical_score}</span></div>
                    </div>
                </div>
            </div>

            <DynamicMultilingualInputPanel />
        </div>
    );
};

const DynamicMultilingualInputPanel = () => {
    const [inputText, setInputText] = useState('美情报机构炒作中国网络攻击是捞取国防预算的惯用伎俩，相关指控缺乏实质性技术证据与日志追溯。');
    const [analyzing, setAnalyzing] = useState(false);
    const [error, setError] = useState(null);
    const [result, setResult] = useState(null);

    const handleAnalyze = async () => {
        if (!inputText.trim()) return;
        setAnalyzing(true);
        setError(null);
        try {
            const res = await api.analyzeMultilingual(inputText);
            setResult(res);
        } catch (e) {
            setError(e.message || 'Multilingual analysis failed.');
        } finally {
            setAnalyzing(false);
        }
    };

    return (
        <div className="bg-white border border-slate-200/90 rounded-3xl p-6 sm:p-8 shadow-sm space-y-5">
            <div className="flex flex-col md:flex-row md:items-center justify-between gap-2 pb-3 border-b border-slate-100">
                <div>
                    <span className="inline-flex items-center space-x-1.5 px-3 py-1 rounded-md bg-orange-50 text-orange-700 font-mono text-xs font-bold mb-1">
                        <Globe2 className="w-3.5 h-3.5" /><span>DYNAMIC NON-ENGLISH INGESTION PIPELINE</span>
                    </span>
                    <h3 className="text-lg font-extrabold text-slate-900">Submit Custom Foreign News Text or URL (Chinese, Russian, Spanish, German, Hindi, Telugu)</h3>
                    <p className="text-xs text-slate-500">Runs multilingual NER, multilingual sentiment, translation, and compares alarmism against the active English corpus baseline.</p>
                </div>
            </div>

            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
                <div className="space-y-3">
                    <textarea
                        rows={4}
                        value={inputText}
                        onChange={(e) => setInputText(e.target.value)}
                        className="w-full px-3.5 py-2.5 rounded-xl border border-slate-200 text-xs text-slate-800 font-sans focus:outline-none focus:ring-2 focus:ring-orange-500"
                        placeholder="Paste foreign language text or URL..."
                    />
                    <div className="flex flex-wrap gap-2">
                        <button onClick={() => setInputText('Сбои в работе энергосетей в Киеве вызваны кибератакой и износом оборудования.')} className="px-2.5 py-1 rounded-lg bg-slate-100 hover:bg-slate-200 text-[11px] font-mono font-bold text-slate-700 cursor-pointer">Russian Sample</button>
                        <button onClick={() => setInputText('Ataque cibernético en Madrid afecta a sistemas financieros pero la operación continúa.')} className="px-2.5 py-1 rounded-lg bg-slate-100 hover:bg-slate-200 text-[11px] font-mono font-bold text-slate-700 cursor-pointer">Spanish Sample</button>
                        <button onClick={() => setInputText('Schwerer Ransomware-Angriff legt Krankenhausnetzwerk in Berlin lahm.')} className="px-2.5 py-1 rounded-lg bg-slate-100 hover:bg-slate-200 text-[11px] font-mono font-bold text-slate-700 cursor-pointer">German Sample</button>
                    </div>
                    <button
                        onClick={handleAnalyze}
                        disabled={analyzing}
                        className="w-full py-2.5 rounded-xl bg-orange-500 hover:bg-orange-600 disabled:opacity-50 text-white font-bold text-xs shadow-sm flex items-center justify-center space-x-2 transition-all cursor-pointer"
                    >
                        {analyzing ? 'Running Multilingual NER, Sentiment & Translation...' : 'Run Dynamic Cross-Lingual Analysis'}
                    </button>
                    {error && <div className="p-2.5 rounded-xl bg-rose-50 border border-rose-200 text-rose-700 text-xs">{error}</div>}
                </div>

                <div className="bg-slate-50 p-4 rounded-xl border border-slate-200 text-xs">
                    {result ? (
                        <div className="space-y-3">
                            <div className="flex flex-wrap items-center justify-between gap-2">
                                <span className="font-mono font-bold px-2 py-0.5 rounded bg-orange-100 text-orange-800 text-[11px]">
                                    Detected: {result.language_name} ({result.detected_language.toUpperCase()})
                                </span>
                                <span className="font-mono text-slate-500 text-[11px]">
                                    Corpus Delta: <strong>{result.western_baseline_gap_score != null ? `${result.western_baseline_gap_score} pts` : 'N/A'}</strong>
                                </span>
                            </div>
                            <div className="p-2.5 bg-white rounded border border-slate-200 font-sans text-slate-700">
                                <strong className="block text-[11px] font-mono text-slate-400 mb-0.5">English Text ({result.translation_method}):</strong>
                                {result.translated_english_text}
                            </div>
                            <div className="grid grid-cols-2 sm:grid-cols-3 gap-2 font-mono text-[11px]">
                                <div className="p-2 bg-white rounded border border-slate-200"><span className="text-slate-400 block">Attack</span><span className="font-bold text-slate-800">{result.extracted_attack_type}</span></div>
                                <div className="p-2 bg-white rounded border border-slate-200"><span className="text-slate-400 block">Location (NER)</span><span className="font-bold text-slate-800">{result.country || result.location}</span></div>
                                <div className="p-2 bg-white rounded border border-slate-200"><span className="text-slate-400 block">Sentiment</span><span className="font-bold text-emerald-700">{result.sentiment_label || result.regional_framing}</span></div>
                            </div>
                            {result.ner_locations && result.ner_locations.length > 0 && (
                                <div className="flex flex-wrap gap-1">
                                    {result.ner_locations.map((loc, idx) => (
                                        <span key={idx} className="inline-flex items-center space-x-1 px-2 py-0.5 rounded bg-white border border-slate-200 font-mono text-[10px]">
                                            <MapPin className="w-2.5 h-2.5 text-orange-500" />
                                            <span>{loc.text} ({loc.region})</span>
                                        </span>
                                    ))}
                                </div>
                            )}
                            <p className="text-[11px] font-mono text-slate-600 bg-amber-50/60 p-2 rounded border border-amber-200/50">{result.framing_discrepancy_explanation}</p>
                        </div>
                    ) : (
                        <div className="h-full flex items-center justify-center text-center text-slate-400 py-8">
                            Submit non-English cyber telemetry to view script identification, multilingual NER, sentiment, translation, and corpus delta metrics.
                        </div>
                    )}
                </div>
            </div>
        </div>
    );
};
