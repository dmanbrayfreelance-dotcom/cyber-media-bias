import { jsx as _jsx, jsxs as _jsxs } from "react/jsx-runtime";
import React, { useState, useEffect } from 'react';
import { Cpu, Layers } from 'lucide-react';
import { api } from '../services/api';
export const ShapExplainability = () => {
    const [benchmark, setBenchmark] = useState(null);
    const [selectedClass, setSelectedClass] = useState('Ransomware');
    const [loading, setLoading] = useState(true);
    useEffect(() => {
        async function loadData() {
            try {
                const data = await api.getMLBenchmark();
                setBenchmark(data);
                const classes = Object.keys(data.top_features_per_class || {});
                if (classes.length > 0) {
                    setSelectedClass(classes[0]);
                }
            }
            catch (err) {
                console.error('Error loading ML benchmark:', err);
            }
            finally {
                setLoading(false);
            }
        }
        loadData();
    }, []);
    if (loading || !benchmark) {
        return (_jsxs("div", { className: "bg-white rounded-3xl p-8 border border-slate-100 shadow-clean flex items-center justify-center space-x-3", children: [_jsx("div", { className: "w-5 h-5 border-2 border-orange-500 border-t-transparent rounded-full animate-spin" }), _jsx("span", { className: "text-sm font-medium text-slate-500", children: "Evaluating Multinomial ML Classifiers & Baselines..." })] }));
    }
    const modelNames = Object.keys(benchmark.models);
    const classList = Object.keys(benchmark.top_features_per_class || {});
    const topFeatures = benchmark.top_features_per_class[selectedClass] || [];
    return (_jsxs("div", { className: "space-y-6", children: [_jsxs("div", { className: "bg-white border border-slate-100 rounded-3xl p-6 sm:p-8 shadow-clean", children: [_jsxs("div", { className: "flex flex-col md:flex-row md:items-center justify-between gap-2 mb-6 border-b border-slate-100 pb-4", children: [_jsxs("div", { children: [_jsxs("h3", { className: "text-lg font-extrabold text-slate-900 flex items-center space-x-2", children: [_jsx(Cpu, { className: "w-5 h-5 text-orange-500" }), _jsx("span", { children: "Machine Learning Classifier Benchmarking" })] }), _jsx("p", { className: "text-xs text-slate-500 mt-0.5", children: "Multinomial Logistic Regression model benchmarked side-by-side against competitive baselines." })] }), _jsxs("div", { className: "flex flex-wrap items-center gap-2", children: [benchmark.feature_scope && (_jsxs("span", { className: "text-xs font-mono font-bold px-3 py-1 rounded-full bg-orange-50 border border-orange-200 text-orange-700", children: ["Scope: ", benchmark.feature_scope] })), _jsxs("span", { className: "text-xs font-mono font-bold px-3 py-1 rounded-full bg-slate-50 border border-slate-200 text-slate-600", children: ["Test Split Size: ", benchmark.test_set_size, " events"] })] })] }), benchmark.temporal_eval && (_jsxs("div", { className: "mb-5 p-3.5 rounded-2xl bg-slate-50 border border-slate-200/80 flex flex-wrap items-center justify-between gap-2 text-xs font-mono text-slate-600", children: [_jsxs("span", { children: ["Temporal Holdout (", benchmark.temporal_eval.holdout_quarter, ", n=", benchmark.temporal_eval.test_samples, "):"] }), _jsxs("span", { className: "font-bold text-slate-900", children: ["Acc ", (benchmark.temporal_eval.accuracy * 100).toFixed(1), "% \u2022 Macro F1 ", (benchmark.temporal_eval.f1_macro * 100).toFixed(1), "% \u2022 Weighted F1 ", (benchmark.temporal_eval.f1_weighted * 100).toFixed(1), "%"] })] })), _jsx("div", { className: "grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4", children: modelNames.map((name) => {
                            const m = benchmark.models[name];
                            const isProposed = name.includes('Proposed');
                            return (_jsx("div", { className: `p-5 rounded-2xl border flex flex-col justify-between transition-all ${isProposed
                                    ? 'bg-orange-50/40 border-orange-300 shadow-md shadow-orange-500/10'
                                    : 'bg-white border-slate-200/80 hover:border-slate-300'}`, children: _jsxs("div", { children: [_jsxs("div", { className: "flex items-center justify-between mb-2", children: [_jsx("span", { className: "text-xs font-mono font-bold text-slate-800 line-clamp-2", children: name }), isProposed && (_jsx("span", { className: "text-[10px] uppercase font-bold px-2 py-0.5 rounded-full bg-orange-500 text-white", children: "Proposed" }))] }), _jsxs("div", { className: "text-2xl font-extrabold font-mono text-orange-600 my-2", children: [(m.f1_macro * 100).toFixed(1), "% ", _jsx("span", { className: "text-xs text-slate-400", children: "Macro F1" })] }), _jsxs("div", { className: "space-y-1.5 text-xs font-mono text-slate-600 pt-3 border-t border-slate-100", children: [_jsxs("div", { className: "flex justify-between", children: [_jsx("span", { className: "text-slate-400", children: "Accuracy:" }), _jsxs("span", { className: "font-bold text-slate-800", children: [(m.accuracy * 100).toFixed(1), "%"] })] }), _jsxs("div", { className: "flex justify-between", children: [_jsx("span", { className: "text-slate-400", children: "Precision:" }), _jsxs("span", { className: "font-bold text-slate-800", children: [(m.precision_macro * 100).toFixed(1), "%"] })] }), _jsxs("div", { className: "flex justify-between", children: [_jsx("span", { className: "text-slate-400", children: "Recall:" }), _jsxs("span", { className: "font-bold text-slate-800", children: [(m.recall_macro * 100).toFixed(1), "%"] })] })] })] }) }, name));
                        }) })] }), _jsxs("div", { className: "bg-white border border-slate-100 rounded-3xl p-6 sm:p-8 shadow-clean", children: [_jsxs("div", { className: "flex flex-col sm:flex-row sm:items-center justify-between gap-3 mb-6 border-b border-slate-100 pb-4", children: [_jsxs("div", { children: [_jsxs("h3", { className: "text-lg font-extrabold text-slate-900 flex items-center space-x-2", children: [_jsx(Layers, { className: "w-5 h-5 text-orange-500" }), _jsx("span", { children: "Linear Model Feature Weights by Attack Category" })] }), _jsx("p", { className: "text-xs text-slate-500 mt-0.5", children: "Top TF-IDF logistic regression n-gram weights driving each threat class (linear model coefficients, not external SHAP package values)" })] }), _jsxs("div", { className: "flex items-center space-x-2 font-mono", children: [_jsx("span", { className: "text-xs font-bold text-slate-500", children: "Threat Class:" }), _jsx("select", { value: selectedClass, onChange: (e) => setSelectedClass(e.target.value), className: "bg-slate-50 border border-slate-200 rounded-xl px-3 py-1.5 text-xs text-slate-900 font-bold focus:outline-none focus:border-orange-500", children: classList.map((c) => (_jsx("option", { value: c, children: c }, c))) })] })] }), _jsx("div", { className: "grid grid-cols-1 md:grid-cols-2 gap-3", children: topFeatures.map((feat, i) => (_jsxs("div", { className: "p-3.5 rounded-2xl bg-slate-50 border border-slate-100 flex items-center justify-between text-xs font-mono", children: [_jsxs("div", { className: "flex items-center space-x-2 truncate", children: [_jsxs("span", { className: "text-slate-400", children: ["#", i + 1] }), _jsxs("span", { className: "text-slate-900 font-bold", children: ["\"", feat.word, "\""] })] }), _jsxs("div", { className: "flex items-center space-x-2", children: [_jsx("div", { className: "w-24 bg-slate-200 rounded-full h-2 overflow-hidden flex", children: _jsx("div", { className: "bg-orange-500 h-full rounded-full", style: { width: `${Math.min(100, Math.max(20, feat.weight * 35))}%` } }) }), _jsxs("span", { className: "text-orange-600 font-bold w-12 text-right", children: ["+", feat.weight] })] })] }, i))) })] })] }));
};
