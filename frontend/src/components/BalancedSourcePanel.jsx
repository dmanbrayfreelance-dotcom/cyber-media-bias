import React from 'react';
import { Compass, CheckCircle2, ShieldCheck, AlertCircle } from 'lucide-react';

export const BalancedSourcePanel = ({ analyzedSource, sourceCategory, recommendations, incidentMatches }) => {
    return (
        <div className="space-y-6">
        {incidentMatches && (
            <div className="bg-white border border-slate-100 rounded-3xl p-6 sm:p-8 shadow-clean" id="incident-matches-panel">
                <h3 className="text-base font-extrabold text-slate-900">Alternative Sources for the Same Incident</h3>
                <p className="text-xs text-slate-500 mb-3">{incidentMatches.method}{incidentMatches.scoring ? ` · score = ${incidentMatches.scoring}` : ''}</p>
                {incidentMatches.status !== 'ok' ? (
                    <div className="p-4 rounded-2xl bg-slate-50 border border-slate-200 text-xs text-slate-600 font-mono">{incidentMatches.message}</div>
                ) : (
                    <div className="space-y-2">
                        {incidentMatches.matches.map((m) => (
                            <div key={m.source_domain} className="p-3 rounded-2xl bg-slate-50 border border-slate-100 text-xs">
                                <div className="flex flex-wrap items-center justify-between gap-2">
                                    <span className="font-bold text-slate-900 font-mono">{m.source} ({m.source_domain})</span>
                                    <span className={`px-2 py-0.5 rounded-full font-mono font-bold ${m.match_type === 'same_incident' ? 'bg-emerald-50 text-emerald-700 border border-emerald-200' : 'bg-amber-50 text-amber-700 border border-amber-200'}`}>
                                        {m.match_type === 'same_incident' ? 'Same incident' : 'Closely related'} · cos {m.headline_cosine_similarity}
                                    </span>
                                </div>
                                <a href={m.url} target="_blank" rel="noopener noreferrer" className="block text-slate-700 mt-1 hover:underline">{m.title}</a>
                                <div className="text-[11px] text-slate-400 font-mono mt-1">
                                    {String(m.publication_date || '').slice(0, 10)}{m.days_apart != null ? ` (${m.days_apart} d apart)` : ''} · {m.attack_type} / {m.affected_industry} / {m.location} · attributes {m.attribute_matches}
                                    {m.source_normalized_entropy != null ? ` · H_norm ${(m.source_normalized_entropy * 100).toFixed(0)}%` : ''}
                                </div>
                            </div>
                        ))}
                    </div>
                )}
                <p className="text-[11px] text-amber-800 mt-3">{incidentMatches.note}</p>
            </div>
        )}
        <div className="bg-white border border-slate-100 rounded-3xl p-6 sm:p-8 shadow-clean">
            <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2 mb-4 border-b border-slate-100 pb-3">
                <div className="flex items-center space-x-2.5 min-w-0">
                    <div className="p-2.5 bg-emerald-50 rounded-2xl text-emerald-600 border border-emerald-200 shrink-0">
                        <Compass className="w-5 h-5" />
                    </div>
                    <div className="min-w-0">
                        <h3 className="text-base font-extrabold text-slate-900">Diversity-Ranked Balanced Outlets (topic level)</h3>
                        <p className="text-xs text-slate-500">Outlets covering the same attack type/industry, ranked by topical relevance, coverage diversity and sample size</p>
                    </div>
                </div>
                {sourceCategory && (
                    <span className="text-xs px-3 py-1 rounded-full bg-slate-100 text-slate-700 font-mono font-bold self-start sm:self-auto shrink-0">
                        Origin: {sourceCategory.split('(')[0]}
                    </span>
                )}
            </div>

            {(!recommendations || recommendations.length === 0) ? (
                <div className="p-4 rounded-2xl bg-slate-50 border border-slate-200 text-xs text-slate-600 font-mono">
                    No alternative corpus sources met the topical relevance and sample-coverage threshold for this incident.
                </div>
            ) : (
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4 mb-4">
                    {recommendations.map((rec, idx) => (
                        <div key={idx} className="p-4 rounded-2xl bg-slate-50 border border-slate-100 hover:border-orange-200 hover:bg-orange-50/20 transition-all flex flex-col justify-between">
                            <div>
                                <div className="flex items-center justify-between gap-2 mb-1.5">
                                    <span className="font-extrabold text-sm text-slate-900 font-mono flex items-center space-x-1.5 min-w-0">
                                        <ShieldCheck className="w-4 h-4 text-emerald-600 shrink-0" />
                                        <span className="truncate">{rec.source}</span>
                                    </span>
                                    <span className="text-[11px] font-mono font-bold px-2.5 py-0.5 rounded-full bg-emerald-50 text-emerald-700 border border-emerald-200 shrink-0">
                                        H_norm: {(rec.composite_entropy * 100).toFixed(0)}%
                                    </span>
                                </div>
                                <p className="text-xs font-bold text-orange-600 mb-1">{rec.reason}</p>
                                <p className="text-xs text-slate-600 leading-relaxed">{rec.coverage_highlight}</p>
                            </div>
                            <div className="mt-3 pt-2.5 border-t border-slate-200/60 flex items-center justify-between text-[11px] text-slate-400 font-mono">
                                <span>{rec.source_domain}</span>
                                <span className="text-emerald-700 font-bold flex items-center space-x-1">
                                    <CheckCircle2 className="w-3.5 h-3.5" />
                                    <span>{rec.matched_articles_count != null ? `${rec.matched_articles_count} matched` : 'Cross-Coverage'}</span>
                                </span>
                            </div>
                        </div>
                    ))}
                </div>
            )}

            <div className="p-3.5 bg-orange-50/60 border border-orange-200 rounded-2xl flex items-start space-x-2.5 text-xs text-slate-700 leading-relaxed">
                <AlertCircle className="w-4 h-4 text-orange-600 mt-0.5 shrink-0" />
                <p>
                    <strong className="text-orange-900">Analytical Methodology:</strong> High-entropy outlets cover broader threat categories, industries, and regions. Diversity indicates topical breadth rather than guaranteed objectivity.
                </p>
            </div>
        </div>
        </div>
    );
};
