import React from 'react';
import { Shield, Activity, BarChart3, Sliders, BookOpen, Download, Database, Layers, Target, Languages, FileText, Sparkles, Radio, Bell } from 'lucide-react';
import { api } from '../services/api';

interface NavbarProps {
  activeTab: string;
  setActiveTab: (tab: string) => void;
  dbMode?: string;
  totalArticles?: number;
}

export const Navbar: React.FC<NavbarProps> = ({ activeTab, setActiveTab, dbMode = 'Atlas / Seed Store', totalArticles = 141 }) => {
  const tabs = [
    { id: 'dashboard', label: 'Dashboard', icon: BarChart3 },
    { id: 'credibility', label: 'Credibility', icon: Target },
    { id: 'analyzer', label: 'Analyzer', icon: Activity },
    { id: 'rewrite', label: 'Rewrite Assistant', icon: Sparkles },
    { id: 'convergence', label: 'Convergence', icon: Layers },
    { id: 'echo', label: 'Echo Chamber', icon: Radio },
    { id: 'alerts', label: 'Alerts & RSS', icon: Bell },
    { id: 'regional', label: 'Regional Gaps', icon: Languages },
    { id: 'bayesian', label: 'Bayesian', icon: Sliders },
    { id: 'audit', label: 'Audit Brief', icon: FileText },
    { id: 'methodology', label: 'Methodology', icon: BookOpen },
  ];

  return (
    <header className="border-b border-slate-200/80 bg-white/95 backdrop-blur-md sticky top-0 z-50 shadow-sm">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex items-center justify-between h-20">
          {/* Logo with Cambased-style Orange Hexagon */}
          <div className="flex items-center space-x-3 cursor-pointer" onClick={() => setActiveTab('dashboard')}>
            <div className="w-11 h-11 rounded-2xl bg-gradient-to-tr from-orange-600 to-amber-400 p-0.5 flex items-center justify-center shadow-lg shadow-orange-500/20">
              <div className="w-full h-full bg-white rounded-[14px] flex items-center justify-center">
                <Shield className="w-6 h-6 text-orange-500" />
              </div>
            </div>
            <div>
              <div className="flex items-center space-x-2">
                <span className="text-xl font-extrabold tracking-tight text-slate-900 font-sans">
                  Cyber<span className="text-orange-500">Bias</span>Lens
                </span>
                <span className="text-[10px] uppercase font-extrabold px-2 py-0.5 rounded-full bg-orange-100 text-orange-700 font-mono border border-orange-200">
                  PRO
                </span>
              </div>
              <p className="text-[11px] font-medium text-slate-400 hidden sm:block">
                Computational Media Bias Quantification & Intel De-Biasing
              </p>
            </div>
          </div>

          {/* Nav Tabs */}
          <nav className="hidden xl:flex space-x-1 bg-slate-100/70 p-1 rounded-full border border-slate-200/60">
            {tabs.map((tab) => {
              const Icon = tab.icon;
              const isActive = activeTab === tab.id;
              return (
                <button
                  key={tab.id}
                  onClick={() => setActiveTab(tab.id)}
                  className={`flex items-center space-x-1.5 px-3 py-1.5 rounded-full text-xs font-bold transition-all ${
                    isActive
                      ? 'bg-white text-orange-600 shadow-sm'
                      : 'text-slate-600 hover:text-slate-900 hover:bg-slate-200/40'
                  }`}
                >
                  <Icon className="w-3.5 h-3.5" />
                  <span>{tab.label}</span>
                </button>
              );
            })}
          </nav>

          {/* Right Status & Exports */}
          <div className="flex items-center space-x-2">
            <div className="hidden sm:flex items-center space-x-2 px-3 py-1.5 rounded-full bg-orange-50 border border-orange-200 text-xs font-mono font-bold text-orange-800">
              <span className="inline-block w-2 h-2 rounded-full bg-orange-500 animate-pulse"></span>
              <span>{totalArticles} Events</span>
            </div>

            <div className="flex items-center space-x-1.5">
              <a
                href={api.getExportCsvUrl()}
                download
                className="px-3 py-1.5 rounded-full bg-slate-100 hover:bg-slate-200 text-slate-700 text-xs font-bold font-mono transition-colors"
                title="Export Cleaned Dataset as CSV"
              >
                CSV
              </a>
              <a
                href={api.getExportJsonUrl()}
                download
                className="px-3 py-1.5 rounded-full bg-orange-500 hover:bg-orange-600 text-white text-xs font-bold font-mono shadow-sm transition-colors"
                title="Export Audit Report as JSON"
              >
                JSON
              </a>
            </div>
          </div>
        </div>

        {/* Mobile Navigation bar */}
        <div className="flex xl:hidden overflow-x-auto py-2 space-x-1 border-t border-slate-100">
          {tabs.map((tab) => {
            const Icon = tab.icon;
            const isActive = activeTab === tab.id;
            return (
              <button
                key={tab.id}
                onClick={() => setActiveTab(tab.id)}
                className={`flex items-center space-x-1.5 px-3 py-1 rounded-full text-xs font-bold whitespace-nowrap transition-all ${
                  isActive
                    ? 'bg-orange-500 text-white shadow-sm'
                    : 'text-slate-600 hover:bg-slate-100'
                }`}
              >
                <Icon className="w-3 h-3" />
                <span>{tab.label}</span>
              </button>
            );
          })}
        </div>
      </div>
    </header>
  );
};
