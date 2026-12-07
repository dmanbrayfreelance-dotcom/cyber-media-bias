import React, { useState, useEffect } from 'react';
import { Cpu, Layers, AlertTriangle, Grid } from 'lucide-react';
import { api } from '../services/api';

export const ShapExplainability = () => {
    const [benchmark, setBenchmark] = useState(null);
    const [selectedClass, setSelectedClass] = useState('Ransomware');
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState(null);
    const [showMatrix, setShowMatrix] = useState(false);

    useEffect(() => {
        async function loadData() {
            try {
                const data = await api.getMLBenchmark();
                setBenchmark(data);
                const shapClasses = Object.keys(data.global_shap_importance || {});
                const classes = shapClasses.length > 0 ? shapClasses : Object.keys(data.top_features_per_class || {});
                if (classes.length > 0) {
                    setSelectedClass(classes[0]);
                }
            } catch (err) {
                setError(err.message || 'Failed to load ML benchmark and SHAP metrics.');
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
                <span className="text-sm font-medium text-slate-500">Evaluating Multinomial ML Classifiers & SHAP Explanations...</span>
            </div>
        );
    }

    if (error || !benchmark) {
        return (
            <div className="bg-rose-50 border border-rose-200 rounded-3xl p-6 text-rose-700 text-xs flex items-center space-x-2">
                <AlertTriangle className="w-4 h-4 shrink-0" />
                <span>{error || 'ML benchmark evaluation is unavailable.'}</span>
            </div>
        );
    }

    const modelNames = Object.keys(benchmark.models);
    const shapMap = benchmark.global_shap_importance || {};
    const hasShap = Object.keys(shapMap).length > 0;
    const classList = hasShap ? Object.keys(shapMap) : Object.keys(benchmark.top_features_per_class || {});
    const shapFeatures = shapMap[selectedClass] || [];
    const coefFeatures = (benchmark.top_features_per_class || {})[selectedClass] || [];
    const proposed = benchmark.models['Multinomial Logistic Regression (Proposed)'];
    const labels = benchmark.class_labels || classList;
    const confMatrix = proposed?.confusion_matrix || [];

    return (
        <div className="space-y-6">
            <div className="bg-white border border-slate-100 rounded-3xl p-6 sm:p-8 shadow-clean">
                <div className="flex flex-col md:flex-row md:items-center justify-between gap-2 mb-6 border-b border-slate-100 pb-4">
                    <div>
                        <h3 className="text-lg font-extrabold text-slate-900 flex items-center space-x-2">
                            <Cpu className="w-5 h-5 text-orange-500" />
                            <span>Headline Classifier Benchmarking (title text → attack type)</span>
                        </h3>
                        <p className="text-xs text-slate-500 mt-0.5">
                            Functional component of the analyzer (not the paper's model): TF-IDF headline Multinomial LR vs OVR, Naive Bayes and SGD on an article-grouped held-out test set. The paper-aligned reporting-tendency model is shown in the next panel.
                        </p>
                    </div>
                    <div className="flex flex-wrap items-center gap-2">
                        {benchmark.feature_scope && (
                            <span className="text-xs font-mono font-bold px-3 py-1 rounded-full bg-orange-50 border border-orange-200 text-orange-700">
                                Scope: {benchmark.feature_scope}
                            </span>
                        )}
                        <span className="text-xs font-mono font-bold px-3 py-1 rounded-full bg-slate-50 border border-slate-200 text-slate-600">
                            Train/Val/Test: {benchmark.train_set_size || '?'}/{benchmark.validation_set_size || '?'}/{benchmark.test_set_size}
                        </span>
                    </div>
                </div>

                {benchmark.temporal_eval && (
                    <div className="mb-5 p-3.5 rounded-2xl bg-slate-50 border border-slate-200/80 flex flex-wrap items-center justify-between gap-2 text-xs font-mono text-slate-600">
                        <span>Temporal Holdout ({benchmark.temporal_eval.holdout_quarter}, n={benchmark.temporal_eval.test_samples}):</span>
                        <span className="font-bold text-slate-900">
                            Acc {(benchmark.temporal_eval.accuracy * 100).toFixed(1)}% • Macro F1 {(benchmark.temporal_eval.f1_macro * 100).toFixed(1)}% • Weighted F1 {(benchmark.temporal_eval.f1_weighted * 100).toFixed(1)}%
                        </span>
                    </div>
                )}

                <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
                    {modelNames.map((name) => {
                        const m = benchmark.models[name];
                        const isProposed = name.includes('Proposed');
                        return (
                            <div
                                key={name}
                                className={`p-5 rounded-2xl border flex flex-col justify-between transition-all ${
                                    isProposed ? 'bg-orange-50/40 border-orange-300 shadow-md shadow-orange-500/10' : 'bg-white border-slate-200/80 hover:border-slate-300'
                                }`}
                            >
                                <div>
                                    <div className="flex items-center justify-between gap-2 mb-2">
                                        <span className="text-xs font-mono font-bold text-slate-800 line-clamp-2 min-w-0">{name}</span>
                                        {isProposed && <span className="text-[10px] uppercase font-bold px-2 py-0.5 rounded-full bg-orange-500 text-white shrink-0">Proposed</span>}
                                    </div>
                                    <div className="text-2xl font-extrabold font-mono text-orange-600 my-2">
                                        {(m.f1_macro * 100).toFixed(1)}% <span className="text-xs text-slate-400">Macro F1</span>
                                    </div>
                                    <div className="space-y-1.5 text-xs font-mono text-slate-600 pt-3 border-t border-slate-100">
                                        <div className="flex justify-between"><span className="text-slate-400">Accuracy:</span><span className="font-bold text-slate-800">{(m.accuracy * 100).toFixed(1)}%</span></div>
                                        <div className="flex justify-between"><span className="text-slate-400">Precision:</span><span className="font-bold text-slate-800">{(m.precision_macro * 100).toFixed(1)}%</span></div>
                                        <div className="flex justify-between"><span className="text-slate-400">Recall:</span><span className="font-bold text-slate-800">{(m.recall_macro * 100).toFixed(1)}%</span></div>
                                        {m.f1_weighted != null && (
                                            <div className="flex justify-between"><span className="text-slate-400">Weighted F1:</span><span className="font-bold text-slate-800">{(m.f1_weighted * 100).toFixed(1)}%</span></div>
                                        )}
                                    </div>
                                </div>
                            </div>
                        );
                    })}
                </div>

                {benchmark.limitations && (
                    <div className="mt-5 p-3.5 rounded-2xl bg-amber-50/70 border border-amber-200 text-xs text-amber-900 leading-relaxed">
                        <strong>Model Scope Note:</strong> {benchmark.limitations}
                    </div>
                )}

                {proposed && confMatrix.length > 0 && (
                    <div className="mt-5 pt-4 border-t border-slate-100">
                        <button
                            onClick={() => setShowMatrix(!showMatrix)}
                            className="inline-flex items-center space-x-2 px-3.5 py-2 rounded-xl bg-slate-100 hover:bg-slate-200 text-slate-800 text-xs font-mono font-bold cursor-pointer"
                        >
                            <Grid className="w-3.5 h-3.5 text-orange-500" />
                            <span>{showMatrix ? 'Hide Confusion Matrix & Per-Class Metrics' : 'Show Confusion Matrix & Per-Class Metrics'}</span>
                        </button>
                        {showMatrix && (
                            <div className="mt-4 space-y-4 overflow-x-auto">
                                <table className="w-full text-[11px] font-mono border-collapse">
                                    <thead>
                                        <tr className="bg-slate-50 border-b border-slate-200 text-slate-500">
                                            <th className="py-2 px-2 text-left">Class</th>
                                            <th className="py-2 px-2 text-center">Support</th>
                                            <th className="py-2 px-2 text-center">Precision</th>
                                            <th className="py-2 px-2 text-center">Recall</th>
                                            <th className="py-2 px-2 text-center">F1</th>
                                        </tr>
                                    </thead>
                                    <tbody className="divide-y divide-slate-100">
                                        {labels.map((lbl) => (
                                            <tr key={lbl}>
                                                <td className="py-1.5 px-2 font-bold text-slate-800">{lbl}</td>
                                                <td className="py-1.5 px-2 text-center text-slate-500">{proposed.support?.[lbl] ?? '-'}</td>
                                                <td className="py-1.5 px-2 text-center">{proposed.per_class_precision?.[lbl] ?? '-'}</td>
                                                <td className="py-1.5 px-2 text-center">{proposed.per_class_recall?.[lbl] ?? '-'}</td>
                                                <td className="py-1.5 px-2 text-center font-bold text-orange-600">{proposed.per_class_f1?.[lbl] ?? '-'}</td>
                                            </tr>
                                        ))}
                                    </tbody>
                                </table>
                            </div>
                        )}
                    </div>
                )}
            </div>

            <div className="bg-white border border-slate-100 rounded-3xl p-6 sm:p-8 shadow-clean">
                <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 mb-6 border-b border-slate-100 pb-4">
                    <div>
                        <h3 className="text-lg font-extrabold text-slate-900 flex items-center space-x-2">
                            <Layers className="w-5 h-5 text-orange-500" />
                            <span>{hasShap ? 'SHAP: Headline Classification (mean |SHAP| of title words)' : 'Model Feature Weights by Attack Category'}</span>
                        </h3>
                        <p className="text-xs text-slate-500 mt-0.5">
                            {hasShap
                                ? 'Computed directly from the trained Multinomial Logistic Regression model via shap.LinearExplainer on held-out test vectors (model feature attribution, not causal explanation).'
                                : 'Top TF-IDF logistic regression n-gram weights driving each threat class.'}
                        </p>
                    </div>
                    <div className="flex items-center space-x-2 font-mono">
                        <span className="text-xs font-bold text-slate-500">Threat Class:</span>
                        <select
                            value={selectedClass}
                            onChange={(e) => setSelectedClass(e.target.value)}
                            className="bg-slate-50 border border-slate-200 rounded-xl px-3 py-1.5 text-xs text-slate-900 font-bold focus:outline-none focus:border-orange-500"
                        >
                            {classList.map((c) => (
                                <option key={c} value={c}>{c}</option>
                            ))}
                        </select>
                    </div>
                </div>
                <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
                    {(hasShap ? shapFeatures : coefFeatures).map((feat, i) => {
                        const label = hasShap ? feat.feature : feat.word;
                        const val = hasShap ? feat.mean_abs_shap : feat.weight;
                        const barWidth = hasShap ? Math.min(100, Math.max(15, val * 1800)) : Math.min(100, Math.max(20, val * 35));
                        return (
                            <div key={i} className="p-3.5 rounded-2xl bg-slate-50 border border-slate-100 flex items-center justify-between gap-2 text-xs font-mono min-w-0">
                                <div className="flex items-center space-x-2 min-w-0 flex-1">
                                    <span className="text-slate-400 shrink-0">#{i + 1}</span>
                                    <span className="text-slate-900 font-bold truncate">"{label}"</span>
                                </div>
                                <div className="flex items-center space-x-2 shrink-0">
                                    <div className="w-16 sm:w-24 bg-slate-200 rounded-full h-2 overflow-hidden flex">
                                        <div className="bg-orange-500 h-full rounded-full" style={{ width: `${barWidth}%` }} />
                                    </div>
                                    <span className="text-orange-600 font-bold w-14 sm:w-16 text-right">{hasShap ? val.toFixed(4) : `+${val}`}</span>
                                </div>
                            </div>
                        );
                    })}
                </div>
            </div>
        </div>
    );
};
