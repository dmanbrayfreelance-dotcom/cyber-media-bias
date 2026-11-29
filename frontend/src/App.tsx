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
import { Shield, Database, ExternalLink, ArrowRight } from 'lucide-react';

export const App: React.FC = () => {
  const [activeTab, setActiveTab] = useState<string>('dashboard');
  const [health, setHealth] = useState<any>(null);

  useEffect(() => {
    async function checkHealth() {
      try {
        const data = await api.getHealth();
        setHealth(data);
      } catch (e) {
        console.warn('Backend connection note:', e);
      }
    }
    checkHealth();
  }, []);

  return (
    <div className="min-h-screen bg-[#FAFAFA] text-slate-900 flex flex-col font-sans selection:bg-orange-500 selection:text-white bg-dot-pattern">
      {/* Top Navigation Bar */}
      <Navbar
        activeTab={activeTab}
        setActiveTab={setActiveTab}
        dbMode={health?.database_mode || 'Atlas / Seed Store'}
        totalArticles={health?.total_articles || 141}
      />

      {/* Main Content Area */}
      <main className="flex-1 max-w-7xl w-full mx-auto px-4 sm:px-6 lg:px-8 py-8 sm:py-10">
        {activeTab === 'dashboard' && <DashboardPage onNavigate={setActiveTab} />}
        {activeTab === 'credibility' && <CredibilityMatrix />}
        {activeTab === 'analyzer' && <LiveAnalyzerPage />}
        {activeTab === 'convergence' && <StoryConvergenceView />}
        {activeTab === 'regional' && <RegionalNarrativeGap />}
        {activeTab === 'bayesian' && <BayesianPriorSimulator />}
        {activeTab === 'rewrite' && <NeutralRewriteAssistant />}
        {activeTab === 'echo' && <EchoChamberView />}
        {activeTab === 'alerts' && <BiasAlertsAndHarvester />}
        {activeTab === 'audit' && <ExecutiveAuditBrief />}
        {activeTab === 'methodology' && <MethodologyPage />}
      </main>

      {/* Modern Cambased-Style Footer */}
      <footer className="border-t border-slate-200/80 bg-white py-10 mt-16 text-xs text-slate-500">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex flex-col md:flex-row items-center justify-between gap-6 pb-6 border-b border-slate-100">
            <div className="flex items-center space-x-3">
              <div className="w-8 h-8 rounded-xl bg-orange-500 flex items-center justify-center text-white font-bold shadow-sm">
                <Shield className="w-4 h-4" />
              </div>
              <div>
                <span className="font-extrabold text-slate-900 text-sm">CyberBiasLens Pro</span>
                <p className="text-[11px] text-slate-400">
                  Computational media bias quantification & empirical threat intelligence de-biasing
                </p>
              </div>
            </div>

            <div className="flex flex-wrap items-center gap-2 font-mono text-[11px]">
              <span className="px-3 py-1 rounded-full bg-slate-100 text-slate-700 font-bold">
                FastAPI 0.115+
              </span>
              <span className="px-3 py-1 rounded-full bg-slate-100 text-slate-700 font-bold">
                React 18 + TS
              </span>
              <span className="px-3 py-1 rounded-full bg-orange-50 text-orange-700 border border-orange-200 font-bold">
                MongoDB Atlas 8.0
              </span>
            </div>
          </div>

          <div className="pt-6 flex flex-col sm:flex-row items-center justify-between text-[11px] text-slate-400 gap-2">
            <span>© 2026 CyberBiasLens Pro Intelligence Platform</span>
            <span>Empirical Media Bias Quantification & De-Biasing Engine</span>
          </div>
        </div>
      </footer>
    </div>
  );
};

export default App;
