import React, { useState, useEffect } from 'react';
import { Globe2, Languages, AlertCircle, ArrowRight, ShieldCheck, ExternalLink } from 'lucide-react';
import { api } from '../services/api';
import { RegionalNarrativeGapIncident } from '../types/bias';

export const RegionalNarrativeGap: React.FC = () => {
  const [incidents, setIncidents] = useState<RegionalNarrativeGapIncident[]>([]);
  const [loading, setLoading] = useState(true);
  const [selectedIncident, setSelectedIncident] = useState<RegionalNarrativeGapIncident | null>(null);

  useEffect(() => {
    async function loadData() {
      try {
        const data = await api.getRegionalGaps();
        setIncidents(data);
        if (data.length > 0) {
          setSelectedIncident(data[0]);
        }
      } catch (err) {
        console.error('Error loading regional gaps:', err);
      } finally {
        setLoading(false);
      }
    }
    loadData();
  }, []);

  if (loading || !selectedIncident) {
    return (
      <div className="bg-white rounded-3xl p-8 border border-slate-100 shadow-clean flex items-center justify-center space-x-3">
        <div className="w-5 h-5 border-2 border-orange-500 border-t-transparent rounded-full animate-spin"></div>
        <span className="text-sm font-medium text-slate-500">Loading Multi-Language & Regional Telemetry...</span>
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
              <Languages className="w-3.5 h-3.5 text-orange-600" />
              <span>Cross-Lingual Geopolitical Intelligence</span>
            </div>
            <h2 className="text-2xl font-extrabold text-slate-900 tracking-tight">
              Multi-Language & Regional Narrative Gap Analyzer
            </h2>
            <p className="text-sm text-slate-500 mt-1 max-w-2xl">
              Compare Western media reporting against local and regional non-English coverage (Chinese, Russian, Spanish, German). Exposes deep geopolitical attribution gaps, technical discrepancies, and narrative framing skews.
            </p>
          </div>

          <div className="flex items-center space-x-2">
            <span className="text-xs font-mono text-slate-500 font-bold">Select Incident:</span>
            <select
              value={selectedIncident.incident_id}
              onChange={(e) => {
                const found = incidents.find(i => i.incident_id === e.target.value);
                if (found) setSelectedIncident(found);
              }}
              className="bg-slate-50 border border-slate-200 rounded-xl px-3 py-2 text-xs font-bold font-mono text-slate-800 focus:outline-none focus:border-orange-500"
            >
              {incidents.map((inc) => (
                <option key={inc.incident_id} value={inc.incident_id}>
                  {inc.title}
                </option>
              ))}
            </select>
          </div>
        </div>

        {/* Selected Incident Overview */}
        <div className="mt-6 pt-6 border-t border-slate-100 grid grid-cols-1 sm:grid-cols-4 gap-3 font-mono">
          <div className="p-3 bg-slate-50 rounded-2xl border border-slate-100">
            <span className="text-[10px] text-slate-400 block uppercase">Narrative Gap Score</span>
            <span className="text-xl font-extrabold text-orange-600 mt-0.5 block">
              {selectedIncident.narrative_gap_score} <span className="text-xs text-slate-400">/ 100</span>
            </span>
            <span className="text-[10px] text-rose-500 font-bold block mt-0.5">High Asymmetry</span>
          </div>

          <div className="p-3 bg-slate-50 rounded-2xl border border-slate-100">
            <span className="text-[10px] text-slate-400 block uppercase">Threat Actor</span>
            <span className="text-sm font-bold text-slate-900 mt-0.5 block truncate">
              {selectedIncident.threat_actor}
            </span>
            <span className="text-[10px] text-slate-500 block mt-0.5">{selectedIncident.date}</span>
          </div>

          <div className="p-3 bg-slate-50 rounded-2xl border border-slate-100 sm:col-span-2">
            <span className="text-[10px] text-slate-400 block uppercase">Core Discrepancy</span>
            <p className="text-xs text-slate-700 font-sans mt-0.5 leading-relaxed">
              {selectedIncident.key_discrepancy}
            </p>
          </div>
        </div>
      </div>

      {/* Side-by-Side Narrative Comparison Cards */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Western Anglo-American Coverage */}
        <div className="bg-white border-2 border-slate-100 rounded-3xl p-6 shadow-clean hover:shadow-card transition-all flex flex-col justify-between">
          <div>
            <div className="flex items-center justify-between mb-3">
              <span className="inline-flex items-center space-x-1.5 px-3 py-1 rounded-full bg-blue-50 text-blue-700 text-xs font-bold font-mono">
                <Globe2 className="w-3.5 h-3.5" />
                <span>Western Global Wire Perspective</span>
              </span>
              <span className="text-xs font-mono font-bold text-slate-400 uppercase">
                Lang: {selectedIncident.western_coverage.language.toUpperCase()}
              </span>
            </div>

            <h4 className="text-lg font-bold text-slate-900 leading-snug mb-3 font-sans">
              "{selectedIncident.western_coverage.headline}"
            </h4>

            <div className="space-y-2 text-xs mb-4">
              <div className="p-3 rounded-2xl bg-slate-50 border border-slate-100">
                <span className="text-slate-400 block font-mono text-[10px] uppercase">Reporting Source</span>
                <span className="font-bold text-slate-900 font-mono text-sm">
                  {selectedIncident.western_coverage.outlet}
                </span>
              </div>

              <div className="p-3 rounded-2xl bg-slate-50 border border-slate-100">
                <span className="text-slate-400 block font-mono text-[10px] uppercase">Narrative Angle & Framing</span>
                <span className="font-semibold text-rose-600 block mt-0.5">
                  {selectedIncident.western_coverage.framing}
                </span>
                <p className="text-slate-600 mt-1 leading-relaxed">
                  {selectedIncident.western_coverage.key_angle}
                </p>
              </div>
            </div>
          </div>

          <div className="grid grid-cols-2 gap-2 pt-3 border-t border-slate-100 font-mono text-center">
            <div className="p-2 bg-rose-50 rounded-xl text-rose-700">
              <span className="text-[10px] block">Alarmist Hype</span>
              <span className="text-base font-bold">{selectedIncident.western_coverage.alarmist_score}</span>
            </div>
            <div className="p-2 bg-slate-100 rounded-xl text-slate-700">
              <span className="text-[10px] block">Tech Detail</span>
              <span className="text-base font-bold">{selectedIncident.western_coverage.technical_score}</span>
            </div>
          </div>
        </div>

        {/* Regional / Non-English Coverage */}
        <div className="bg-white border-2 border-orange-100 rounded-3xl p-6 shadow-clean hover:shadow-orange-glow transition-all flex flex-col justify-between">
          <div>
            <div className="flex items-center justify-between mb-3">
              <span className="inline-flex items-center space-x-1.5 px-3 py-1 rounded-full bg-orange-50 text-orange-700 text-xs font-bold font-mono">
                <Languages className="w-3.5 h-3.5" />
                <span>Regional / Local Native Perspective</span>
              </span>
              <span className="text-xs font-mono font-bold text-orange-600 uppercase">
                Lang: {selectedIncident.regional_coverage.language.toUpperCase()} ({selectedIncident.regional_coverage.region})
              </span>
            </div>

            <div className="mb-3">
              <p className="text-base font-bold text-slate-800 italic leading-snug mb-1">
                "{selectedIncident.regional_coverage.headline}"
              </p>
              {selectedIncident.regional_coverage.translated_headline && (
                <p className="text-xs text-orange-700 font-semibold font-sans">
                  Translated: "{selectedIncident.regional_coverage.translated_headline}"
                </p>
              )}
            </div>

            <div className="space-y-2 text-xs mb-4">
              <div className="p-3 rounded-2xl bg-orange-50/50 border border-orange-100">
                <span className="text-slate-400 block font-mono text-[10px] uppercase">Regional Outlet</span>
                <span className="font-bold text-slate-900 font-mono text-sm">
                  {selectedIncident.regional_coverage.outlet}
                </span>
              </div>

              <div className="p-3 rounded-2xl bg-orange-50/50 border border-orange-100">
                <span className="text-slate-400 block font-mono text-[10px] uppercase">Regional Framing Angle</span>
                <span className="font-semibold text-emerald-700 block mt-0.5">
                  {selectedIncident.regional_coverage.framing}
                </span>
                <p className="text-slate-600 mt-1 leading-relaxed">
                  {selectedIncident.regional_coverage.key_angle}
                </p>
              </div>
            </div>
          </div>

          <div className="grid grid-cols-2 gap-2 pt-3 border-t border-slate-100 font-mono text-center">
            <div className="p-2 bg-slate-100 rounded-xl text-slate-700">
              <span className="text-[10px] block">Alarmist Hype</span>
              <span className="text-base font-bold">{selectedIncident.regional_coverage.alarmist_score}</span>
            </div>
            <div className="p-2 bg-emerald-50 rounded-xl text-emerald-700">
              <span className="text-[10px] block">Tech Detail</span>
              <span className="text-base font-bold">{selectedIncident.regional_coverage.technical_score}</span>
            </div>
          </div>
        </div>
      </div>

      {/* Dynamic Non-English Submission & Zero-Shot Translator Tool */}
      <DynamicMultilingualInputPanel />
    </div>
  );
};

const DynamicMultilingualInputPanel: React.FC = () => {
  const [inputText, setInputText] = useState(
    '美情报机构炒作中国网络攻击是捞取国防预算的惯用伎俩，相关指控缺乏实质性技术证据与日志追溯。'
  );
  const [analyzing, setAnalyzing] = useState(false);
  const [result, setResult] = useState<any>(null);

  const handleAnalyze = async () => {
    if (!inputText.trim()) return;
    setAnalyzing(true);
    try {
      const res = await api.analyzeMultilingual(inputText);
      setResult(res);
    } catch (e) {
      console.error(e);
    } finally {
      setAnalyzing(false);
    }
  };

  return (
    <div className="bg-white border border-slate-200/90 rounded-3xl p-6 sm:p-8 shadow-sm space-y-5">
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-2 pb-3 border-b border-slate-100">
        <div>
          <span className="inline-flex items-center space-x-1.5 px-3 py-1 rounded-md bg-orange-50 text-orange-700 font-mono text-xs font-bold mb-1">
            <Globe2 className="w-3.5 h-3.5" />
            <span>DYNAMIC NON-ENGLISH INGESTION PIPELINE</span>
          </span>
          <h3 className="text-lg font-extrabold text-slate-900">
            Submit Custom Foreign News Text or URL (Chinese, Russian, Spanish, Hindi, Telugu, German)
          </h3>
          <p className="text-xs text-slate-500">
            Automatically detects foreign language scripts, translates to English, and calculates framing discrepancy relative to Western baseline reporting.
          </p>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="space-y-3">
          <textarea
            rows={4}
            value={inputText}
            onChange={(e) => setInputText(e.target.value)}
            className="w-full px-3.5 py-2.5 rounded-xl border border-slate-200 text-xs text-slate-800 font-sans focus:outline-none focus:ring-2 focus:ring-orange-500"
            placeholder="Paste foreign language text or URL..."
          />
          <div className="flex gap-2">
            <button
              onClick={() =>
                setInputText('Сбои в работе энергосетей вызваны износом оборудования, а не кибератакой.')
              }
              className="px-2.5 py-1 rounded-lg bg-slate-100 hover:bg-slate-200 text-[11px] font-mono font-bold text-slate-700 cursor-pointer"
            >
              Russian Sample
            </button>
            <button
              onClick={() =>
                setInputText('Ataque cibernético afecta a sistemas de petróleo pero no interrumpe el suministro.')
              }
              className="px-2.5 py-1 rounded-lg bg-slate-100 hover:bg-slate-200 text-[11px] font-mono font-bold text-slate-700 cursor-pointer"
            >
              Spanish Sample
            </button>
          </div>
          <button
            onClick={handleAnalyze}
            disabled={analyzing}
            className="w-full py-2.5 rounded-xl bg-orange-500 hover:bg-orange-600 disabled:opacity-50 text-white font-bold text-xs shadow-sm flex items-center justify-center space-x-2 transition-all cursor-pointer"
          >
            {analyzing ? 'Translating & Quantifying Discrepancy...' : 'Run Dynamic Cross-Lingual Analysis'}
          </button>
        </div>

        <div className="bg-slate-50 p-4 rounded-xl border border-slate-200 text-xs">
          {result ? (
            <div className="space-y-3">
              <div className="flex items-center justify-between">
                <span className="font-mono font-bold px-2 py-0.5 rounded bg-orange-100 text-orange-800 text-[11px]">
                  Detected: {result.language_name} ({result.detected_language.toUpperCase()})
                </span>
                <span className="font-mono text-slate-500 text-[11px]">
                  Western Baseline Gap: <strong>{result.western_baseline_gap_score} pts</strong>
                </span>
              </div>
              <div className="p-2.5 bg-white rounded border border-slate-200 font-sans text-slate-700">
                <strong className="block text-[11px] font-mono text-slate-400 mb-0.5">English Translation:</strong>
                {result.translated_english_text}
              </div>
              <div className="grid grid-cols-2 gap-2 font-mono text-[11px]">
                <div className="p-2 bg-white rounded border border-slate-200">
                  <span className="text-slate-400 block">Classified Attack</span>
                  <span className="font-bold text-slate-800">{result.extracted_attack_type}</span>
                </div>
                <div className="p-2 bg-white rounded border border-slate-200">
                  <span className="text-slate-400 block">Regional Framing</span>
                  <span className="font-bold text-emerald-700">{result.regional_framing}</span>
                </div>
              </div>
              <p className="text-[11px] font-mono text-slate-600 bg-amber-50/60 p-2 rounded border border-amber-200/50">
                {result.framing_discrepancy_explanation}
              </p>
            </div>
          ) : (
            <div className="h-full flex items-center justify-center text-center text-slate-400 py-8">
              Submit non-English cyber telemetry to view instant script identification, translation, and framing gap metrics.
            </div>
          )}
        </div>
      </div>
    </div>
  );
};
