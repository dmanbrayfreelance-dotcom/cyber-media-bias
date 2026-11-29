import React, { useState, useEffect } from 'react';
import { Cpu, Layers } from 'lucide-react';
import { api } from '../services/api';
import { MLBenchmarkResponse } from '../types/bias';

export const ShapExplainability: React.FC = () => {
  const [benchmark, setBenchmark] = useState<MLBenchmarkResponse | null>(null);
  const [selectedClass, setSelectedClass] = useState<string>('Ransomware');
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
      } catch (err) {
        console.error('Error loading ML benchmark:', err);
      } finally {
        setLoading(false);
      }
    }
    loadData();
  }, []);

  if (loading || !benchmark) {
    return (
      <div className="bg-white rounded-3xl p-8 border border-slate-100 shadow-clean flex items-center justify-center space-x-3">
        <div className="w-5 h-5 border-2 border-orange-500 border-t-transparent rounded-full animate-spin"></div>
        <span className="text-sm font-medium text-slate-500">Evaluating Multinomial ML Classifiers & Baselines...</span>
      </div>
    );
  }

  const modelNames = Object.keys(benchmark.models);
  const classList = Object.keys(benchmark.top_features_per_class || {});
  const topFeatures = benchmark.top_features_per_class[selectedClass] || [];

  return (
    <div className="space-y-6">
      {/* Model Benchmark Cards */}
      <div className="bg-white border border-slate-100 rounded-3xl p-6 sm:p-8 shadow-clean">
        <div className="flex flex-col md:flex-row md:items-center justify-between gap-2 mb-6 border-b border-slate-100 pb-4">
          <div>
            <h3 className="text-lg font-extrabold text-slate-900 flex items-center space-x-2">
              <Cpu className="w-5 h-5 text-orange-500" />
              <span>Machine Learning Classifier Benchmarking</span>
            </h3>
            <p className="text-xs text-slate-500 mt-0.5">
              Multinomial Logistic Regression model benchmarked side-by-side against competitive baselines.
            </p>
          </div>
          <span className="text-xs font-mono font-bold px-3 py-1 rounded-full bg-slate-50 border border-slate-200 text-slate-600">
            Test Split Size: {benchmark.test_set_size} events
          </span>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
          {modelNames.map((name) => {
            const m = benchmark.models[name];
            const isProposed = name.includes('Proposed');
            return (
              <div
                key={name}
                className={`p-5 rounded-2xl border flex flex-col justify-between transition-all ${
                  isProposed
                    ? 'bg-orange-50/40 border-orange-300 shadow-md shadow-orange-500/10'
                    : 'bg-white border-slate-200/80 hover:border-slate-300'
                }`}
              >
                <div>
                  <div className="flex items-center justify-between mb-2">
                    <span className="text-xs font-mono font-bold text-slate-800 line-clamp-2">
                      {name}
                    </span>
                    {isProposed && (
                      <span className="text-[10px] uppercase font-bold px-2 py-0.5 rounded-full bg-orange-500 text-white">
                        Proposed
                      </span>
                    )}
                  </div>

                  <div className="text-2xl font-extrabold font-mono text-orange-600 my-2">
                    {(m.f1_macro * 100).toFixed(1)}% <span className="text-xs text-slate-400">Macro F1</span>
                  </div>

                  <div className="space-y-1.5 text-xs font-mono text-slate-600 pt-3 border-t border-slate-100">
                    <div className="flex justify-between">
                      <span className="text-slate-400">Accuracy:</span>
                      <span className="font-bold text-slate-800">{(m.accuracy * 100).toFixed(1)}%</span>
                    </div>
                    <div className="flex justify-between">
                      <span className="text-slate-400">Precision:</span>
                      <span className="font-bold text-slate-800">{(m.precision_macro * 100).toFixed(1)}%</span>
                    </div>
                    <div className="flex justify-between">
                      <span className="text-slate-400">Recall:</span>
                      <span className="font-bold text-slate-800">{(m.recall_macro * 100).toFixed(1)}%</span>
                    </div>
                  </div>
                </div>
              </div>
            );
          })}
        </div>
      </div>

      {/* SHAP Feature Attribution by Threat Class */}
      <div className="bg-white border border-slate-100 rounded-3xl p-6 sm:p-8 shadow-clean">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 mb-6 border-b border-slate-100 pb-4">
          <div>
            <h3 className="text-lg font-extrabold text-slate-900 flex items-center space-x-2">
              <Layers className="w-5 h-5 text-orange-500" />
              <span>Feature Attribution (SHAP Values) by Attack Category</span>
            </h3>
            <p className="text-xs text-slate-500 mt-0.5">
              Explaining the key n-grams and vocabulary that drive the model toward classifying a threat narrative
            </p>
          </div>

          {/* Class Selector */}
          <div className="flex items-center space-x-2 font-mono">
            <span className="text-xs font-bold text-slate-500">Threat Class:</span>
            <select
              value={selectedClass}
              onChange={(e) => setSelectedClass(e.target.value)}
              className="bg-slate-50 border border-slate-200 rounded-xl px-3 py-1.5 text-xs text-slate-900 font-bold focus:outline-none focus:border-orange-500"
            >
              {classList.map((c) => (
                <option key={c} value={c}>
                  {c}
                </option>
              ))}
            </select>
          </div>
        </div>

        {/* Feature Weights Grid */}
        <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
          {topFeatures.map((feat, i) => (
            <div
              key={i}
              className="p-3.5 rounded-2xl bg-slate-50 border border-slate-100 flex items-center justify-between text-xs font-mono"
            >
              <div className="flex items-center space-x-2 truncate">
                <span className="text-slate-400">#{i + 1}</span>
                <span className="text-slate-900 font-bold">"{feat.word}"</span>
              </div>
              <div className="flex items-center space-x-2">
                <div className="w-24 bg-slate-200 rounded-full h-2 overflow-hidden flex">
                  <div
                    className="bg-orange-500 h-full rounded-full"
                    style={{ width: `${Math.min(100, Math.max(20, feat.weight * 35))}%` }}
                  />
                </div>
                <span className="text-orange-600 font-bold w-12 text-right">+{feat.weight}</span>
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
};
