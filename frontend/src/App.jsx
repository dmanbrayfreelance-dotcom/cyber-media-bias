import { jsx as _jsx, jsxs as _jsxs } from "react/jsx-runtime";
import React, { useState, useEffect } from 'react';
import { Navbar } from './components/Navbar';
import { DashboardPage } from './pages/DashboardPage';
import { LiveAnalyzerPage } from './pages/LiveAnalyzerPage';
import { StoryConvergenceView } from './components/StoryConvergenceView';
import { BayesianPriorSimulator } from './components/BayesianPriorSimulator';
import { CredibilityMatrix } from './components/CredibilityMatrix';
import { RegionalNarrativeGap } from './components/RegionalNarrativeGap';
import { ExecutiveAuditBrief } from './components/ExecutiveAuditBrief';
import { MethodologyPage } from './pages/MethodologyPage';
import { NeutralRewriteAssistant } from './components/NeutralRewriteAssistant';
import { EchoChamberView } from './components/EchoChamberView';
import { BiasAlertsAndHarvester } from './components/BiasAlertsAndHarvester';
import { api } from './services/api';
import { Shield } from 'lucide-react';
export const App = () => {
    const initialTab = (() => {
        try {
            return new URLSearchParams(window.location.search).get('tab') || 'dashboard';
        } catch {
            return 'dashboard';
        }
    })();
    const [activeTab, setActiveTab] = useState(initialTab);
    const [health, setHealth] = useState(null);
    useEffect(() => {
        async function checkHealth() {
            try {
                const data = await api.getHealth();
                setHealth(data);
            }
            catch (e) {
                console.warn('Backend connection note:', e);
            }
        }
        checkHealth();
    }, []);
    return (_jsxs("div", { className: "min-h-screen bg-[#FAFAFA] text-slate-900 flex flex-col font-sans selection:bg-orange-500 selection:text-white bg-dot-pattern", children: [_jsx(Navbar, { activeTab: activeTab, setActiveTab: setActiveTab, dbMode: health?.database_mode || 'Local Processed Corpus', totalArticles: health?.total_articles ?? 0 }), _jsxs("main", { className: "flex-1 max-w-7xl w-full mx-auto px-4 sm:px-6 lg:px-8 py-8 sm:py-10", children: [activeTab === 'dashboard' && _jsx(DashboardPage, { onNavigate: setActiveTab }), activeTab === 'credibility' && _jsx(CredibilityMatrix, {}), activeTab === 'analyzer' && _jsx(LiveAnalyzerPage, {}), activeTab === 'convergence' && _jsx(StoryConvergenceView, {}), activeTab === 'regional' && _jsx(RegionalNarrativeGap, {}), activeTab === 'bayesian' && _jsx(BayesianPriorSimulator, {}), activeTab === 'rewrite' && _jsx(NeutralRewriteAssistant, {}), activeTab === 'echo' && _jsx(EchoChamberView, {}), activeTab === 'alerts' && _jsx(BiasAlertsAndHarvester, {}), activeTab === 'audit' && _jsx(ExecutiveAuditBrief, {}), activeTab === 'methodology' && _jsx(MethodologyPage, {})] }), _jsx("footer", { className: "border-t border-slate-200/80 bg-white py-10 mt-16 text-xs text-slate-500", children: _jsxs("div", { className: "max-w-7xl mx-auto px-4 sm:px-6 lg:px-8", children: [_jsx("div", { className: "flex flex-col md:flex-row items-center justify-between gap-6 pb-6 border-b border-slate-100", children: _jsxs("div", { className: "flex items-center space-x-3", children: [_jsx("div", { className: "w-8 h-8 rounded-xl bg-orange-500 flex items-center justify-center text-white font-bold shadow-sm", children: _jsx(Shield, { className: "w-4 h-4" }) }), _jsxs("div", { children: [_jsx("span", { className: "font-extrabold text-slate-900 text-sm", children: "CyberBiasLens Pro" }), _jsx("p", { className: "text-[11px] text-slate-400", children: "Computational media bias quantification & empirical threat intelligence de-biasing" })] })] }) }), _jsxs("div", { className: "pt-6 flex flex-col sm:flex-row items-center justify-between text-[11px] text-slate-400 gap-2", children: [_jsx("span", { children: "\u00A9 2026 CyberBiasLens Pro Intelligence Platform" }), _jsx("span", { children: "Empirical Media Bias Quantification & De-Biasing Engine" })] })] }) })] }));
};
export default App;
