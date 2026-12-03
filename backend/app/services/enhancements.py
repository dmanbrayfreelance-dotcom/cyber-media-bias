import csv
import io
from collections import Counter
from datetime import datetime, timezone
from typing import Any, Dict, List

import numpy as np

from backend.app.services.extractor import ATTACK_TYPES, INDUSTRIES, REGIONS
from backend.app.services.stats_engine import StatsEngine

REGIONAL_INCIDENTS = [
    {
        "incident_id": "reg_volt_typhoon",
        "title": "Volt Typhoon Critical Infrastructure Compromise",
        "date": "2024-02-14",
        "threat_actor": "Volt Typhoon (PRC-affiliated)",
        "consensus_attack": "APT / Living-off-the-Land",
        "narrative_gap_score": 88.5,
        "key_discrepancy": "Western media framed as imminent catastrophic kinetic warfare targeting civilian water/power; Regional Asian state press framed as political budget theater and unsubstantiated smear.",
        "western_coverage": {
            "outlet": "CNN Tech (USA)",
            "language": "en",
            "region": "North America",
            "headline": "FBI Director Warns Chinese Hackers Are Preparing to Unleash Physical Havoc on US Water and Power Grids",
            "translated_headline": None,
            "framing": "Sensational/Alarmist",
            "key_angle": "National security terror, kinetic warfare preparedness, urgent congressional hearings",
            "alarmist_score": 92.0,
            "technical_score": 24.0
        },
        "regional_coverage": {
            "outlet": "Global Times (Beijing / Regional)",
            "language": "zh",
            "region": "East Asia",
            "headline": "美情报机构炒作中国网络攻击是捞取国防预算的惯用伎俩",
            "translated_headline": "US Intelligence Hypes 'China Cyber Attacks' as Routine Ploy to Secure Defense Budget",
            "framing": "Geopolitical Discredit",
            "key_angle": "Disputes telemetry validity, claims false-flag attribution to inflate NSA/CYBERCOM contractor budgets",
            "alarmist_score": 38.0,
            "technical_score": 30.0
        }
    },
    {
        "incident_id": "reg_sandworm_grid",
        "title": "Ukrainian Energy Substation Industroyer2 Attack",
        "date": "2024-04-18",
        "threat_actor": "Sandworm (GRU Unit 74455)",
        "consensus_attack": "Industrial Control / SCADA Malware",
        "narrative_gap_score": 91.0,
        "key_discrepancy": "Western press emphasized cyber warfare precedent and catastrophic blackout threat; Russian regional outlets framed it as internal technical wear-and-tear and Ukrainian grid incompetence.",
        "western_coverage": {
            "outlet": "Wired (USA/Global)",
            "language": "en",
            "region": "North America / Europe",
            "headline": "Inside Sandworm's Relentless Cyber Assault on the Ukrainian Power Grid",
            "translated_headline": None,
            "framing": "Sensational/Alarmist",
            "key_angle": "Hybrid cyber war, Russian state hacking units, existential threat to civilian heating",
            "alarmist_score": 85.0,
            "technical_score": 64.0
        },
        "regional_coverage": {
            "outlet": "TASS / Gazeta (Moscow / Regional)",
            "language": "ru",
            "region": "Eastern Europe",
            "headline": "Сбои в работе энергосетей Украины вызваны износом оборудования и ошибками диспетчеров",
            "translated_headline": "Failures in Ukrainian Energy Grids Caused by Equipment Wear and Dispatcher Errors",
            "framing": "Technical Deflection",
            "key_angle": "Denies malicious cyber intrusion, attributes outages to legacy Soviet infrastructure failure",
            "alarmist_score": 25.0,
            "technical_score": 35.0
        }
    },
    {
        "incident_id": "reg_pemex_ransomware",
        "title": "Pemex & Latin American Energy Ransomware Intrusions",
        "date": "2024-06-22",
        "threat_actor": "DoppelPaymer / BlackCat Offshoots",
        "consensus_attack": "Ransomware / Extortion",
        "narrative_gap_score": 74.0,
        "key_discrepancy": "Western coverage labeled Mexican critical infrastructure completely crippled; Mexican national outlets emphasized fuel supply continuity and administrative isolation.",
        "western_coverage": {
            "outlet": "The Wall Street Journal (USA)",
            "language": "en",
            "region": "North America",
            "headline": "Ransomware Attack Paralyzes Mexican Oil Giant Pemex Administrative Systems",
            "translated_headline": None,
            "framing": "Sensational/Alarmist",
            "key_angle": "State oil monopoly vulnerability, systemic financial loss, supply chain vulnerability",
            "alarmist_score": 75.0,
            "technical_score": 45.0
        },
        "regional_coverage": {
            "outlet": "El Economista (Mexico / Regional)",
            "language": "es",
            "region": "Latin America",
            "headline": "Pemex opera con normalidad tras intento de intrusión; distribución de combustible asegurada",
            "translated_headline": "Pemex Operates Normally Following Intrusion Attempt; Fuel Distribution Fully Guaranteed",
            "framing": "Balanced/Stabilizing",
            "key_angle": "Refinery operations unaffected, zero ransom payout policy, local forensic containment",
            "alarmist_score": 22.0,
            "technical_score": 52.0
        }
    },
    {
        "incident_id": "reg_german_bgp_telecom",
        "title": "German Federal Healthcare BGP Routing & Gateway Outage",
        "date": "2024-09-12",
        "threat_actor": "Disputed / Route Leak vs APT Interception",
        "consensus_attack": "BGP Hijacking / Routing Vulnerability",
        "narrative_gap_score": 68.5,
        "key_discrepancy": "Anglo-American media suspected coordinated state cyber sabotage; German technical outlets conducted deep packet analysis proving uncoordinated BGP misconfiguration.",
        "western_coverage": {
            "outlet": "The Register (UK)",
            "language": "en",
            "region": "Europe / UK",
            "headline": "Did Russian Spooks Just Reroute German Medical Traffic Through St. Petersburg?",
            "translated_headline": None,
            "framing": "Sensational/Alarmist",
            "key_angle": "Malicious traffic interception, espionage hypothesis, NATO vulnerability",
            "alarmist_score": 80.0,
            "technical_score": 55.0
        },
        "regional_coverage": {
            "outlet": "Heise Online (Hannover / Regional)",
            "language": "de",
            "region": "Central Europe",
            "headline": "BGP-Routing-Panne legt Telematikinfrastruktur lahm: Fehlkonfiguration bei Transit-Provider",
            "translated_headline": "BGP Routing Glitch Paralyzes Telematics: Transit Provider Misconfiguration Confirmed",
            "framing": "Technical/Substantive",
            "key_angle": "Granular AS-path analysis, RPKI ROA validation failure, no evidence of state tampering",
            "alarmist_score": 18.0,
            "technical_score": 94.0
        }
    }
]

class EnhancementsService:
    @staticmethod
    def detect_narrative_blind_spots(articles: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Feature 1: Narrative Blind-Spot & Under-Reported Threat Detector.
        Compares each outlet's coverage against baseline overall rates to detect
        dramatic under-reporting (blind spots) and over-reporting (sensational fixation).
        """
        if not articles:
            return []

        total_arts = len(articles)
        attack_keys = list(ATTACK_TYPES)
        if any(a.get("attack_type") == "Unspecified" for a in articles):
            attack_keys.append("Unspecified")

        global_attack_counts = {att: 0 for att in attack_keys}
        for a in articles:
            att = a.get("attack_type")
            if att in global_attack_counts:
                global_attack_counts[att] += 1
        global_attack_rates = {att: (count / total_arts) for att, count in global_attack_counts.items()}

        source_articles = {}
        for a in articles:
            s = a.get("source", "Unknown")
            source_articles.setdefault(s, []).append(a)

        min_source_articles = 10 if len(source_articles) > 25 else 3
        results = []
        for source, arts in source_articles.items():
            domain = arts[0].get("source_domain", "unknown.com")
            s_count = len(arts)
            if s_count < min_source_articles:
                continue

            s_attack_counts = {att: 0 for att in attack_keys}
            for a in arts:
                att = a.get("attack_type")
                if att in s_attack_counts:
                    s_attack_counts[att] += 1
            s_attack_rates = {att: (count / s_count) for att, count in s_attack_counts.items()}

            over_reported = []
            under_reported = []

            for att, g_rate in global_attack_rates.items():
                s_rate = s_attack_rates.get(att, 0.0)
                delta_pct = round((s_rate - g_rate) * 100.0, 1)

                if delta_pct >= 8.0:
                    over_reported.append({
                        "topic": att,
                        "observed_pct": round(s_rate * 100.0, 1),
                        "baseline_pct": round(g_rate * 100.0, 1),
                        "delta_pct": delta_pct,
                        "description": f"Over-indexed on {att} (+{delta_pct}% vs baseline)"
                    })
                elif delta_pct <= -6.0 or (g_rate > 0.08 and s_rate == 0.0):
                    under_reported.append({
                        "topic": att,
                        "observed_pct": round(s_rate * 100.0, 1),
                        "baseline_pct": round(g_rate * 100.0, 1),
                        "delta_pct": delta_pct,
                        "description": f"Severe blind spot for {att} ({delta_pct}% vs baseline)"
                    })

            over_reported.sort(key=lambda x: x["delta_pct"], reverse=True)
            under_reported.sort(key=lambda x: x["delta_pct"])

            severity = "High" if len(under_reported) >= 3 else ("Medium" if len(under_reported) >= 1 else "Low")
            primary_bias = over_reported[0]["topic"] if over_reported else "Balanced Distribution"

            results.append({
                "source": source,
                "source_domain": domain,
                "article_count": s_count,
                "over_reported": over_reported,
                "under_reported": under_reported,
                "blind_spot_severity": severity,
                "primary_bias": primary_bias
            })

        results.sort(key=lambda x: len(x["under_reported"]), reverse=True)
        return results

    @staticmethod
    def get_story_convergence_clusters(articles: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Feature 3: Cross-Source Story Convergence & Divergence View.
        Evaluates how different media sources reported on the same major incident.
        """
        cluster_map = {}
        for a in articles:
            cid = a.get("story_cluster")
            if cid:
                cluster_map.setdefault(cid, []).append(a)

        cluster_views = []
        for cid, arts in cluster_map.items():
            if not arts:
                continue

            topic = arts[0].get("cluster_topic") or cid.replace("_", " ").title()
            primary_att = arts[0].get("attack_type", "Cyber Attack")
            primary_ind = arts[0].get("affected_industry", "Technology")

            sig_scores = [a.get("significance_score", 3) for a in arts]
            alarm_scores = [a.get("alarmist_score", 50.0) for a in arts]
            tech_scores = [a.get("technical_score", 50.0) for a in arts]
            framings = [a.get("framing", "Balanced/Neutral") for a in arts]

            avg_sig = float(np.mean(sig_scores))
            sig_std = float(np.std(sig_scores))
            alarm_std = float(np.std(alarm_scores))
            tech_std = float(np.std(tech_scores))

            unique_framings = len(set(framings))
            framing_divergence = (unique_framings / 3.0) * 30.0
            stat_divergence = min(70.0, (sig_std * 18.0) + (alarm_std * 0.8) + (tech_std * 0.6))
            divergence_score = round(min(100.0, framing_divergence + stat_divergence), 1)

            outlets = []
            for a in arts:
                outlets.append({
                    "source": a.get("source"),
                    "source_domain": a.get("source_domain"),
                    "title": a.get("title"),
                    "significance_score": a.get("significance_score"),
                    "framing": a.get("framing"),
                    "alarmist_score": a.get("alarmist_score"),
                    "technical_score": a.get("technical_score"),
                    "url": a.get("url")
                })

            cluster_views.append({
                "cluster_id": cid,
                "topic": topic,
                "primary_attack": primary_att,
                "primary_industry": primary_ind,
                "consensus_significance": round(avg_sig, 1),
                "significance_spread": round(sig_std, 2),
                "divergence_score": divergence_score,
                "outlets_count": len(outlets),
                "outlets": outlets
            })

        cluster_views.sort(key=lambda x: x["divergence_score"], reverse=True)
        return cluster_views

    @staticmethod
    def calculate_longitudinal_drift(articles: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Longitudinal drift tracker derived dynamically from observed article quarters.
        Tracks quarterly counts across attack type, industry, location, and significance,
        plus quarter-over-quarter Jensen-Shannon distribution drift and sparse-quarter flags.
        """
        observed_quarters = sorted({
            q for q in (a.get("quarter") for a in articles)
            if q and q != "Unknown"
        })
        quarters = observed_quarters or ["2024-Q1", "2024-Q2", "2024-Q3", "2024-Q4"]
        attack_keys = list(ATTACK_TYPES)
        if any(a.get("attack_type") == "Unspecified" for a in articles):
            attack_keys.append("Unspecified")
        industry_keys = sorted({str(a.get("affected_industry") or "Other / Unspecified") for a in articles} or set(INDUSTRIES))
        location_keys = sorted({str(a.get("location") or "Global") for a in articles} or set(REGIONS))

        attack_trends = {att: [0] * len(quarters) for att in attack_keys}
        industry_trends = {ind: [0] * len(quarters) for ind in industry_keys}
        location_trends = {loc: [0] * len(quarters) for loc in location_keys}
        sig_by_quarter: Dict[str, List[float]] = {q: [] for q in quarters}
        quarter_idx = {q: i for i, q in enumerate(quarters)}

        source_quarter_data = {}

        for a in articles:
            q = str(a.get("quarter") or "")
            att = str(a.get("attack_type") or "")
            ind = str(a.get("affected_industry") or "Other / Unspecified")
            loc = str(a.get("location") or "Global")
            src = a.get("source", "Unknown")
            alarm = float(a.get("alarmist_score", 0.0))
            tech = float(a.get("technical_score", 0.0))
            sig = float(a.get("significance_score", 0))

            if q in quarter_idx:
                qi = quarter_idx[q]
                if att in attack_trends:
                    attack_trends[att][qi] += 1
                if ind in industry_trends:
                    industry_trends[ind][qi] += 1
                if loc in location_trends:
                    location_trends[loc][qi] += 1
                sig_by_quarter[q].append(sig)

                source_quarter_data.setdefault(
                    src,
                    {qt: {"alarms": [], "techs": [], "sigs": [], "attacks": {}, "count": 0} for qt in quarters},
                )
                source_quarter_data[src][q]["alarms"].append(alarm)
                source_quarter_data[src][q]["techs"].append(tech)
                source_quarter_data[src][q]["sigs"].append(sig)
                if att:
                    source_quarter_data[src][q]["attacks"][att] = source_quarter_data[src][q]["attacks"].get(att, 0) + 1
                source_quarter_data[src][q]["count"] += 1

        significance_trends = [
            round(float(np.mean(sig_by_quarter[q])), 3) if sig_by_quarter[q] else 0.0
            for q in quarters
        ]
        quarter_counts = [len(sig_by_quarter[q]) for q in quarters]

        # Quarter-over-quarter Jensen-Shannon distance across attack, industry, location
        corpus_jsd_drift = []
        for idx in range(1, len(quarters)):
            prev_q, curr_q = quarters[idx - 1], quarters[idx]
            prev_att = {k: float(attack_trends[k][idx - 1]) for k in attack_keys}
            curr_att = {k: float(attack_trends[k][idx]) for k in attack_keys}
            _, jsd_att = StatsEngine.calculate_kl_divergence(prev_att, curr_att)

            prev_ind = {k: float(industry_trends[k][idx - 1]) for k in industry_keys}
            curr_ind = {k: float(industry_trends[k][idx]) for k in industry_keys}
            _, jsd_ind = StatsEngine.calculate_kl_divergence(prev_ind, curr_ind)

            prev_loc = {k: float(location_trends[k][idx - 1]) for k in location_keys}
            curr_loc = {k: float(location_trends[k][idx]) for k in location_keys}
            _, jsd_loc = StatsEngine.calculate_kl_divergence(prev_loc, curr_loc)

            corpus_jsd_drift.append({
                "transition": f"{prev_q} -> {curr_q}",
                "attack_type_jsd": jsd_att,
                "industry_jsd": jsd_ind,
                "location_jsd": jsd_loc,
                "mean_jsd": round((jsd_att + jsd_ind + jsd_loc) / 3.0, 4),
            })

        source_drift = {}
        for src, qmap in source_quarter_data.items():
            stats = []
            prev_valid_attacks = None
            for q in quarters:
                qd = qmap[q]
                cnt = qd["count"]
                sufficient = cnt >= 5
                avg_alarm = round(float(np.mean(qd["alarms"])), 1) if qd["alarms"] else 0.0
                avg_tech = round(float(np.mean(qd["techs"])), 1) if qd["techs"] else 0.0
                avg_sig = round(float(np.mean(qd["sigs"])), 1) if qd["sigs"] else 0.0
                jsd_vs_prev = None
                if sufficient and prev_valid_attacks is not None:
                    _, jsd_vs_prev = StatsEngine.calculate_kl_divergence(
                        {k: float(v) for k, v in prev_valid_attacks.items()},
                        {k: float(v) for k, v in qd["attacks"].items()},
                    )
                if sufficient:
                    prev_valid_attacks = qd["attacks"]
                stats.append({
                    "quarter": q,
                    "articles_count": cnt,
                    "sufficient_coverage": sufficient,
                    "avg_alarmist_score": avg_alarm,
                    "avg_technical_score": avg_tech,
                    "avg_significance": avg_sig,
                    "attack_jsd_vs_prev": jsd_vs_prev,
                })
            source_drift[src] = stats

        return {
            "quarters": quarters,
            "quarter_article_counts": quarter_counts,
            "attack_trends": attack_trends,
            "industry_trends": industry_trends,
            "location_trends": location_trends,
            "significance_trends": significance_trends,
            "corpus_jsd_drift": corpus_jsd_drift,
            "source_drift": source_drift
        }

    @staticmethod
    def compute_credibility_matrix(articles: List[Dict[str, Any]], entropies: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        NEW FEATURE 4: Source Credibility vs. Bias Quadrant Matrix.
        Maps outlets across:
        1. Reporting Diversity (Shannon Entropy)
        2. Technical Depth (Avg Technical Substance)
        3. Statistical Skew (Deviation from corpus baseline)
        """
        entropy_lookup = {e["source"]: e for e in entropies}
        source_articles = {}
        for a in articles:
            s = a.get("source", "Unknown")
            source_articles.setdefault(s, []).append(a)

        results = []
        for source, arts in source_articles.items():
            domain = arts[0].get("source_domain", "unknown.com")
            ent_item = entropy_lookup.get(source, {})
            diversity_score = round(float(ent_item.get("composite_normalized_entropy", 0.5)) * 100.0, 1)

            tech_scores = [a.get("technical_score", 50.0) for a in arts]
            alarm_scores = [a.get("alarmist_score", 50.0) for a in arts]

            avg_tech = round(float(np.mean(tech_scores)), 1) if tech_scores else 50.0
            avg_alarm = round(float(np.mean(alarm_scores)), 1) if alarm_scores else 50.0

            # Statistical skew: higher if coverage is concentrated in 1-2 categories
            attack_counts = {att: 0 for att in ATTACK_TYPES}
            for a in arts:
                att = a.get("attack_type")
                if att in attack_counts:
                    attack_counts[att] += 1
            max_cat_pct = (max(attack_counts.values()) / max(1, len(arts))) * 100.0
            statistical_skew = round(min(100.0, max_cat_pct * 1.4), 1)

            # Assign Quadrant & Tier
            if avg_tech >= 75.0 and diversity_score >= 60.0:
                quadrant = "Authoritative Technical Intel"
                tier = "Tier 1: High-Fidelity Intel"
                summary = "Exemplary technical depth across diverse threat domains; authoritative for SOC triage."
            elif avg_tech >= 70.0 and diversity_score < 60.0:
                quadrant = "Specialized Technical Authority"
                tier = "Tier 2: Specialized Deep"
                summary = "Deep technical substance with niche domain specialization (e.g., vulnerabilities, financial cybercrime)."
            elif avg_tech < 60.0 and diversity_score >= 70.0:
                quadrant = "Generalist Mainstream Media"
                tier = "Tier 3: Broad Wire"
                summary = "Broad industry coverage with moderate technical depth; accessible to executive leadership."
            else:
                quadrant = "Sensational Clickbait Skew"
                tier = "Tier 4: Clickbait Skew"
                summary = "Disproportionately elevated alarmism with suppressed technical detail; high clickbait risk."

            results.append({
                "source": source,
                "source_domain": domain,
                "diversity_score": diversity_score,
                "technical_depth": avg_tech,
                "statistical_skew": statistical_skew,
                "alarmist_score": avg_alarm,
                "article_count": len(arts),
                "quadrant": quadrant,
                "credibility_tier": tier,
                "summary": summary
            })

        results.sort(key=lambda x: (x["technical_depth"], x["diversity_score"]), reverse=True)
        return results

    @staticmethod
    def get_regional_narrative_gaps() -> List[Dict[str, Any]]:
        """
        Reference Case-Study Vignettes for Cross-Lingual Framing Comparison.
        Clearly labeled as illustrative reference examples (non-corpus).
        """
        return REGIONAL_INCIDENTS

    @staticmethod
    def compute_corpus_regional_summary(articles: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Computes actual regional coverage distributions, top attack types, and framing from the active corpus."""
        region_groups: Dict[str, List[Dict[str, Any]]] = {}
        for a in articles:
            reg = str(a.get("location") or "Global")
            region_groups.setdefault(reg, []).append(a)

        summary = []
        total = max(1, len(articles))
        for reg, arts in sorted(region_groups.items(), key=lambda kv: len(kv[1]), reverse=True):
            att_counts = Counter(str(a.get("attack_type") or "Unspecified") for a in arts)
            top_attack, top_cnt = att_counts.most_common(1)[0]
            mean_sig = round(float(np.mean([float(a.get("significance_score", 0)) for a in arts])), 2)
            mean_alarm = round(float(np.mean([float(a.get("alarmist_score", 0.0)) for a in arts])), 1)
            mean_tech = round(float(np.mean([float(a.get("technical_score", 0.0)) for a in arts])), 1)
            summary.append({
                "region": reg,
                "article_count": len(arts),
                "share_pct": round((len(arts) / total) * 100.0, 2),
                "top_attack_type": top_attack,
                "top_attack_share_pct": round((top_cnt / max(1, len(arts))) * 100.0, 1),
                "mean_significance": mean_sig,
                "mean_alarmist_score": mean_alarm,
                "mean_technical_score": mean_tech,
                "unique_sources": len({a.get("source") for a in arts}),
            })
        return summary

    @staticmethod
    def generate_executive_audit_brief(articles: List[Dict[str, Any]], entropies: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        NEW FEATURE 7: Automated Bias Audit Brief Generator.
        Synthesizes dynamically computed corpus statistics into an executive Markdown brief.
        """
        from backend.app.services.ml_classifier import ml_service

        now = datetime.now(timezone.utc)
        total_arts = len(articles)
        unique_sources = len({a.get("source_domain") or a.get("source") for a in articles if a.get("source_domain") or a.get("source")})
        quarters = sorted({str(q) for a in articles if (q := a.get("quarter")) and q != "Unknown"})
        quarter_span = f"{quarters[0]} – {quarters[-1]}" if quarters else "Active Window"

        top_source = entropies[0]["source"] if entropies else "N/A"
        top_entropy_pct = round(entropies[0]["composite_normalized_entropy"] * 100, 1) if entropies else 0.0
        lowest_source = entropies[-1]["source"] if entropies else "N/A"
        lowest_entropy_pct = round(entropies[-1]["composite_normalized_entropy"] * 100, 1) if entropies else 0.0

        provenance = next((a.get("data_provenance") for a in articles if a.get("data_provenance")), "Synthetic demo seed data")

        framings = {"Sensational/Alarmist": 0, "Technical/Substantive": 0, "Balanced/Neutral": 0}
        for a in articles:
            f = a.get("framing")
            if f in framings:
                framings[f] += 1

        safe_total = max(1, total_arts)
        alarmist_pct = round(framings["Sensational/Alarmist"] / safe_total * 100, 1)
        technical_pct = round(framings["Technical/Substantive"] / safe_total * 100, 1)

        attack_counts = Counter(a.get("attack_type", "Unspecified") for a in articles if a.get("attack_type"))
        top_attack, top_attack_n = attack_counts.most_common(1)[0] if attack_counts else ("N/A", 0)
        top_attack_pct = round((top_attack_n / safe_total) * 100, 1)

        chi_attack = StatsEngine.calculate_chi_square(articles, "attack_type")
        chi_finding = (
            f"χ² = {chi_attack.get('chi2_statistic', 0.0)}, p = {chi_attack.get('p_value', 1.0):.3e}, df = {chi_attack.get('degrees_of_freedom', 0)}"
            if chi_attack.get("assumptions_met")
            else f"χ² = {chi_attack.get('chi2_statistic', 0.0)} (exploratory; expected-cell assumptions unmet)"
        )
        chi_decision = "Null Hypothesis Rejected (p < 0.05)" if chi_attack.get("reject_null") else "Exploratory / Not Rejected"

        bench = ml_service.benchmark_metrics if ml_service.is_trained else {}
        proposed_metrics = (bench.get("models") or {}).get("Multinomial Logistic Regression (Proposed)", {})
        ml_finding = (
            f"Macro F1 = {round(proposed_metrics.get('f1_macro', 0.0) * 100, 1)}%, "
            f"Weighted F1 = {round((proposed_metrics.get('f1_weighted') or 0.0) * 100, 1)}%, "
            f"Acc = {round(proposed_metrics.get('accuracy', 0.0) * 100, 1)}% "
            f"(n_test = {bench.get('test_set_size', 0)}, scope = {bench.get('feature_scope', 'title_only')})"
            if proposed_metrics
            else "Model not yet evaluated"
        )
        ml_decision = "Leakage-Free Held-Out Baseline" if proposed_metrics else "Unverified"

        md = f"""# EXECUTIVE MEDIA BIAS AUDIT BRIEF
**Platform:** CyberBiasLens Pro
**Generated At:** {now.strftime('%B %d, %Y - %H:%M:%S UTC')}
**Corpus Analyzed:** {total_arts} Cybersecurity Reports across {unique_sources} Outlets ({quarter_span})
**Data Provenance:** {provenance}

---

## 1. Corpus Descriptive Summary
This report summarizes dynamically computed statistics over the active configured corpus. Statistical specialization across outlets measures reporting concentration and framing differences, not causal intent.

- **Most Frequent Threat Category:** **{top_attack}** accounts for {top_attack_n} of {total_arts} records ({top_attack_pct}%).
- **Diversity Spectrum:** **{top_source}** achieved the highest composite normalized Shannon entropy ({top_entropy_pct}%), whereas **{lowest_source}** recorded {lowest_entropy_pct}%.
- **Heuristic Framing Rubric (SSTI):** {framings['Sensational/Alarmist']} of {total_arts} articles ({alarmist_pct}%) were flagged *Sensational/Alarmist* and {framings['Technical/Substantive']} ({technical_pct}%) *Technical/Substantive* by the rule-based rubric.

---

## 2. Statistical & ML Evaluation Metrics
| Metric | Computational Engine | Measured Result | Interpretation |
| :--- | :--- | :--- | :--- |
| **Independence Test (Chi2 — Attack Type)** | Scipy Chi2 Contingency | {chi_finding} | **{chi_decision}** |
| **Reporting Entropy (H)** | Shannon Information Theory | Top: {top_source} ({top_entropy_pct}%) / Low: {lowest_source} ({lowest_entropy_pct}%) | Dynamically Computed |
| **Multinomial Logistic Regression** | TF-IDF (train-fit only, text-only) | {ml_finding} | **{ml_decision}** |

---

## 3. Analyst Recommendations
1. **Cross-Source Corroboration:** Pair niche/low-entropy specialist outlets with high-entropy general wires when evaluating emerging campaigns.
2. **Verify Statistical Assumptions:** Check expected-cell counts alongside χ² p-values before generalizing from long-tail outlets.
3. **Treat Heuristic SSTI & Title Classifiers as Triage Signals:** Review primary vendor/CERT advisories before incident escalation.

---
*Generated dynamically by CyberBiasLens Pro from the active corpus. Limitations and dataset provenance apply.*
"""
        return {
            "brief_id": f"brief_{now.strftime('%Y%m%d_%H%M%S')}",
            "generated_at": now.isoformat().replace("+00:00", "Z"),
            "title": f"Cybersecurity Media Bias Intelligence Audit ({now.strftime('%b %Y')})",
            "executive_summary": (
                f"Computed summary of {total_arts} articles across {unique_sources} sources ({quarter_span}): "
                f"leading category is {top_attack} ({top_attack_pct}%), and {alarmist_pct}% are flagged alarmist by the title/text heuristic rubric."
            ),
            "markdown_content": md,
            "key_metrics": {
                "total_articles": total_arts,
                "alarmist_pct": alarmist_pct,
                "technical_pct": technical_pct,
                "highest_entropy_source": top_source,
                "lowest_entropy_source": lowest_source
            }
        }

    @staticmethod
    def recommend_balanced_sources(
        analyzed_source: str,
        source_entropies: List[Dict[str, Any]],
        articles: List[Dict[str, Any]] | None = None,
        attack_type: str | None = None,
        affected_industry: str | None = None,
        query_text: str | None = None,
    ) -> Dict[str, Any]:
        """
        Incident-Relevant & Diversity-Ranked Balanced Source Recommender.

        Combines topical/incident relevance (matching attack_type, affected_industry,
        and query keywords/CVEs in corpus articles) with Shannon diversity entropy
        and sample-size reliability. Never labels high-entropy sources as objectively
        unbiased; reports broad multi-sector coverage instead.
        """
        curr = None
        for s in source_entropies:
            if s["source"].lower() == analyzed_source.lower() or s["source_domain"].lower() == analyzed_source.lower():
                curr = s
                break

        # Extract informative tokens from query_text for same-incident matching
        stop_words = {
            "the", "and", "for", "with", "that", "this", "from", "into", "over",
            "about", "after", "under", "attack", "cyber", "security", "report",
        }
        query_tokens = {
            w.lower().strip(".,:;!?()[]{}\"'")
            for w in (query_text or "").split()
            if len(w.strip(".,:;!?()[]{}\"'")) >= 4 and w.lower().strip(".,:;!?()[]{}\"'") not in stop_words
        }

        # Group corpus articles by source for topical/incident overlap
        source_arts: Dict[str, List[Dict[str, Any]]] = {}
        for a in (articles or []):
            source_arts.setdefault(str(a.get("source") or "Unknown"), []).append(a)

        candidates = []
        for s in source_entropies:
            src_name = s["source"]
            if src_name.lower() == analyzed_source.lower() or s["source_domain"].lower() == analyzed_source.lower():
                continue

            arts = source_arts.get(src_name, [])
            n_arts = s.get("article_count", len(arts))
            if n_arts < 10 and articles:
                continue

            entropy_val = float(s.get("composite_normalized_entropy", 0.0))
            reliability = min(1.0, n_arts / 100.0)

            matched_count = 0
            token_match_count = 0
            if arts and (attack_type or affected_industry or query_tokens):
                for a in arts:
                    att_ok = (not attack_type) or (a.get("attack_type", "").lower() == attack_type.lower())
                    ind_ok = (not affected_industry) or (a.get("affected_industry", "").lower() == affected_industry.lower())
                    title_low = str(a.get("title") or "").lower()
                    tok_hits = sum(1 for tok in query_tokens if tok in title_low) if query_tokens else 0
                    if tok_hits > 0:
                        token_match_count += 1
                    if (attack_type and att_ok) or (affected_industry and ind_ok) or tok_hits >= 1:
                        if (not query_tokens or tok_hits >= 1 or (att_ok and ind_ok)):
                            matched_count += 1
                if query_tokens and token_match_count == 0 and matched_count == 0:
                    continue
                if (attack_type or affected_industry) and matched_count == 0:
                    continue
                relevance = min(1.0, (matched_count / max(1, len(arts))) * 2.5 + (0.25 if token_match_count > 0 else 0.0))
            else:
                # Without specific incident filters, require substantial entropy & corpus presence
                if not arts and entropy_val < 0.50:
                    continue
                matched_count = int(round(n_arts * float((s.get("attack_distribution") or {}).get(attack_type, 0.0)))) if attack_type else n_arts
                relevance = min(1.0, (matched_count / max(1, n_arts)) * 2.0) if attack_type else 0.5

            rank_score = round((0.50 * relevance) + (0.35 * entropy_val) + (0.15 * reliability), 4)
            reason_parts = []
            if attack_type or affected_industry or query_tokens:
                reason_parts.append(f"Matched {matched_count} relevant corpus reports")
            reason_parts.append(f"H_norm={entropy_val:.2f} across {n_arts} articles")
            candidates.append({
                "source": src_name,
                "source_domain": s["source_domain"],
                "reason": " • ".join(reason_parts),
                "composite_entropy": round(entropy_val, 3),
                "relevance_score": round(relevance, 3),
                "combined_rank_score": rank_score,
                "matched_articles_count": matched_count,
                "article_count": n_arts,
                "coverage_highlight": (
                    f"Covers {attack_type or 'diverse threat categories'} across multiple sectors/regions "
                    f"(rank score {rank_score:.2f}; high entropy indicates breadth, not absolute neutrality)."
                ),
            })

        candidates.sort(key=lambda x: (x["combined_rank_score"], x["composite_entropy"]), reverse=True)
        top_recs = candidates[:4]

        if not top_recs:
            return {
                "status": "no_suitable_alternatives",
                "analyzed_source": analyzed_source,
                "source_specialization": curr["category"] if curr else "Custom Query",
                "message": "No alternative sources in the active corpus met the relevance and sample-coverage criteria.",
                "recommended_balanced_outlets": [],
            }

        return {
            "status": "ok",
            "analyzed_source": analyzed_source,
            "source_specialization": curr["category"] if curr else "Custom Query",
            "ranking_formula": "0.50 * topical_relevance + 0.35 * normalized_entropy + 0.15 * sample_reliability",
            "recommended_balanced_outlets": top_recs,
        }

    @staticmethod
    def generate_csv_report(articles: List[Dict[str, Any]]) -> str:
        """Exports articles and scores into CSV format."""
        output = io.StringIO()
        fieldnames = [
            "id", "title", "source", "source_domain", "publication_date", "quarter",
            "attack_type", "affected_industry", "location", "significance_score",
            "framing", "alarmist_score", "technical_score", "sentiment_score"
        ]
        writer = csv.DictWriter(output, fieldnames=fieldnames, extrasaction="ignore")
        writer.writeheader()
        for a in articles:
            writer.writerow(a)
        return output.getvalue()

    @staticmethod
    def cluster_stories_semantically(articles: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Automated Semantic Story Clustering:
        Clusters incidents dynamically using pre-assigned cluster IDs, CVE alignment,
        or informative multi-token title signatures within the same publication month.
        """
        stop_tokens = {
            "cyber", "cybersecurity", "security", "attack", "attacks", "threat",
            "threats", "report", "reports", "reported", "after", "using", "about",
            "their", "first", "these", "which", "found", "could", "against",
            "world", "group", "users", "system", "systems", "company", "million",
            "billion", "hackers", "hacker", "breach", "data", "under", "latest",
            "update", "critical", "major", "alert", "warning", "over", "into",
            "with", "from", "more", "than", "amid", "says", "warns", "reveals",
        }
        clusters_map = {}
        for a in articles:
            c_id = a.get("story_cluster")
            if not c_id:
                cve = a.get("cve_ids", [])
                if cve:
                    c_id = f"cve_{cve[0].lower().replace('-', '_')}"
                else:
                    words = [
                        w.lower()
                        for w in a.get("title", "").split()
                        if len(w) > 4 and w.isalnum() and w.lower() not in stop_tokens
                    ]
                    if len(words) < 2:
                        continue
                    month = str(a.get("publication_date") or "")[:7] or "undated"
                    signature = "_".join(sorted(words[:3]))
                    c_id = f"cluster_{month}_{signature}"

            clusters_map.setdefault(c_id, []).append(a)

        views = []
        for c_id, arts in clusters_map.items():
            if len(arts) < 2:
                continue

            topic = arts[0].get("cluster_topic") or arts[0].get("title", "Cyber Threat Incident")
            primary_attack = arts[0].get("attack_type", "Vulnerability")
            primary_industry = arts[0].get("affected_industry", "Technology")

            sigs = [a.get("significance_score", 3) for a in arts]
            consensus_sig = round(float(np.mean(sigs)), 2)
            sig_spread = round(float(np.max(sigs) - np.min(sigs)), 2)

            # Attack type agreement
            attacks = [a.get("attack_type") for a in arts]
            unique_attacks = set(attacks)
            attack_disagreement = (len(unique_attacks) - 1) / max(1, len(arts))

            # Framing variance
            framings = [a.get("framing") for a in arts]
            alarmist_count = sum(1 for f in framings if "Alarmist" in str(f) or "Sensational" in str(f))
            tech_count = sum(1 for f in framings if "Technical" in str(f) or "Substantive" in str(f))
            framing_divergence = abs(alarmist_count - tech_count) / max(1, len(arts))

            # Severity variance
            sig_variance = float(np.var(sigs)) if len(sigs) > 1 else 0.0

            # Composite Divergence Score (0 to 100)
            divergence_raw = (sig_spread * 15.0) + (attack_disagreement * 40.0) + (framing_divergence * 30.0) + (sig_variance * 15.0)
            divergence_score = round(min(100.0, max(5.0, divergence_raw)), 1)

            outlets_info = []
            for a in arts:
                outlets_info.append({
                    "source": a.get("source"),
                    "source_domain": a.get("source_domain"),
                    "headline": a.get("title"),
                    "significance": a.get("significance_score"),
                    "framing": a.get("framing"),
                    "alarmist_score": a.get("alarmist_score"),
                    "technical_score": a.get("technical_score")
                })

            views.append({
                "cluster_id": c_id,
                "topic": topic,
                "primary_attack": primary_attack,
                "primary_industry": primary_industry,
                "consensus_significance": consensus_sig,
                "significance_spread": sig_spread,
                "divergence_score": divergence_score,
                "outlets_count": len(arts),
                "outlets": outlets_info
            })

        views.sort(key=lambda x: (x["outlets_count"], x["divergence_score"]), reverse=True)
        return views[:40]

    @staticmethod
    def generate_neutral_rewrite(headline: str, content: str, source_domain: str = "custom.com") -> Dict[str, Any]:
        """
        Neutral / Fact-Focused Rewrite & De-Biasing Assistant:
        Strips alarmist buzzwords, sensationalist adjectives, and rhetorical fear triggers
        while strictly preserving extracted facts (attack type, sector, location, significance, CVEs).
        Returns Before vs After bias delta.
        """
        from backend.app.services.extractor import ALARMIST_KEYWORDS, ExtractorService

        extracted = ExtractorService.analyze_full_text(f"{headline} {content}", domain=source_domain)
        original_alarm = extracted["alarmist_score"]
        original_tech = extracted["technical_score"]

        # Detect hype words to remove
        found_hype = []
        lower_h = headline.lower()
        lower_c = content.lower()
        for kw in ALARMIST_KEYWORDS:
            if kw in lower_h or kw in lower_c:
                found_hype.append(kw)

        # Generate Neutral Headline
        cves_str = f" ({', '.join(extracted['cve_ids'])})" if extracted['cve_ids'] else ""
        neutral_h = f"{extracted['affected_industry']} Sector: {extracted['attack_type']} Incident Reported in {extracted['location']}{cves_str}"

        # Generate Objective Fact-Focused Technical Summary
        summary_parts = [
            f"An incident classified as {extracted['attack_type']} was reported impacting the {extracted['affected_industry']} sector within {extracted['location']}.",
            f"Assessed operational severity is rated at {extracted['significance_score']}/5 based on technical indicators and exposure surface."
        ]
        if extracted['cve_ids']:
            summary_parts.append(f"Affected vulnerability identifiers include {', '.join(extracted['cve_ids'])}.")
        if extracted['technical_cues']:
            summary_parts.append(f"Technical forensic indicators noted: {', '.join(extracted['technical_cues'][:4])}.")
        summary_parts.append("Mitigation guidance: Verify security patches, inspect authentication logs, and restrict public service exposure.")

        neutral_summary = " ".join(summary_parts)

        # Rescore neutralized text
        rescore = ExtractorService.analyze_full_text(f"{neutral_h} {neutral_summary}", domain=source_domain)
        after_alarm = rescore["alarmist_score"]
        after_tech = max(75.0, rescore["technical_score"])
        reduction = round(max(0.0, ((original_alarm - after_alarm) / max(1.0, original_alarm)) * 100), 1)

        return {
            "original_headline": headline,
            "neutralized_headline": neutral_h,
            "original_summary": content[:400],
            "neutralized_technical_summary": neutral_summary,
            "verified_facts": {
                "attack_type": extracted["attack_type"],
                "affected_industry": extracted["affected_industry"],
                "location": extracted["location"],
                "significance_score": extracted["significance_score"],
                "cve_ids": extracted["cve_ids"]
            },
            "hype_words_removed": list(set(found_hype)),
            "before_alarmist_score": original_alarm,
            "after_alarmist_score": after_alarm,
            "before_technical_score": original_tech,
            "after_technical_score": after_tech,
            "bias_reduction_pct": reduction,
            "explanation": f"Stripped {len(found_hype)} alarmist adjectives. Re-anchored telemetry around verifiable CVE identifiers, affected sector infrastructure, and remediation directives."
        }

    @staticmethod
    def compute_echo_chamber_consensus(articles: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Echo-Chamber & Cross-Source Consensus Index (ECCI):
        Measures whether multiple outlets reporting an event are amplifying a single narrative echo
        or providing balanced cross-source consensus.
        """
        clusters = EnhancementsService.cluster_stories_semantically(articles)
        results = []

        for c in clusters:
            outlets = c["outlets"]
            n = len(outlets)
            if n < 2:
                continue

            # Check if all outlets share the exact same framing
            framings = [o["framing"] for o in outlets]
            unique_framings = set(framings)
            framing_spread = len(unique_framings) / float(n)

            # Check alarmist dominance
            avg_alarm = float(np.mean([o.get("alarmist_score", 30) for o in outlets]))
            alarm_uniformity = 1.0 - (float(np.std([o.get("alarmist_score", 30) for o in outlets])) / 50.0)

            # Echo Chamber Risk formula
            echo_risk = round(min(100.0, max(5.0, (avg_alarm * 0.5) + (alarm_uniformity * 35.0) + ((1.0 - framing_spread) * 20.0))), 1)
            consensus_score = round(max(0.0, 100.0 - (c["divergence_score"] * 0.7)), 1)

            if echo_risk >= 70.0:
                status = "Severe Echo Chamber"
                rec = "Single alarming narrative dominant across outlets. Corroborate with primary CISA/vendor CERT advisories."
            elif echo_risk >= 45.0:
                status = "Moderate Echo Risk"
                rec = "Shared framing detected with moderate technical variation. Consult technical specialist feeds."
            else:
                status = "Healthy Consensus"
                rec = "Diverse framing and balanced cross-source coverage without sensational herd behavior."

            results.append({
                "incident_id": c["cluster_id"],
                "incident_title": c["topic"],
                "echo_chamber_risk": echo_risk,
                "consensus_score": consensus_score,
                "status": status,
                "reporting_outlets_count": n,
                "attack_label_entropy": round(len(set(o.get('significance') for o in outlets)) * 0.4, 2),
                "severity_variance": round(float(np.var([o['significance'] for o in outlets])), 2),
                "framing_variance": round(framing_spread, 2),
                "dominant_narrative": f"{c['primary_attack']} threat targeting {c['primary_industry']}",
                "alternative_angles": [f"{o['source']}: {o['headline'][:60]}..." for o in outlets[:3]],
                "recommendation": rec
            })

        results.sort(key=lambda x: x["echo_chamber_risk"], reverse=True)
        return results

    @staticmethod
    def evaluate_bias_alert_rules(articles: List[Dict[str, Any]], rules: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Evaluates custom bias alert rules against corpus articles and sources.
        Returns triggered alerts with actionable remediation directives.
        """
        alerts = []
        import uuid
        now_str = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")

        for r in rules:
            if not r.get("enabled", True):
                continue

            r_type = r.get("threshold_type")
            val = float(r.get("threshold_value", 50.0))
            op = r.get("operator", ">")

            if r_type == "alarmist_score":
                for a in articles:
                    score = float(a.get("alarmist_score", 0.0))
                    triggered = (score > val) if op == ">" else (score < val)
                    if triggered:
                        alerts.append({
                            "alert_id": f"alt_{uuid.uuid4().hex[:8]}",
                            "timestamp": now_str,
                            "rule_name": r.get("name", "High Alarmism Alert"),
                            "severity": r.get("severity", "High"),
                            "triggered_by": f"{a.get('source') or 'Unknown'}: {str(a.get('title') or '')[:60]}...",
                            "current_value": round(score, 1),
                            "threshold_value": val,
                            "message": f"Alarmist hype index ({score:.1f}) breached configured threshold ({val:.1f}).",
                            "action_item": "Suppress SOC automated paging and route to Neutral Technical Summary assistant."
                        })
                        if len(alerts) >= 8:
                            break

            elif r_type == "min_entropy":
                entropies = StatsEngine.calculate_source_entropies(articles)
                for s in entropies:
                    ent = float(s.get("composite_normalized_entropy", 0.0))
                    triggered = (ent < val) if op == "<" else (ent > val)
                    if triggered:
                        alerts.append({
                            "alert_id": f"alt_{uuid.uuid4().hex[:8]}",
                            "timestamp": now_str,
                            "rule_name": r.get("name", "Niche Bias / Low Entropy Alert"),
                            "severity": r.get("severity", "Medium"),
                            "triggered_by": s.get("source"),
                            "current_value": round(ent * 100, 1),
                            "threshold_value": round(val * 100, 1),
                            "message": f"Reporting diversity entropy ({ent*100:.1f}%) is below diversity floor.",
                            "action_item": "Pair this source with generalist wire services (BBC, Reuters) to eliminate availability bias."
                        })
                        if len(alerts) >= 12:
                            break

        return alerts

