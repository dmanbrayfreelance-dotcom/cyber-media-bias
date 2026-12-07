import React, { useEffect, useState } from 'react';
import { Scale, AlertTriangle, Grid, Info } from 'lucide-react';
import { api } from '../services/api';

const pct = (v) => (v == null ? '-' : `${(v * 100).toFixed(1)}%`);
const LOCATIONS = ['Global', 'North America', 'Europe', 'Asia-Pacific', 'Middle East', 'Africa', 'Latin America'];
const TABS = [
    { id: 'model', label: 'Paper model: MLR vs LR vs NB' },
    { id: 'shap', label: 'SHAP: reporting tendency' },
    { id: 'bias', label: 'Bias-score breakdown (statistical)' },
];

const Bar = ({ value, max }) => {
    const w = max > 0 ? Math.min(100, (Math.abs(value) / max) * 100) : 0;
    return (
        <div className="w-28 bg-slate-200 rounded-full h-2 overflow-hidden">
            <div className={`h-full rounded-full ${value >= 0 ? 'bg-orange-500' : 'bg-sky-500'}`} style={{ width: `${w}%` }} />
        </div>
    );
};

export const ReportingTendencyPanel = () => {
    const [tab, setTab] = useState('model');
    const [data, setData] = useState(null);
    const [bias4d, setBias4d] = useState(null);
    const [error, setError] = useState(null);
    const [showCm, setShowCm] = useState(false);
    const [form, setForm] = useState({ source: '', location: 'Global', significance: 3 });
    const [explanation, setExplanation] = useState(null);
    const [explaining, setExplaining] = useState(false);

    useEffect(() => {
        Promise.all([api.getReportingTendency(), api.getBias4D(5)])
            .then(([rt, b]) => {
                setData(rt);
                setBias4d(b);
                const first = rt?.source_tendencies?.[0];
                if (first) setForm({ source: first.source_domain, location: first.typical_location, significance: first.typical_significance });
            })
            .catch((e) => setError(e.message || 'Failed to load the reporting-tendency model.'));
    }, []);

    const runExplain = async () => {
        if (!form.source) return;
        setExplaining(true);
        try {
            setExplanation(await api.explainReportingTendency(form.source, form.location, form.significance));
        } catch (e) {
            setError(e.message);
        } finally {
            setExplaining(false);
        }
    };

    if (error) {
        return (
            <div className="bg-rose-50 border border-rose-200 rounded-3xl p-6 text-rose-700 text-xs flex items-center space-x-2">
                <AlertTriangle className="w-4 h-4 shrink-0" />
                <span>{error}</span>
            </div>
        );
    }
    if (!data) {
        return (
            <div className="bg-white rounded-3xl p-8 border border-slate-100 shadow-clean text-sm text-slate-500">
                Loading paper-aligned reporting-tendency model...
            </div>
        );
    }

    const m = data.manifest;
    const modelNames = Object.keys(m.models);
    const quarters = Object.keys(m.models[modelNames[0]].per_quarter_test || {});
    const mlrName = modelNames.find((n) => n.startsWith('Multinomial')) || modelNames[0];
    const labels = m.class_labels || [];
    const cm = m.models[mlrName].confusion_matrix || [];

    return (
        <div className="bg-white border border-slate-100 rounded-3xl p-6 sm:p-8 shadow-clean" id="reporting-tendency-panel">
            <div className="flex flex-col md:flex-row md:items-center justify-between gap-3 mb-5 border-b border-slate-100 pb-4">
                <div>
                    <h3 className="text-lg font-extrabold text-slate-900 flex items-center space-x-2">
                        <Scale className="w-5 h-5 text-orange-500" />
                        <span>Reporting-Tendency Model (IEEE paper formulation)</span>
                    </h3>
                    <p className="text-xs text-slate-500 mt-0.5">
                        Predicts attack type from news source + geographic location + event significance (paper Eq. 13). Article-grouped split, seed {m.random_seed},
                        train {m.train_size} / test {m.test_size} events, {m.test_articles_overlapping_train} test articles overlap training.
                    </p>
                </div>
                <div className="flex flex-wrap gap-2">
                    {TABS.map((t) => (
                        <button
                            key={t.id}
                            onClick={() => setTab(t.id)}
                            className={`px-3 py-1.5 rounded-xl text-xs font-bold cursor-pointer ${tab === t.id ? 'bg-orange-500 text-white' : 'bg-slate-100 text-slate-700 hover:bg-slate-200'}`}
                        >
                            {t.label}
                        </button>
                    ))}
                </div>
            </div>

            {tab === 'model' && (
                <div className="space-y-5">
                    <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                        {modelNames.map((name) => {
                            const r = m.models[name];
                            const cv = m.grouped_5fold_cv_accuracy?.[name];
                            return (
                                <div key={name} className={`p-5 rounded-2xl border ${name === mlrName ? 'border-orange-300 bg-orange-50/40' : 'border-slate-200'}`}>
                                    <div className="text-xs font-mono font-bold text-slate-800 mb-2">{name}</div>
                                    <div className="text-2xl font-extrabold font-mono text-orange-600">{pct(r.test.accuracy)} <span className="text-xs text-slate-400">accuracy</span></div>
                                    <div className="mt-3 pt-3 border-t border-slate-100 space-y-1 text-xs font-mono text-slate-600">
                                        <div className="flex justify-between"><span>Weighted P / R / F1</span><span className="font-bold">{pct(r.test.precision_weighted)} / {pct(r.test.recall_weighted)} / {pct(r.test.f1_weighted)}</span></div>
                                        <div className="flex justify-between"><span>Macro F1</span><span className="font-bold">{pct(r.test.f1_macro)}</span></div>
                                        {cv && <div className="flex justify-between"><span>5-fold grouped CV acc.</span><span className="font-bold">{pct(cv.mean)} ± {pct(cv.std)}</span></div>}
                                        <div className="flex justify-between"><span>Peak quarter (W-F1)</span><span className="font-bold">{r.peak_quarter_by_weighted_f1}</span></div>
                                    </div>
                                </div>
                            );
                        })}
                    </div>

                    <div className="overflow-x-auto">
                        <table className="w-full text-[11px] font-mono border-collapse">
                            <thead>
                                <tr className="bg-slate-50 border-b border-slate-200 text-slate-500">
                                    <th className="py-2 px-2 text-left">Quarter (test events)</th>
                                    {modelNames.map((n) => <th key={n} className="py-2 px-2 text-center">{n.split(' (')[0]} acc / W-F1</th>)}
                                </tr>
                            </thead>
                            <tbody className="divide-y divide-slate-100">
                                {quarters.map((q) => (
                                    <tr key={q}>
                                        <td className="py-1.5 px-2 font-bold text-slate-800">{q} (n={m.models[mlrName].per_quarter_test[q].n})</td>
                                        {modelNames.map((n) => {
                                            const r = m.models[n].per_quarter_test[q];
                                            return <td key={n} className="py-1.5 px-2 text-center">{pct(r.accuracy)} / {pct(r.f1_weighted)}</td>;
                                        })}
                                    </tr>
                                ))}
                            </tbody>
                        </table>
                    </div>

                    <div className="p-3.5 rounded-2xl bg-slate-50 border border-slate-200 text-xs text-slate-700 leading-relaxed">
                        <strong>Is MLR distinguishable from LR?</strong> McNemar exact test on the test set: MLR right / LR wrong = {m.mlr_vs_lr_mcnemar.mlr_correct_lr_wrong},
                        LR right / MLR wrong = {m.mlr_vs_lr_mcnemar.lr_correct_mlr_wrong}, p = {m.mlr_vs_lr_mcnemar.p_value} →{' '}
                        <strong>{m.mlr_vs_lr_mcnemar['distinguishable_at_0.05'] ? 'statistically different' : 'not statistically different'}</strong>. Majority-class baseline accuracy: {pct(m.majority_class_baseline_accuracy)}.
                    </div>
                    <div className="p-3.5 rounded-2xl bg-amber-50/70 border border-amber-200 text-xs text-amber-900 leading-relaxed flex gap-2">
                        <Info className="w-4 h-4 shrink-0 mt-0.5" />
                        <span>
                            The base paper reports 81.2% accuracy (peak P/R/F1 83.5/81.4/82.2%) for this formulation. On the published dataset with an article-grouped protocol it is
                            not reproduced; the values above are the genuine results.
                        </span>
                    </div>

                    <button onClick={() => setShowCm(!showCm)} className="inline-flex items-center space-x-2 px-3.5 py-2 rounded-xl bg-slate-100 hover:bg-slate-200 text-xs font-mono font-bold cursor-pointer">
                        <Grid className="w-3.5 h-3.5 text-orange-500" />
                        <span>{showCm ? 'Hide' : 'Show'} MLR confusion matrix</span>
                    </button>
                    {showCm && (
                        <div className="overflow-x-auto">
                            <table className="text-[10px] font-mono border-collapse">
                                <thead>
                                    <tr><th className="p-1 text-left text-slate-400">true \ pred</th>{labels.map((l) => <th key={l} className="p-1 text-slate-500">{l}</th>)}</tr>
                                </thead>
                                <tbody>
                                    {cm.map((row, i) => (
                                        <tr key={labels[i]}>
                                            <td className="p-1 font-bold text-slate-700">{labels[i]}</td>
                                            {row.map((v, j) => <td key={j} className={`p-1 text-center ${i === j ? 'bg-orange-100 font-bold' : ''}`}>{v}</td>)}
                                        </tr>
                                    ))}
                                </tbody>
                            </table>
                        </div>
                    )}
                </div>
            )}

            {tab === 'shap' && (
                <div className="space-y-5">
                    <p className="text-xs text-slate-500">
                        <code>shap.LinearExplainer</code> on the paper-aligned MLR, grouped by predictor (log-odds contribution towards the predicted attack type).
                        This is different from the headline-classifier SHAP above, which explains words in a title.
                    </p>
                    <div className="overflow-x-auto">
                        <table className="w-full text-[11px] font-mono border-collapse">
                            <thead>
                                <tr className="bg-slate-50 border-b border-slate-200 text-slate-500">
                                    <th className="py-2 px-2 text-left">Source (events)</th>
                                    <th className="py-2 px-2 text-left">Typical location / sig.</th>
                                    <th className="py-2 px-2 text-left">Predicted tendency</th>
                                    <th className="py-2 px-2 text-left">SHAP: source</th>
                                    <th className="py-2 px-2 text-left">SHAP: location</th>
                                    <th className="py-2 px-2 text-left">SHAP: significance</th>
                                </tr>
                            </thead>
                            <tbody className="divide-y divide-slate-100">
                                {data.source_tendencies.map((s) => {
                                    const v = s.shap_by_predictor;
                                    const max = Math.max(...Object.values(v).map(Math.abs), 0.01);
                                    return (
                                        <tr key={s.source_domain}>
                                            <td className="py-1.5 px-2 font-bold text-slate-800">{s.source_domain} ({s.events})</td>
                                            <td className="py-1.5 px-2">{s.typical_location} / {s.typical_significance}</td>
                                            <td className="py-1.5 px-2">{s.predicted_tendency} ({pct(s.predicted_probability)})</td>
                                            {['News source', 'Geographic location', 'Event significance'].map((k) => (
                                                <td key={k} className="py-1.5 px-2"><div className="flex items-center gap-2"><Bar value={v[k]} max={max} /><span>{v[k].toFixed(2)}</span></div></td>
                                            ))}
                                        </tr>
                                    );
                                })}
                            </tbody>
                        </table>
                    </div>

                    <div className="p-4 rounded-2xl border border-slate-200 space-y-3">
                        <div className="text-xs font-bold text-slate-800">Explain one combination</div>
                        <div className="flex flex-wrap gap-2 items-center text-xs">
                            <select value={form.source} onChange={(e) => setForm({ ...form, source: e.target.value })} className="bg-slate-50 border border-slate-200 rounded-xl px-2 py-1.5">
                                {data.source_tendencies.map((s) => <option key={s.source_domain} value={s.source_domain}>{s.source_domain}</option>)}
                            </select>
                            <select value={form.location} onChange={(e) => setForm({ ...form, location: e.target.value })} className="bg-slate-50 border border-slate-200 rounded-xl px-2 py-1.5">
                                {LOCATIONS.map((l) => <option key={l} value={l}>{l}</option>)}
                            </select>
                            <select value={form.significance} onChange={(e) => setForm({ ...form, significance: Number(e.target.value) })} className="bg-slate-50 border border-slate-200 rounded-xl px-2 py-1.5">
                                {[1, 2, 3, 4, 5].map((n) => <option key={n} value={n}>significance {n}</option>)}
                            </select>
                            <button onClick={runExplain} disabled={explaining} className="px-3 py-1.5 rounded-xl bg-orange-500 text-white font-bold cursor-pointer">
                                {explaining ? 'Explaining...' : 'Explain with SHAP'}
                            </button>
                        </div>
                        {explanation && (
                            <div className="text-xs font-mono space-y-2" id="reporting-tendency-explanation">
                                <div>Predicted: <strong>{explanation.predicted_class}</strong> ({pct(explanation.class_probabilities[explanation.predicted_class])}) · base value {explanation.base_value}</div>
                                {explanation.active_feature_shap.map((f) => (
                                    <div key={f.feature} className="flex items-center gap-2">
                                        <span className="w-64 truncate">{f.feature}</span>
                                        <Bar value={f.shap_value} max={Math.max(...explanation.active_feature_shap.map((x) => Math.abs(x.shap_value)), 0.01)} />
                                        <span>{f.shap_value > 0 ? '+' : ''}{f.shap_value}</span>
                                    </div>
                                ))}
                            </div>
                        )}
                    </div>
                    <div className="p-3 rounded-2xl bg-amber-50/70 border border-amber-200 text-xs text-amber-900">{data.disclaimer}</div>
                </div>
            )}

            {tab === 'bias' && bias4d && (
                <div className="space-y-4">
                    <p className="text-xs text-slate-500">
                        Not SHAP. The 4-D bias index is a statistic: 100 × mean of the Jensen–Shannon divergences between a source's distribution and the corpus
                        for each dimension. Each column shows that dimension's share of the index. A high index means the coverage mix differs from the corpus
                        average; it does not by itself prove bias or inaccuracy.
                    </p>
                    <div className="overflow-x-auto">
                        <table className="w-full text-[11px] font-mono border-collapse">
                            <thead>
                                <tr className="bg-slate-50 border-b border-slate-200 text-slate-500">
                                    <th className="py-2 px-2 text-left">Source</th>
                                    <th className="py-2 px-2 text-center">4-D index</th>
                                    <th className="py-2 px-2 text-center">Location</th>
                                    <th className="py-2 px-2 text-center">Significance</th>
                                    <th className="py-2 px-2 text-center">Attack type</th>
                                    <th className="py-2 px-2 text-center">Industry</th>
                                </tr>
                            </thead>
                            <tbody className="divide-y divide-slate-100">
                                {bias4d.sources.slice(0, 15).map((s) => {
                                    const dims = [s.location_bias, s.significance_bias, s.attack_type_bias, s.industry_bias].map((d) => d?.jsd_vs_corpus || 0);
                                    const total = dims.reduce((a, b) => a + b, 0) || 1;
                                    return (
                                        <tr key={s.source_domain}>
                                            <td className="py-1.5 px-2 font-bold text-slate-800">{s.source} {s.sparse_source ? '(sparse)' : ''}</td>
                                            <td className="py-1.5 px-2 text-center font-bold text-orange-600">{s.bias_index_4d}</td>
                                            {dims.map((d, i) => <td key={i} className="py-1.5 px-2 text-center">{d.toFixed(3)} ({Math.round((d / total) * 100)}%)</td>)}
                                        </tr>
                                    );
                                })}
                            </tbody>
                        </table>
                    </div>
                </div>
            )}
        </div>
    );
};
