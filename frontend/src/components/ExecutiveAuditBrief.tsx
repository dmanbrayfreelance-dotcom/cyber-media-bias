import React, { useState, useEffect } from 'react';
import { FileText, Copy, Check, Download, ShieldCheck, Sparkles, AlertCircle } from 'lucide-react';
import { api } from '../services/api';
import { AuditBriefResponse } from '../types/bias';

export const ExecutiveAuditBrief: React.FC = () => {
  const [brief, setBrief] = useState<AuditBriefResponse | null>(null);
  const [loading, setLoading] = useState<boolean>(true);
  const [copied, setCopied] = useState<boolean>(false);

  useEffect(() => {
    async function loadBrief() {
      try {
        const data = await api.getAuditBrief();
        setBrief(data);
      } catch (err) {
        console.error('Failed to load audit brief:', err);
      } finally {
        setLoading(false);
      }
    }
    loadBrief();
  }, []);

  const handleCopy = () => {
    if (brief) {
      navigator.clipboard.writeText(brief.markdown_content);
      setCopied(true);
      setTimeout(() => setCopied(false), 2000);
    }
  };

  if (loading || !brief) {
    return (
      <div className="bg-white rounded-3xl p-8 border border-slate-100 shadow-clean flex items-center justify-center space-x-3">
        <div className="w-5 h-5 border-2 border-orange-500 border-t-transparent rounded-full animate-spin"></div>
        <span className="text-sm font-medium text-slate-500">Synthesizing Automated Executive Media Bias Audit...</span>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {/* Header Banner */}
      <div className="bg-white border border-slate-100 rounded-3xl p-6 sm:p-8 shadow-clean">
        <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
          <div>
            <div className="inline-flex items-center space-x-2 px-3 py-1 rounded-full bg-orange-50 border border-orange-200 text-orange-700 text-xs font-bold font-mono uppercase tracking-wider mb-2">
              <FileText className="w-3.5 h-3.5 text-orange-600" />
              <span>Automated Intelligence Documentation</span>
            </div>
            <h2 className="text-2xl font-extrabold text-slate-900 tracking-tight">
              Executive Media Bias Audit Brief Generator
            </h2>
            <p className="text-sm text-slate-500 mt-1 max-w-2xl">
              Generates a structured, mathematically validated executive intelligence briefing ready for CISO briefings, compliance audits, and security operations center (SOC) triage guidance.
            </p>
          </div>

          {/* Action Export Buttons */}
          <div className="flex flex-wrap items-center gap-2">
            <button
              onClick={handleCopy}
              className="flex items-center space-x-1.5 px-4 py-2.5 rounded-full bg-slate-900 hover:bg-slate-800 text-white text-xs font-bold font-mono transition-all shadow-sm"
            >
              {copied ? <Check className="w-4 h-4 text-emerald-400" /> : <Copy className="w-4 h-4" />}
              <span>{copied ? 'Copied to Clipboard!' : 'Copy Markdown'}</span>
            </button>

            <a
              href={api.getAuditBriefMarkdownUrl()}
              download
              className="flex items-center space-x-1.5 px-4 py-2.5 rounded-full bg-orange-500 hover:bg-orange-600 text-white text-xs font-bold font-mono transition-all shadow-orange-glow"
            >
              <Download className="w-4 h-4" />
              <span>Export .MD Brief</span>
            </a>

            <a
              href={api.getExportCsvUrl()}
              download
              className="flex items-center space-x-1 px-3 py-2.5 rounded-full bg-slate-100 hover:bg-slate-200 text-slate-700 text-xs font-bold font-mono transition-all"
            >
              <Download className="w-3.5 h-3.5 text-slate-500" />
              <span>CSV</span>
            </a>

            <a
              href={api.getExportJsonUrl()}
              download
              className="flex items-center space-x-1 px-3 py-2.5 rounded-full bg-slate-100 hover:bg-slate-200 text-slate-700 text-xs font-bold font-mono transition-all"
            >
              <Download className="w-3.5 h-3.5 text-slate-500" />
              <span>JSON</span>
            </a>
          </div>
        </div>

        {/* Audit Metrics Summary */}
        <div className="mt-6 pt-6 border-t border-slate-100 grid grid-cols-2 sm:grid-cols-4 gap-3 font-mono">
          <div className="p-3 bg-slate-50 rounded-2xl border border-slate-100">
            <span className="text-[10px] text-slate-400 block uppercase">Articles Evaluated</span>
            <span className="text-xl font-bold text-slate-900 mt-0.5 block">
              {brief.key_metrics.total_articles} Reports
            </span>
          </div>

          <div className="p-3 bg-slate-50 rounded-2xl border border-slate-100">
            <span className="text-[10px] text-slate-400 block uppercase">Alarmist Hype Rate</span>
            <span className="text-xl font-bold text-rose-600 mt-0.5 block">
              {brief.key_metrics.alarmist_pct}%
            </span>
          </div>

          <div className="p-3 bg-slate-50 rounded-2xl border border-slate-100">
            <span className="text-[10px] text-slate-400 block uppercase">Actionable Tech Depth</span>
            <span className="text-xl font-bold text-emerald-600 mt-0.5 block">
              {brief.key_metrics.technical_pct}%
            </span>
          </div>

          <div className="p-3 bg-slate-50 rounded-2xl border border-slate-100">
            <span className="text-[10px] text-slate-400 block uppercase">Top Entropy Source</span>
            <span className="text-base font-bold text-orange-600 mt-0.5 block truncate">
              {brief.key_metrics.highest_entropy_source}
            </span>
          </div>
        </div>
      </div>

      {/* Rendered Markdown Brief View */}
      <div className="bg-white border border-slate-100 rounded-3xl p-6 sm:p-8 shadow-clean">
        <div className="flex items-center justify-between mb-4 pb-3 border-b border-slate-100">
          <span className="font-mono text-xs font-bold text-slate-400 uppercase tracking-wider">
            Document Preview: {brief.brief_id}.md
          </span>
          <span className="text-xs font-mono text-slate-400">{brief.generated_at}</span>
        </div>

        <div className="bg-slate-50 border border-slate-200 rounded-2xl p-6 overflow-x-auto text-xs font-mono text-slate-800 leading-relaxed whitespace-pre-wrap selection:bg-orange-500 selection:text-white">
          {brief.markdown_content}
        </div>
      </div>
    </div>
  );
};
