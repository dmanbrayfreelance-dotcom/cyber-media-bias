import React from 'react';
import { Shield, Activity, BarChart3, Sliders, BookOpen, Layers, Target, Languages, FileText, Sparkles, Radio, Bell } from 'lucide-react';
import { api } from '../services/api';

export const Navbar = ({ activeTab, setActiveTab, dbMode = 'Local Processed Corpus', totalArticles = 0 }) => {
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
        <header className="border-b border-slate-200/80 bg-white/95 backdrop-blur-md sticky top-0 z-50 shadow-sm w-full">
            <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
                <div className="flex items-center justify-between gap-3 py-3">
                    <div
                        className="flex items-center space-x-3 cursor-pointer min-w-0"
                        onClick={() => setActiveTab('dashboard')}
                    >
                        <div className="w-10 h-10 sm:w-11 sm:h-11 shrink-0 rounded-2xl bg-gradient-to-tr from-orange-600 to-amber-400 p-0.5 flex items-center justify-center shadow-lg shadow-orange-500/20">
                            <div className="w-full h-full bg-white rounded-[14px] flex items-center justify-center">
                                <Shield className="w-5 h-5 sm:w-6 sm:h-6 text-orange-500" />
                            </div>
                        </div>
                        <div className="min-w-0">
                            <div className="flex items-center space-x-2">
                                <span className="text-lg sm:text-xl font-extrabold tracking-tight text-slate-900 font-sans truncate">
                                    Cyber<span className="text-orange-500">Bias</span>Lens
                                </span>
                                <span className="text-[10px] uppercase font-extrabold px-2 py-0.5 rounded-full bg-orange-100 text-orange-700 font-mono border border-orange-200 shrink-0">
                                    PRO
                                </span>
                            </div>
                            <p className="text-[11px] font-medium text-slate-400 hidden sm:block truncate">
                                Computational Media Bias Quantification &amp; Intel De-Biasing
                            </p>
                        </div>
                    </div>

                    <div className="flex items-center space-x-2 shrink-0">
                        <div
                            className="hidden sm:flex items-center space-x-2 px-3 py-1.5 rounded-full bg-orange-50 border border-orange-200 text-xs font-mono font-bold text-orange-800 whitespace-nowrap"
                            title={dbMode}
                        >
                            <span className="inline-block w-2 h-2 rounded-full bg-orange-500 animate-pulse" />
                            <span>{totalArticles > 0 ? `${totalArticles.toLocaleString()} Events` : 'Loading...'}</span>
                        </div>
                        <div className="flex items-center space-x-1.5">
                            <a
                                href={api.getExportCsvUrl()}
                                download
                                className="px-2.5 sm:px-3 py-1.5 rounded-full bg-slate-100 hover:bg-slate-200 text-slate-700 text-xs font-bold font-mono transition-colors whitespace-nowrap"
                                title="Export Cleaned Dataset as CSV"
                            >
                                CSV
                            </a>
                            <a
                                href={api.getExportJsonUrl()}
                                download
                                className="px-2.5 sm:px-3 py-1.5 rounded-full bg-orange-500 hover:bg-orange-600 text-white text-xs font-bold font-mono shadow-sm transition-colors whitespace-nowrap"
                                title="Export Audit Report as JSON"
                            >
                                JSON
                            </a>
                        </div>
                    </div>
                </div>

                <div className="border-t border-slate-100 py-2">
                    <nav
                        aria-label="Primary navigation"
                        className="flex items-center gap-0.5 sm:gap-1 overflow-x-auto sm:overflow-visible sm:flex-wrap xl:justify-between bg-slate-100/70 p-1 rounded-2xl border border-slate-200/60"
                    >
                        {tabs.map((tab) => {
                            const Icon = tab.icon;
                            const isActive = activeTab === tab.id;
                            return (
                                <button
                                    key={tab.id}
                                    onClick={() => setActiveTab(tab.id)}
                                    className={`flex items-center space-x-1 px-2 py-1.5 rounded-xl text-[11px] font-bold whitespace-nowrap shrink-0 transition-all ${
                                        isActive
                                            ? 'bg-white text-orange-600 shadow-sm'
                                            : 'text-slate-600 hover:text-slate-900 hover:bg-slate-200/40'
                                    }`}
                                >
                                    <Icon className="w-3.5 h-3.5 shrink-0" />
                                    <span>{tab.label}</span>
                                </button>
                            );
                        })}
                    </nav>
                </div>
            </div>
        </header>
    );
};
