import React, { useState, useEffect } from 'react';
import { Sliders, Plus, Play } from 'lucide-react';
import { api } from '../services/api';
import { BayesianInferenceResponse } from '../types/bias';

export const BayesianPriorSimulator: React.FC = () => {
  const [bayesianData, setBayesianData] = useState<BayesianInferenceResponse | null>(null);
  const [priorMode, setPriorMode] = useState<string>('empirical');
  const [customPriors, setCustomPriors] = useState<Record<string, number>>({});
  const [simulatedArticles, setSimulatedArticles] = useState<any[]>([]);
  const [simSource, setSimSource] = useState<string>('CNN Tech');
  const [simAttack, setSimAttack] = useState<string>('Zero-Day');
  const [simSig, setSimSig] = useState<number>(5);
  const [loading, setLoading] = useState<boolean>(true);
  const [simulating, setSimulating] = useState<boolean>(false);

  useEffect(() => {
    async function loadData() {
      try {
        const data = await api.getBayesian(priorMode);
        setBayesianData(data);
        setCustomPriors(data.prior_distribution);
      } catch (err) {
        console.error('Error loading Bayesian inference:', err);
      } finally {
        setLoading(false);
      }
    }
    loadData();
  }, [priorMode]);

  const handleSimulateUpdate = async () => {
    setSimulating(true);
    try {
      const updated = await api.simulateBayesian(priorMode, customPriors, simulatedArticles);
      setBayesianData(updated);
    } catch (err) {
      console.error('Failed to simulate:', err);
    } finally {
      setSimulating(false);
    }
  };

  const addSimulatedObservation = () => {
    const newArt = {
      source: simSource,
      attack_type: simAttack,
      significance_score: Number(simSig)
    };
    setSimulatedArticles([...simulatedArticles, newArt]);
  };

  const clearSimulations = () => {
    setSimulatedArticles([]);
  };

  if (loading || !bayesianData) {
    return (
      <div className="bg-white rounded-3xl p-8 border border-slate-100 shadow-clean flex items-center justify-center space-x-3">
        <div className="w-5 h-5 border-2 border-orange-500 border-t-transparent rounded-full animate-spin"></div>
        <span className="text-sm font-medium text-slate-500">Computing Dirichlet-Multinomial Bayesian Engine...</span>
      </div>
    );
  }

  const attackList = Object.keys(bayesianData.prior_distribution);
  const sourceList = Object.keys(bayesianData.source_conditional_posteriors);

  return (
    <div className="space-y-6">
      {/* Simulator Control Header */}
      <div className="bg-white border border-slate-100 rounded-3xl p-6 sm:p-8 shadow-clean">
        <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
          <div>
            <div className="inline-flex items-center space-x-2 px-3 py-1 rounded-full bg-orange-50 border border-orange-200 text-orange-700 text-xs font-bold font-mono uppercase tracking-wider mb-2">
              <Sliders className="w-3.5 h-3.5 text-orange-600" />
              <span>Conjugate Dirichlet-Multinomial Inference</span>
            </div>
            <h2 className="text-2xl font-extrabold text-slate-900 tracking-tight">
              Interactive "What-If" Bayesian Prior Simulator
            </h2>
            <p className="text-sm text-slate-500 mt-1 max-w-2xl">
              Simulate dynamic belief updating across cybersecurity news sources. Tweak prior probability weights or inject simulated breaking events to observe live posterior shifts P(Attack | Source).
            </p>
          </div>

          {/* Prior Mode Toggle */}
          <div className="flex items-center space-x-1.5 bg-slate-50 p-1.5 rounded-2xl border border-slate-200">
            <button
              onClick={() => setPriorMode('empirical')}
              className={`px-3 py-1.5 rounded-xl text-xs font-mono font-bold transition-all ${
                priorMode === 'empirical' ? 'bg-orange-500 text-white shadow-sm' : 'text-slate-600 hover:text-slate-900'
              }`}
            >
              Empirical Prior
            </button>
            <button
              onClick={() => setPriorMode('uniform')}
              className={`px-3 py-1.5 rounded-xl text-xs font-mono font-bold transition-all ${
                priorMode === 'uniform' ? 'bg-orange-500 text-white shadow-sm' : 'text-slate-600 hover:text-slate-900'
              }`}
            >
              Uniform Jeffrey's
            </button>
          </div>
        </div>

        {/* Observation Injection Panel */}
        <div className="mt-6 p-5 rounded-2xl bg-slate-50 border border-slate-100 grid grid-cols-1 sm:grid-cols-4 gap-3 items-end">
          <div>
            <label className="text-[11px] font-mono font-bold text-slate-500 block mb-1">Target Source</label>
            <select
              value={simSource}
              onChange={(e) => setSimSource(e.target.value)}
              className="w-full bg-white border border-slate-200 rounded-xl px-3 py-2 text-xs text-slate-900 font-mono font-bold focus:outline-none focus:border-orange-500"
            >
              {sourceList.map((s) => (
                <option key={s} value={s}>{s}</option>
              ))}
            </select>
          </div>

          <div>
            <label className="text-[11px] font-mono font-bold text-slate-500 block mb-1">Simulated Threat</label>
            <select
              value={simAttack}
              onChange={(e) => setSimAttack(e.target.value)}
              className="w-full bg-white border border-slate-200 rounded-xl px-3 py-2 text-xs text-slate-900 font-mono font-bold focus:outline-none focus:border-orange-500"
            >
              {attackList.map((a) => (
                <option key={a} value={a}>{a}</option>
              ))}
            </select>
          </div>

          <div>
            <label className="text-[11px] font-mono font-bold text-slate-500 block mb-1">Significance (0–5)</label>
            <select
              value={simSig}
              onChange={(e) => setSimSig(Number(e.target.value))}
              className="w-full bg-white border border-slate-200 rounded-xl px-3 py-2 text-xs text-slate-900 font-mono font-bold focus:outline-none focus:border-orange-500"
            >
              {[1, 2, 3, 4, 5].map((lvl) => (
                <option key={lvl} value={lvl}>Level {lvl}</option>
              ))}
            </select>
          </div>

          <div className="flex space-x-2">
            <button
              onClick={addSimulatedObservation}
              className="flex-1 py-2.5 px-3 rounded-xl bg-slate-900 hover:bg-slate-800 text-white font-bold text-xs flex items-center justify-center space-x-1 transition-colors cursor-pointer"
            >
              <Plus className="w-3.5 h-3.5" />
              <span>Add Event</span>
            </button>
            <button
              onClick={handleSimulateUpdate}
              disabled={simulating}
              className="py-2.5 px-3.5 rounded-xl bg-orange-500 hover:bg-orange-600 text-white font-bold text-xs flex items-center justify-center space-x-1 shadow-orange-glow transition-all cursor-pointer"
            >
              <Play className="w-3.5 h-3.5" />
              <span>Update Belief</span>
            </button>
          </div>
        </div>

        {/* Active Simulated Queue */}
        {simulatedArticles.length > 0 && (
          <div className="mt-3 flex items-center justify-between text-xs text-slate-600 font-mono bg-orange-50/60 px-4 py-2.5 rounded-xl border border-orange-200">
            <span>
              Queued Simulated Observations: <strong className="text-orange-600">{simulatedArticles.length}</strong>
            </span>
            <button onClick={clearSimulations} className="text-rose-600 hover:underline text-[11px] font-bold">
              Clear Queue
            </button>
          </div>
        )}
      </div>

      {/* Posterior Probabilities Grid: P(Attack | Source) */}
      <div className="bg-white border border-slate-100 rounded-3xl p-6 sm:p-8 shadow-clean">
        <h3 className="text-sm font-bold text-slate-900 mb-4 flex items-center justify-between">
          <span className="font-mono">Conditional Posterior Probabilities P(Attack | Source)</span>
          <span className="text-xs text-slate-400 font-mono">Dirichlet-Multinomial Conjugate Update</span>
        </h3>

        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {sourceList.map((src) => {
            const posteriors = bayesianData.source_conditional_posteriors[src] || {};
            const highSigProb = bayesianData.high_significance_posteriors[src] || 0.0;
            const topAttack = Object.keys(posteriors).reduce((a, b) => (posteriors[a] > posteriors[b] ? a : b), 'Ransomware');

            return (
              <div key={src} className="p-5 rounded-2xl bg-slate-50 border border-slate-100 flex flex-col justify-between">
                <div>
                  <div className="flex items-center justify-between mb-2">
                    <span className="font-extrabold text-sm text-slate-900 font-mono">{src}</span>
                    <span className="text-[10px] font-mono font-bold px-2.5 py-0.5 rounded-full bg-rose-50 text-rose-700 border border-rose-200">
                      P(Sig≥4): {(highSigProb * 100).toFixed(0)}%
                    </span>
                  </div>

                  <p className="text-xs text-slate-500 mb-3">
                    Top Posterior Bias: <strong className="text-slate-800 font-mono">{topAttack}</strong> ({(posteriors[topAttack] * 100).toFixed(1)}%)
                  </p>

                  <div className="space-y-1.5">
                    {['Ransomware', 'Supply Chain', 'Zero-Day', 'APT'].map((att) => {
                      const prob = posteriors[att] || 0.0;
                      return (
                        <div key={att} className="text-xs font-mono flex items-center">
                          <span className="w-24 text-slate-600 truncate">{att}</span>
                          <div className="flex-1 mx-2 bg-slate-200 rounded-full h-2 overflow-hidden flex">
                            <div
                              className="bg-orange-500 h-full rounded-full transition-all duration-500"
                              style={{ width: `${prob * 100}%` }}
                            />
                          </div>
                          <span className="w-12 text-right text-slate-800 font-bold">{(prob * 100).toFixed(1)}%</span>
                        </div>
                      );
                    })}
                  </div>
                </div>
              </div>
            );
          })}
        </div>
      </div>
    </div>
  );
};
