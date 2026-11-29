import React, { useState, useEffect } from 'react';
import { Bell, ShieldAlert, AlertTriangle, CheckCircle, Sliders, RefreshCw, Rss, ArrowDownToLine, Zap } from 'lucide-react';
import { api } from '../services/api';
import { ActiveBiasAlert, RSSFeedIngestResponse } from '../types/bias';

export const BiasAlertsAndHarvester: React.FC = () => {
  const [alerts, setAlerts] = useState<ActiveBiasAlert[]>([]);
  const [alarmistThreshold, setAlarmistThreshold] = useState(65);
  const [minEntropy, setMinEntropy] = useState(0.65);
  const [loadingAlerts, setLoadingAlerts] = useState(false);

  // RSS Harvester state
  const [rssUrl, setRssUrl] = useState('https://www.bleepingcomputer.com/feed/');
  const [harvesting, setHarvesting] = useState(false);
  const [harvestResult, setHarvestResult] = useState<RSSFeedIngestResponse | null>(null);

  const fetchAlerts = async () => {
    setLoadingAlerts(true);
    try {
      const res = await api.getBiasAlerts(alarmistThreshold, minEntropy);
      setAlerts(res);
    } catch (e) {
      console.error(e);
    } finally {
      setLoadingAlerts(false);
    }
  };

  useEffect(() => {
    fetchAlerts();
  }, [alarmistThreshold, minEntropy]);

  const handleHarvestRSS = async () => {
    setHarvesting(true);
    try {
      const res = await api.harvestRSS(rssUrl, 8);
      setHarvestResult(res);
      fetchAlerts();
    } catch (e) {
      console.error(e);
    } finally {
      setHarvesting(false);
    }
  };

  return (
    <div className="space-y-6">
      {/* Live RSS Harvester Bar */}
      <div className="bg-white border border-slate-200/90 rounded-2xl p-6 shadow-sm">
        <div className="flex flex-col lg:flex-row lg:items-center justify-between gap-4">
          <div className="flex items-center space-x-3">
            <div className="w-10 h-10 rounded-xl bg-orange-100 flex items-center justify-center text-orange-600">
              <Rss className="w-5 h-5" />
            </div>
            <div>
              <h3 className="text-base font-extrabold text-slate-900">
                Live RSS Cybersecurity Feed Harvester
              </h3>
              <p className="text-xs text-slate-500">
                Poll breaking headlines directly from news feeds, extract attributes, and incrementally recalculate Shannon entropy & bias indices.
              </p>
            </div>
          </div>

          <div className="flex flex-col sm:flex-row items-center gap-2">
            <input
              type="text"
              value={rssUrl}
              onChange={(e) => setRssUrl(e.target.value)}
              className="w-full sm:w-80 px-3 py-2 text-xs font-mono rounded-xl border border-slate-200 focus:outline-none focus:ring-2 focus:ring-orange-500"
              placeholder="RSS Feed URL..."
            />
            <button
              onClick={handleHarvestRSS}
              disabled={harvesting}
              className="w-full sm:w-auto px-4 py-2 rounded-xl bg-orange-500 hover:bg-orange-600 disabled:opacity-50 text-white font-bold text-xs shadow-sm flex items-center justify-center space-x-1.5 transition-all cursor-pointer whitespace-nowrap"
            >
              {harvesting ? (
                <RefreshCw className="w-4 h-4 animate-spin" />
              ) : (
                <>
                  <Zap className="w-4 h-4" />
                  <span>Harvest & Recalculate</span>
                </>
              )}
            </button>
          </div>
        </div>

        {harvestResult && (
          <div className="mt-4 p-3 bg-emerald-50 border border-emerald-200 rounded-xl flex items-center justify-between text-xs text-emerald-800 font-mono">
            <div className="flex items-center space-x-2">
              <CheckCircle className="w-4 h-4 text-emerald-600 shrink-0" />
              <span>
                Harvest Complete: {harvestResult.new_articles_added} new articles ingested. Total corpus size: {harvestResult.total_corpus_size}.
              </span>
            </div>
            <span className="font-bold text-emerald-900">
              Top Entropy: {(harvestResult.recalculated_metrics.top_source_entropy * 100).toFixed(1)}%
            </span>
          </div>
        )}
      </div>

      {/* Threshold Monitor & Active Alerts Grid */}
      <div className="bg-white border border-slate-200/90 rounded-2xl p-6 sm:p-8 shadow-sm space-y-6">
        <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 pb-4 border-b border-slate-100">
          <div>
            <div className="inline-flex items-center space-x-1.5 px-3 py-1 rounded-md bg-orange-50 border border-orange-200 text-orange-700 font-mono text-xs font-bold mb-2">
              <Bell className="w-3.5 h-3.5 text-orange-600" />
              <span>REAL-TIME THRESHOLD SURVEILLANCE</span>
            </div>
            <h2 className="text-xl sm:text-2xl font-extrabold text-slate-900 tracking-tight">
              Active Media Bias & Alarmism Alert Monitor
            </h2>
            <p className="text-xs text-slate-500 mt-1 max-w-2xl">
              Configurable automated risk threshold monitor. Triggers immediate alerts when outlets cross sensationalism ceilings or drop below diversity floors.
            </p>
          </div>

          <div className="flex flex-wrap items-center gap-4 bg-slate-50 p-3 rounded-xl border border-slate-200">
            <div className="flex items-center space-x-2">
              <span className="text-[11px] font-mono text-slate-600 font-bold">Alarmism Threshold:</span>
              <input
                type="number"
                min="40"
                max="95"
                value={alarmistThreshold}
                onChange={(e) => setAlarmistThreshold(Number(e.target.value))}
                className="w-16 px-2 py-1 text-xs font-mono font-bold rounded-lg border border-slate-300 text-center"
              />
            </div>
            <div className="flex items-center space-x-2">
              <span className="text-[11px] font-mono text-slate-600 font-bold">Entropy Floor:</span>
              <input
                type="number"
                step="0.05"
                min="0.3"
                max="0.9"
                value={minEntropy}
                onChange={(e) => setMinEntropy(Number(e.target.value))}
                className="w-16 px-2 py-1 text-xs font-mono font-bold rounded-lg border border-slate-300 text-center"
              />
            </div>
          </div>
        </div>

        {loadingAlerts ? (
          <div className="text-center py-8 text-xs font-mono text-slate-400">
            Evaluating alert rules...
          </div>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
            {alerts.map((alt) => (
              <div
                key={alt.alert_id}
                className="p-4 rounded-xl border border-rose-200 bg-rose-50/40 flex flex-col justify-between space-y-3"
              >
                <div>
                  <div className="flex items-center justify-between mb-1.5">
                    <span className="px-2 py-0.5 rounded text-[10px] font-mono font-extrabold uppercase bg-rose-100 text-rose-800 border border-rose-200">
                      {alt.severity} ALERT
                    </span>
                    <span className="text-[10px] font-mono text-slate-400">{alt.timestamp}</span>
                  </div>

                  <h4 className="text-xs font-bold text-slate-900 leading-snug">
                    {alt.rule_name}
                  </h4>
                  <p className="text-[11px] text-slate-600 mt-1 font-mono">
                    <strong>Trigger:</strong> {alt.triggered_by}
                  </p>
                  <p className="text-[11px] text-rose-700 mt-0.5 font-mono">
                    {alt.message}
                  </p>
                </div>

                <div className="p-2.5 bg-white rounded-lg border border-rose-100 text-[11px] text-slate-600 font-sans">
                  <strong className="text-slate-800 font-mono block mb-0.5">Recommended Directive:</strong>
                  {alt.action_item}
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
};
