import React, { useState } from 'react';
import { Sparkles, ArrowRight, CheckCircle2, ShieldCheck, AlertCircle, RefreshCw, FileText, Zap } from 'lucide-react';
import { api } from '../services/api';
import { NeutralRewriteResponse } from '../types/bias';

export const NeutralRewriteAssistant: React.FC = () => {
  const [headline, setHeadline] = useState(
    'Catastrophic Bloodbath: Terrifying Ransomware Cripples Major Hospital Network in Shocking Midnight Attack'
  );
  const [content, setContent] = useState(
    'The devastating hack paralyzed critical healthcare operations across the state, causing utter pandemonium and pushing clinicians to the brink of collapse while zero-day vulnerabilities remain unmitigated.'
  );
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState<NeutralRewriteResponse | null>(null);

  const handleRewrite = async () => {
    if (!headline.trim() || !content.trim()) return;
    setLoading(true);
    try {
      const data = await api.rewriteNeutral(headline, content);
      setResult(data);
    } catch (e) {
      console.error(e);
    } finally {
      setLoading(false);
    }
  };

  const loadPreset = (presetHeadline: string, presetContent: string) => {
    setHeadline(presetHeadline);
    setContent(presetContent);
    setResult(null);
  };

  return (
    <div className="bg-white border border-slate-200/90 rounded-2xl p-6 sm:p-8 shadow-sm space-y-6">
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-3 pb-4 border-b border-slate-100">
        <div>
          <div className="inline-flex items-center space-x-1.5 px-3 py-1 rounded-md bg-orange-50 border border-orange-200 text-orange-700 font-mono text-xs font-bold mb-2">
            <Sparkles className="w-3.5 h-3.5 text-orange-600" />
            <span>AI DE-BIASING & OBJECTIVITY REWRITER</span>
          </div>
          <h2 className="text-xl sm:text-2xl font-extrabold text-slate-900 tracking-tight">
            Neutral Fact-Focused Technical Rewriter
          </h2>
          <p className="text-xs text-slate-500 mt-1 max-w-2xl">
            Strips hyperbolic alarmism, catastrophic adjectives, and speculative framing. Transforms clickbait articles into objective, CVE-anchored technical briefs for SOC analysts and CISO executives.
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-2">
          <span className="text-xs text-slate-400 font-mono">Sample Presets:</span>
          <button
            onClick={() =>
              loadPreset(
                'Deadly Zero-Day Apocalypse: Ruthless APT Group Unleashes Unstoppable Nightmare Exploit on Global Power Grid',
                'A shocking cyber assault has pushed energy networks into terrifying chaos, threatening unprecedented national blackouts.'
              )
            }
            className="px-2.5 py-1 rounded-lg bg-slate-100 hover:bg-slate-200 text-[11px] font-bold text-slate-700 cursor-pointer"
          >
            SCADA Hype
          </button>
          <button
            onClick={() =>
              loadPreset(
                'Massive Horrific Data Breach Leaves Millions Vulnerable in Devastating Bank Carnage',
                'Unprotected database dump exposes millions in an apocalyptic financial disaster with total bank failure looming.'
              )
            }
            className="px-2.5 py-1 rounded-lg bg-slate-100 hover:bg-slate-200 text-[11px] font-bold text-slate-700 cursor-pointer"
          >
            Bank Clickbait
          </button>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Left Column: Input Form */}
        <div className="space-y-4">
          <div>
            <label className="block text-xs font-bold text-slate-700 font-mono mb-1.5">
              Original Sensational Headline
            </label>
            <input
              type="text"
              value={headline}
              onChange={(e) => setHeadline(e.target.value)}
              className="w-full px-3.5 py-2.5 rounded-xl border border-slate-200 text-xs text-slate-800 focus:outline-none focus:ring-2 focus:ring-orange-500 font-medium"
              placeholder="Paste headline here..."
            />
          </div>

          <div>
            <label className="block text-xs font-bold text-slate-700 font-mono mb-1.5">
              Original Article Content / Excerpt
            </label>
            <textarea
              rows={4}
              value={content}
              onChange={(e) => setContent(e.target.value)}
              className="w-full px-3.5 py-2.5 rounded-xl border border-slate-200 text-xs text-slate-800 focus:outline-none focus:ring-2 focus:ring-orange-500 font-sans"
              placeholder="Paste raw text here..."
            />
          </div>

          <button
            onClick={handleRewrite}
            disabled={loading}
            className="w-full py-3 rounded-xl bg-orange-500 hover:bg-orange-600 disabled:opacity-50 text-white font-bold text-xs shadow-sm flex items-center justify-center space-x-2 transition-all cursor-pointer"
          >
            {loading ? (
              <RefreshCw className="w-4 h-4 animate-spin" />
            ) : (
              <>
                <Zap className="w-4 h-4" />
                <span>Generate Neutral Technical Summary</span>
              </>
            )}
          </button>
        </div>

        {/* Right Column: Neutral Output */}
        <div className="bg-slate-50 border border-slate-200/80 rounded-xl p-5 flex flex-col justify-between">
          {result ? (
            <div className="space-y-4">
              <div className="flex items-center justify-between">
                <span className="text-xs font-mono font-bold px-2.5 py-1 rounded-md bg-emerald-100 text-emerald-800 border border-emerald-200 flex items-center space-x-1.5">
                  <CheckCircle2 className="w-3.5 h-3.5" />
                  <span>Bias Reduced by {result.bias_reduction_pct}%</span>
                </span>
                <span className="text-[11px] text-slate-400 font-mono">
                  Alarmism: {result.before_alarmist_score} → {result.after_alarmist_score}
                </span>
              </div>

              <div>
                <span className="text-[11px] font-bold font-mono text-slate-500 uppercase block">Neutralized Headline:</span>
                <h4 className="text-sm font-extrabold text-slate-900 mt-1 leading-snug">
                  {result.neutralized_headline}
                </h4>
              </div>

              <div className="p-3.5 bg-white rounded-lg border border-slate-200 text-xs text-slate-700 leading-relaxed font-sans">
                <span className="text-[11px] font-bold font-mono text-emerald-700 block mb-1">Fact-Focused Technical Summary:</span>
                {result.neutralized_technical_summary}
              </div>

              {result.hype_words_removed.length > 0 && (
                <div>
                  <span className="text-[11px] font-bold font-mono text-rose-600 block mb-1">
                    Removed Alarmist Hype Words ({result.hype_words_removed.length}):
                  </span>
                  <div className="flex flex-wrap gap-1.5">
                    {result.hype_words_removed.map((w, i) => (
                      <span key={i} className="px-2 py-0.5 rounded bg-rose-50 border border-rose-200 text-rose-700 text-[10px] font-mono line-through">
                        {w}
                      </span>
                    ))}
                  </div>
                </div>
              )}

              <div className="text-[11px] text-slate-500 bg-amber-50/50 p-2.5 rounded-lg border border-amber-200/60 font-mono">
                {result.explanation}
              </div>
            </div>
          ) : (
            <div className="h-full flex flex-col items-center justify-center text-center py-10 space-y-3">
              <div className="w-10 h-10 rounded-full bg-slate-200/70 flex items-center justify-center text-slate-400">
                <FileText className="w-5 h-5" />
              </div>
              <p className="text-xs text-slate-500 max-w-xs">
                Submit an article or pick a preset to strip sensational hype words and generate a verified, factual technical summary.
              </p>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};
