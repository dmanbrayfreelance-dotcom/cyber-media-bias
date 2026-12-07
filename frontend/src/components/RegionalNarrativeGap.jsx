import React, { useState, useEffect } from 'react';
import { Globe2, Languages, AlertTriangle, MapPin } from 'lucide-react';
import { api } from '../services/api';

export const RegionalNarrativeGap = () => {
    const [gaps, setGaps] = useState(null);
    const [corpusRegions, setCorpusRegions] = useState([]);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState(null);
    const [selectedId, setSelectedId] = useState(null);

    useEffect(() => {
        async function loadData() {
            try {
                const [data, regData] = await Promise.all([api.getRegionalGaps(), api.getRegionalCorpus()]);
                setGaps(data);
                setCorpusRegions(regData);
                if (data?.incidents?.length > 0) setSelectedId(data.incidents[0].incident_id);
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
                <span className="text-sm font-medium text-slate-500">Computing regional narrative gaps from the corpus...</span>
            </div>
        );
    }

    if (error || !gaps) {
        return (
            <div className="bg-rose-50 border border-rose-200 rounded-3xl p-6 text-rose-700 text-xs flex items-center space-x-2">
                <AlertTriangle className="w-4 h-4 shrink-0" />
                <span>{error || 'Regional gap analysis is unavailable.'}</span>
            </div>
        );
    }

    const selected = (gaps.incidents || []).find((i) => i.incident_id === selectedId);

    return (
        <div className="space-y-6">
            {corpusRegions.length > 0 && (
                <div className="bg-white border border-slate-100 rounded-3xl p-6 sm:p-8 shadow-clean">
                    <h3 className="text-lg font-extrabold text-slate-900 mb-1">Active Corpus Regional Coverage Distribution</h3>
                    <p className="text-xs text-slate-500 mb-4">Computed directly from all normalized real corpus events across geographic regions.</p>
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

            <div className="bg-white border border-slate-100 rounded-3xl p-6 sm:p-8 shadow-clean" id="regional-gap-panel">
                <div className="flex flex-col lg:flex-row lg:items-center justify-between gap-4">
                    <div className="min-w-0">
                        <div className="inline-flex items-center space-x-2 px-3 py-1 rounded-full bg-orange-50 border border-orange-200 text-orange-700 text-xs font-bold font-mono uppercase tracking-wider mb-2">
                            <Languages className="w-3.5 h-3.5 text-orange-600" />
                            <span>Dataset-derived ({gaps.incidents_compared} cross-region incidents)</span>
                        </div>
                        <h2 className="text-2xl font-extrabold text-slate-900 tracking-tight">Regional Narrative Gap Analyzer</h2>
                        <p className="text-xs text-slate-500 mt-1 max-w-3xl">{gaps.method}</p>
                    </div>
                    {gaps.incidents?.length > 0 && (
                        <select
                            value={selectedId || ''}
                            onChange={(e) => setSelectedId(e.target.value)}
                            className="bg-slate-50 border border-slate-200 rounded-xl px-3 py-2 text-xs font-bold font-mono text-slate-800 focus:outline-none focus:border-orange-500 w-full lg:w-auto lg:max-w-md max-w-full min-w-0"
                        >
                            {gaps.incidents.map((inc) => (
                                <option key={inc.incident_id} value={inc.incident_id}>
                                    [{inc.narrative_gap_score}] {inc.representative_title.slice(0, 70)}
                                </option>
                            ))}
                        </select>
                    )}
                </div>

                {!selected ? (
                    <div className="mt-5 p-4 rounded-2xl bg-slate-50 border border-slate-200 text-xs text-slate-600">
                        No incident in the corpus was covered by outlets from two or more identifiable home regions.
                    </div>
                ) : (
                    <>
                        <div className="mt-6 pt-6 border-t border-slate-100 grid grid-cols-2 sm:grid-cols-4 gap-3 font-mono text-xs">
                            <div className="p-3 bg-slate-50 rounded-2xl border border-slate-100"><span className="text-[10px] text-slate-400 block uppercase">Gap score</span><span className="text-xl font-extrabold text-orange-600">{selected.narrative_gap_score}</span> / 100</div>
                            <div className="p-3 bg-slate-50 rounded-2xl border border-slate-100"><span className="text-[10px] text-slate-400 block uppercase">Significance gap</span><span className="text-lg font-bold">{selected.significance_gap}</span></div>
                            <div className="p-3 bg-slate-50 rounded-2xl border border-slate-100"><span className="text-[10px] text-slate-400 block uppercase">Label disagreement</span><span className="text-lg font-bold">{(selected.attack_label_disagreement * 100).toFixed(0)}%</span></div>
                            <div className="p-3 bg-slate-50 rounded-2xl border border-slate-100"><span className="text-[10px] text-slate-400 block uppercase">Reported</span><span className="font-bold">{selected.first_reported} → {selected.last_reported}</span> ({selected.events} events)</div>
                        </div>
                        <div className="grid grid-cols-1 lg:grid-cols-2 gap-4 mt-5">
                            {Object.entries(selected.outlet_regions).map(([region, r]) => (
                                <div key={region} className="p-4 rounded-2xl border border-slate-200 text-xs space-y-1.5">
                                    <span className="inline-flex items-center space-x-1.5 px-3 py-1 rounded-full bg-blue-50 text-blue-700 font-bold font-mono">
                                        <Globe2 className="w-3.5 h-3.5" /><span>Outlets based in {region}</span>
                                    </span>
                                    <p className="font-bold text-slate-900 mt-2">"{r.example_headline}"</p>
                                    <p className="font-mono text-slate-500">{r.outlets.join(', ')} · {r.events} event(s)</p>
                                    <p className="font-mono">Mean significance {r.mean_significance} · alarmism {r.mean_alarmist_score}</p>
                                    <p className="font-mono text-slate-500">Attack labels: {Object.entries(r.attack_type_labels).map(([k, v]) => `${k} (${v})`).join(', ')}</p>
                                </div>
                            ))}
                        </div>
                    </>
                )}
                <p className="text-[11px] text-amber-800 mt-4">{gaps.note}</p>
            </div>

            <DynamicMultilingualInputPanel />
        </div>
    );
};

const DynamicMultilingualInputPanel = () => {
    const [inputText, setInputText] = useState('Hacker haben das Netzwerk eines Krankenhauses in Berlin mit Ransomware angegriffen und Patientendaten verschlüsselt.');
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
                    <h3 className="text-lg font-extrabold text-slate-900">Submit Custom Foreign News Text or URL (German, French, Spanish, Russian; Hindi/Telugu detected but not supported by local NER/sentiment)</h3>
                    <p className="text-xs text-slate-500">Runs local language detection, multilingual NER and sentiment, local Qwen translation (external translation is off by default), and compares alarmism against the English corpus baseline.</p>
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
                        <button onClick={() => setInputText('Schwerer Ransomware-Angriff legt das Netzwerk eines Krankenhauses in Berlin lahm und die Daten der Patienten wurden gestohlen.')} className="px-2.5 py-1 rounded-lg bg-slate-100 hover:bg-slate-200 text-[11px] font-mono font-bold text-slate-700 cursor-pointer">German Sample</button>
                        <button onClick={() => setInputText('Des pirates ont attaqué le réseau d’un hôpital à Paris avec un rançongiciel et volé les données des patients.')} className="px-2.5 py-1 rounded-lg bg-slate-100 hover:bg-slate-200 text-[11px] font-mono font-bold text-slate-700 cursor-pointer">French Sample</button>
                        <button onClick={() => setInputText('हैकर्स ने दिल्ली में एक बैंक पर साइबर हमला किया और ग्राहकों का डेटा चुरा लिया।')} className="px-2.5 py-1 rounded-lg bg-slate-100 hover:bg-slate-200 text-[11px] font-mono font-bold text-slate-700 cursor-pointer">Hindi Sample</button>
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
                            {result.translation_disclosure && <p className="text-[11px] text-slate-500">{result.translation_disclosure}</p>}
                            {result.local_model_support?.note && <p className="text-[11px] font-bold text-rose-700 bg-rose-50 p-2 rounded border border-rose-200">{result.local_model_support.note}</p>}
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
