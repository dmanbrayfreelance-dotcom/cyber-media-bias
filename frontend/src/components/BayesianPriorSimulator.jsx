import { jsx as _jsx, jsxs as _jsxs } from "react/jsx-runtime";
import React, { useState, useEffect } from 'react';
import { Sliders, Plus, Play } from 'lucide-react';
import { api } from '../services/api';
export const BayesianPriorSimulator = () => {
    const [bayesianData, setBayesianData] = useState(null);
    const [priorMode, setPriorMode] = useState('empirical');
    const [customPriors, setCustomPriors] = useState({});
    const [simulatedArticles, setSimulatedArticles] = useState([]);
    const [simSource, setSimSource] = useState('CNN Tech');
    const [simAttack, setSimAttack] = useState('Zero-Day');
    const [simSig, setSimSig] = useState(5);
    const [loading, setLoading] = useState(true);
    const [simulating, setSimulating] = useState(false);
    useEffect(() => {
        async function loadData() {
            try {
                const data = await api.getBayesian(priorMode);
                setBayesianData(data);
                setCustomPriors(data.prior_distribution);
            }
            catch (err) {
                console.error('Error loading Bayesian inference:', err);
            }
            finally {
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
        }
        catch (err) {
            console.error('Failed to simulate:', err);
        }
        finally {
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
        return (_jsxs("div", { className: "bg-white rounded-3xl p-8 border border-slate-100 shadow-clean flex items-center justify-center space-x-3", children: [_jsx("div", { className: "w-5 h-5 border-2 border-orange-500 border-t-transparent rounded-full animate-spin" }), _jsx("span", { className: "text-sm font-medium text-slate-500", children: "Computing Dirichlet-Multinomial Bayesian Engine..." })] }));
    }
    const attackList = Object.keys(bayesianData.prior_distribution);
    const sourceList = Object.keys(bayesianData.source_conditional_posteriors);
    return (_jsxs("div", { className: "space-y-6", children: [_jsxs("div", { className: "bg-white border border-slate-100 rounded-3xl p-6 sm:p-8 shadow-clean", children: [_jsxs("div", { className: "flex flex-col md:flex-row md:items-center justify-between gap-4", children: [_jsxs("div", { children: [_jsxs("div", { className: "inline-flex items-center space-x-2 px-3 py-1 rounded-full bg-orange-50 border border-orange-200 text-orange-700 text-xs font-bold font-mono uppercase tracking-wider mb-2", children: [_jsx(Sliders, { className: "w-3.5 h-3.5 text-orange-600" }), _jsx("span", { children: "Conjugate Dirichlet-Multinomial Inference" })] }), _jsx("h2", { className: "text-2xl font-extrabold text-slate-900 tracking-tight", children: "Interactive \"What-If\" Bayesian Prior Simulator" }), _jsx("p", { className: "text-sm text-slate-500 mt-1 max-w-2xl", children: "Simulate dynamic belief updating across cybersecurity news sources. Tweak prior probability weights or inject simulated breaking events to observe live posterior shifts P(Attack | Source)." })] }), _jsxs("div", { className: "flex flex-wrap items-center gap-1.5 bg-slate-50 p-1.5 rounded-2xl border border-slate-200 self-start md:self-auto", children: [_jsx("button", { onClick: () => setPriorMode('empirical'), className: `px-3 py-1.5 rounded-xl text-xs font-mono font-bold transition-all ${priorMode === 'empirical' ? 'bg-orange-500 text-white shadow-sm' : 'text-slate-600 hover:text-slate-900'}`, children: "Empirical Prior" }), _jsx("button", { onClick: () => setPriorMode('uniform'), className: `px-3 py-1.5 rounded-xl text-xs font-mono font-bold transition-all ${priorMode === 'uniform' ? 'bg-orange-500 text-white shadow-sm' : 'text-slate-600 hover:text-slate-900'}`, children: "Uniform Jeffrey's" })] })] }), _jsxs("div", { className: "mt-6 p-5 rounded-2xl bg-slate-50 border border-slate-100 grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3 items-end", children: [_jsxs("div", { children: [_jsx("label", { className: "text-[11px] font-mono font-bold text-slate-500 block mb-1", children: "Target Source" }), _jsx("select", { value: simSource, onChange: (e) => setSimSource(e.target.value), className: "w-full bg-white border border-slate-200 rounded-xl px-3 py-2 text-xs text-slate-900 font-mono font-bold focus:outline-none focus:border-orange-500", children: sourceList.map((s) => (_jsx("option", { value: s, children: s }, s))) })] }), _jsxs("div", { children: [_jsx("label", { className: "text-[11px] font-mono font-bold text-slate-500 block mb-1", children: "Simulated Threat" }), _jsx("select", { value: simAttack, onChange: (e) => setSimAttack(e.target.value), className: "w-full bg-white border border-slate-200 rounded-xl px-3 py-2 text-xs text-slate-900 font-mono font-bold focus:outline-none focus:border-orange-500", children: attackList.map((a) => (_jsx("option", { value: a, children: a }, a))) })] }), _jsxs("div", { children: [_jsx("label", { className: "text-[11px] font-mono font-bold text-slate-500 block mb-1", children: "Significance (0\u20135)" }), _jsx("select", { value: simSig, onChange: (e) => setSimSig(Number(e.target.value)), className: "w-full bg-white border border-slate-200 rounded-xl px-3 py-2 text-xs text-slate-900 font-mono font-bold focus:outline-none focus:border-orange-500", children: [1, 2, 3, 4, 5].map((lvl) => (_jsxs("option", { value: lvl, children: ["Level ", lvl] }, lvl))) })] }), _jsxs("div", { className: "flex flex-wrap gap-2", children: [_jsxs("button", { onClick: addSimulatedObservation, className: "flex-1 py-2.5 px-3 rounded-xl bg-slate-900 hover:bg-slate-800 text-white font-bold text-xs flex items-center justify-center space-x-1 transition-colors cursor-pointer whitespace-nowrap", children: [_jsx(Plus, { className: "w-3.5 h-3.5" }), _jsx("span", { children: "Add Event" })] }), _jsxs("button", { onClick: handleSimulateUpdate, disabled: simulating, className: "flex-1 py-2.5 px-3.5 rounded-xl bg-orange-500 hover:bg-orange-600 text-white font-bold text-xs flex items-center justify-center space-x-1 shadow-orange-glow transition-all cursor-pointer whitespace-nowrap", children: [_jsx(Play, { className: "w-3.5 h-3.5" }), _jsx("span", { children: "Update Belief" })] })] })] }), simulatedArticles.length > 0 && (_jsxs("div", { className: "mt-3 flex items-center justify-between text-xs text-slate-600 font-mono bg-orange-50/60 px-4 py-2.5 rounded-xl border border-orange-200", children: [_jsxs("span", { children: ["Queued Simulated Observations: ", _jsx("strong", { className: "text-orange-600", children: simulatedArticles.length })] }), _jsx("button", { onClick: clearSimulations, className: "text-rose-600 hover:underline text-[11px] font-bold", children: "Clear Queue" })] }))] }), _jsxs("div", { className: "bg-white border border-slate-100 rounded-3xl p-6 sm:p-8 shadow-clean", children: [_jsxs("h3", { className: "text-sm font-bold text-slate-900 mb-4 flex items-center justify-between", children: [_jsx("span", { className: "font-mono", children: "Conditional Posterior Probabilities P(Attack | Source)" }), _jsx("span", { className: "text-xs text-slate-400 font-mono", children: "Dirichlet-Multinomial Conjugate Update" })] }), _jsx("div", { className: "grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4", children: sourceList.map((src) => {
                            const posteriors = bayesianData.source_conditional_posteriors[src] || {};
                            const highSigProb = bayesianData.high_significance_posteriors[src] || 0.0;
                            const topAttack = Object.keys(posteriors).reduce((a, b) => (posteriors[a] > posteriors[b] ? a : b), 'Ransomware');
                            return (_jsx("div", { className: "p-5 rounded-2xl bg-slate-50 border border-slate-100 flex flex-col justify-between min-w-0", children: _jsxs("div", { className: "min-w-0", children: [_jsxs("div", { className: "flex flex-wrap items-center justify-between gap-2 mb-2", children: [_jsx("span", { className: "font-extrabold text-sm text-slate-900 font-mono min-w-0 truncate", children: src }), _jsxs("span", { className: "text-[10px] font-mono font-bold px-2.5 py-0.5 rounded-full bg-rose-50 text-rose-700 border border-rose-200 shrink-0", children: ["P(Sig\u22654): ", (highSigProb * 100).toFixed(0), "%"] })] }), _jsxs("p", { className: "text-xs text-slate-500 mb-3", children: ["Top Posterior Bias: ", _jsx("strong", { className: "text-slate-800 font-mono", children: topAttack }), " (", (posteriors[topAttack] * 100).toFixed(1), "%)"] }), _jsx("div", { className: "space-y-1.5", children: ['Ransomware', 'Supply Chain', 'Zero-Day', 'APT'].map((att) => {
                                                const prob = posteriors[att] || 0.0;
                                                return (_jsxs("div", { className: "text-xs font-mono flex items-center", children: [_jsx("span", { className: "w-24 text-slate-600 truncate", children: att }), _jsx("div", { className: "flex-1 mx-2 bg-slate-200 rounded-full h-2 overflow-hidden flex", children: _jsx("div", { className: "bg-orange-500 h-full rounded-full transition-all duration-500", style: { width: `${prob * 100}%` } }) }), _jsxs("span", { className: "w-12 text-right text-slate-800 font-bold", children: [(prob * 100).toFixed(1), "%"] })] }, att));
                                            }) })] }) }, src));
                        }) })] })] }));
};
