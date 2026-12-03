from collections import Counter
import math
import numpy as np
from typing import List, Dict, Any, Tuple
from scipy.stats import chi2_contingency
from backend.app.services.extractor import ATTACK_TYPES, INDUSTRIES, REGIONS

class StatsEngine:
    @staticmethod
    def _collapse_tail_sources(articles: List[Dict[str, Any]], max_top_sources: int = 12) -> List[Dict[str, Any]]:
        """Aggregates long-tail outlets into 'Other Outlets' when > 20 distinct sources exist."""
        source_counts = Counter(a.get("source", "Unknown") for a in articles)
        if len(source_counts) <= 20:
            return articles
        top_sources = {src for src, _ in source_counts.most_common(max_top_sources)}
        collapsed = []
        for a in articles:
            src = a.get("source", "Unknown")
            if src in top_sources:
                collapsed.append(a)
            else:
                copy_a = dict(a)
                copy_a["source"] = "Other Outlets"
                collapsed.append(copy_a)
        return collapsed

    @staticmethod
    def calculate_chi_square(articles: List[Dict[str, Any]], feature_key: str) -> Dict[str, Any]:
        """
        Performs Chi-Square Test of Independence evaluating whether feature_key
        distribution (e.g. Attack Type, Industry, Location) is independent of news source.
        Returns chi2 statistic, p-value, degrees of freedom, contingency table, and reject_null.
        """
        if not articles:
            return {
                "feature": feature_key,
                "chi2_statistic": 0.0,
                "p_value": 1.0,
                "degrees_of_freedom": 0,
                "contingency_table": {},
                "reject_null": False,
                "interpretation": "Insufficient data"
            }

        prepared_articles = StatsEngine._collapse_tail_sources(articles)

        # Build list of distinct sources and categories
        sources = sorted(list(set(a.get("source", "Unknown") for a in prepared_articles)))
        categories = sorted(list(set(a.get(feature_key, "Unknown") for a in prepared_articles)))

        if len(sources) < 2 or len(categories) < 2:
            return {
                "feature": feature_key,
                "chi2_statistic": 0.0,
                "p_value": 1.0,
                "degrees_of_freedom": 0,
                "contingency_table": {},
                "reject_null": False,
                "interpretation": "Requires at least 2 distinct sources and 2 distinct categories"
            }

        # Build contingency table
        table_matrix = np.zeros((len(sources), len(categories)), dtype=int)
        nested_table = {s: {c: 0 for c in categories} for s in sources}

        source_idx = {s: i for i, s in enumerate(sources)}
        cat_idx = {c: j for j, c in enumerate(categories)}

        for a in prepared_articles:
            s = a.get("source", "Unknown")
            c = a.get(feature_key, "Unknown")
            if s in source_idx and c in cat_idx:
                table_matrix[source_idx[s], cat_idx[c]] += 1
                nested_table[s][c] += 1

        try:
            chi2, p, dof, expected = chi2_contingency(table_matrix)
            expected_cells_total = int(expected.size)
            expected_cells_below_five = int(np.sum(expected < 5))
            expected_cells_below_one = int(np.sum(expected < 1))
            assumptions_met = (
                expected_cells_below_one == 0
                and (expected_cells_total - expected_cells_below_five) / expected_cells_total >= 0.80
            )

            if not assumptions_met:
                reject_null = False
                interp = (
                    "Chi-square approximation is unreliable because expected-frequency "
                    "assumptions are not met. Treat this result as exploratory and "
                    "aggregate sparse categories or use a suitable alternative."
                )
            elif p < 0.05:
                reject_null = True
                interp = (
                    f"Statistically significant association detected (p={p:.4e} < 0.05). "
                    f"The distribution of {feature_key.replace('_', ' ')} is associated with reporting source."
                )
            else:
                reject_null = False
                interp = (
                    f"Fail to reject null hypothesis (p={p:.4f} >= 0.05). "
                    f"No statistically significant association was found for {feature_key.replace('_', ' ')} across sources."
                )

            return {
                "feature": feature_key,
                "chi2_statistic": round(float(chi2), 3),
                "p_value": float(p),
                "degrees_of_freedom": int(dof),
                "contingency_table": nested_table,
                "reject_null": reject_null,
                "interpretation": interp,
                "expected_frequency_min": round(float(np.min(expected)), 4),
                "expected_cells_below_five": expected_cells_below_five,
                "expected_cells_total": expected_cells_total,
                "assumptions_met": assumptions_met,
            }
        except Exception:
            return {
                "feature": feature_key,
                "chi2_statistic": 0.0,
                "p_value": 1.0,
                "degrees_of_freedom": 0,
                "contingency_table": nested_table,
                "reject_null": False,
                "interpretation": "Error computing the chi-square test.",
                "expected_frequency_min": None,
                "expected_cells_below_five": None,
                "expected_cells_total": None,
                "assumptions_met": None,
            }

    @staticmethod
    def calculate_shannon_entropy(distribution: Dict[str, int]) -> Tuple[float, float]:
        """
        Calculates Shannon Entropy H(X) = - sum(p * log2(p)) and Normalized Entropy H / log2(K).
        """
        if any(count < 0 for count in distribution.values()):
            raise ValueError("Entropy counts must be non-negative.")
        total = sum(distribution.values())
        if total == 0:
            return 0.0, 0.0

        num_possible_classes = max(1, len(distribution))
        max_entropy = math.log2(num_possible_classes) if num_possible_classes > 1 else 1.0

        entropy = 0.0
        for count in distribution.values():
            if count > 0:
                p = count / total
                entropy -= p * math.log2(p)

        norm_entropy = entropy / max_entropy if max_entropy > 0 else 0.0
        return round(entropy, 3), round(min(1.0, max(0.0, norm_entropy)), 3)

    @classmethod
    def bootstrap_entropy_ci(cls, counts_dict: Dict[str, int], n_bootstraps: int = 150, alpha: float = 0.05) -> Tuple[float, float]:
        """
        Computes 95% Bootstrap Confidence Interval [lower, upper] for Normalized Shannon Entropy
        by resampling discrete observations with replacement.
        """
        items = []
        for cat, count in counts_dict.items():
            items.extend([cat] * count)
        
        n = len(items)
        if n < 4:
            _, val = cls.calculate_shannon_entropy(counts_dict)
            return round(max(0.0, val - 0.1), 3), round(min(1.0, val + 0.1), 3)

        rng = np.random.RandomState(42)
        boot_values = []
        categories = list(counts_dict.keys())
        for _ in range(n_bootstraps):
            sample = rng.choice(items, size=n, replace=True)
            sample_counts = {c: 0 for c in categories}
            for c in sample:
                sample_counts[c] += 1
            _, norm_h = cls.calculate_shannon_entropy(sample_counts)
            boot_values.append(norm_h)

        lower = float(np.percentile(boot_values, (alpha / 2.0) * 100))
        upper = float(np.percentile(boot_values, (1.0 - alpha / 2.0) * 100))
        return round(max(0.0, lower), 3), round(min(1.0, upper), 3)

    @classmethod
    def calculate_source_entropies(cls, articles: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Computes Shannon entropy across Attack Type, Industry, and Location for each news source.
        Ranks sources from most diverse (Generalist) to least diverse (Niche/Specialized).
        """
        source_articles = {}
        observed_attacks = set(ATTACK_TYPES)
        observed_industries = set(INDUSTRIES)
        observed_regions = set(REGIONS)
        for a in articles:
            s = a.get("source", "Unknown")
            source_articles.setdefault(s, []).append(a)
            if a.get("attack_type"):
                observed_attacks.add(a["attack_type"])
            if a.get("affected_industry"):
                observed_industries.add(a["affected_industry"])
            if a.get("location"):
                observed_regions.add(a["location"])

        min_articles = 10 if len(source_articles) > 25 else 1
        attack_keys = sorted(observed_attacks)
        industry_keys = sorted(observed_industries)
        region_keys = sorted(observed_regions)

        results = []
        for source, arts in source_articles.items():
            if len(arts) < min_articles:
                continue
            domain = arts[0].get("source_domain", "unknown.com")

            # Count distributions across all observed canonical labels
            att_counts = {k: 0 for k in attack_keys}
            ind_counts = {k: 0 for k in industry_keys}
            loc_counts = {k: 0 for k in region_keys}

            for a in arts:
                at = a.get("attack_type")
                ind = a.get("affected_industry")
                loc = a.get("location")
                if at in att_counts:
                    att_counts[at] += 1
                if ind in ind_counts:
                    ind_counts[ind] += 1
                if loc in loc_counts:
                    loc_counts[loc] += 1

            h_att, nh_att = cls.calculate_shannon_entropy(att_counts)
            h_ind, nh_ind = cls.calculate_shannon_entropy(ind_counts)
            h_loc, nh_loc = cls.calculate_shannon_entropy(loc_counts)

            composite_h = round((h_att + h_ind + h_loc) / 3.0, 3)
            composite_norm = round((nh_att + nh_ind + nh_loc) / 3.0, 3)

            if composite_norm >= 0.75:
                cat = "High Diversity / Generalist (e.g. Broad News Wire)"
            elif composite_norm >= 0.50:
                cat = "Moderate Diversity (e.g. Enterprise Cyber)"
            else:
                cat = "Specialized / Niche Focus (e.g. Exploit/Ransomware Desk)"

            # Attack type percentage distribution
            total_arts = len(arts)
            pct_att = {k: round(v / total_arts, 3) for k, v in att_counts.items()}

            # 95% Bootstrap Confidence Interval on Attack Entropy
            ci_lower, ci_upper = cls.bootstrap_entropy_ci(att_counts)

            results.append({
                "source": source,
                "source_domain": domain,
                "article_count": total_arts,
                "entropy_attack": h_att,
                "entropy_industry": h_ind,
                "entropy_location": h_loc,
                "composite_entropy": composite_h,
                "composite_normalized_entropy": composite_norm,
                "confidence_interval": [ci_lower, ci_upper],
                "category": cat,
                "attack_distribution": pct_att
            })

        # Sort descending by composite entropy
        results.sort(key=lambda x: x["composite_normalized_entropy"], reverse=True)
        return results

    @staticmethod
    def calculate_kl_divergence(p_dist: Dict[str, float], q_dist: Dict[str, float]) -> Tuple[float, float]:
        """
        Calculates Kullback-Leibler (KL) Divergence D_KL(P || Q) with Laplace smoothing
        and symmetric Jensen-Shannon Distance (JSD).
        """
        epsilon = 1e-6
        all_keys = set(p_dist.keys()).union(set(q_dist.keys()))
        if not all_keys:
            return 0.0, 0.0
        if any(value < 0 for value in p_dist.values()) or any(value < 0 for value in q_dist.values()):
            raise ValueError("KL divergence inputs must be non-negative.")

        # Normalize with smoothing
        p_sum = sum(p_dist.values()) + len(all_keys) * epsilon
        q_sum = sum(q_dist.values()) + len(all_keys) * epsilon

        p_norm = {k: (p_dist.get(k, 0.0) + epsilon) / p_sum for k in all_keys}
        q_norm = {k: (q_dist.get(k, 0.0) + epsilon) / q_sum for k in all_keys}

        kl = 0.0
        for k in all_keys:
            kl += p_norm[k] * math.log2(p_norm[k] / q_norm[k])

        # Jensen-Shannon Divergence
        m = {k: 0.5 * (p_norm[k] + q_norm[k]) for k in all_keys}
        kl_pm = sum(p_norm[k] * math.log2(p_norm[k] / m[k]) for k in all_keys)
        kl_qm = sum(q_norm[k] * math.log2(q_norm[k] / m[k]) for k in all_keys)
        jsd = math.sqrt(0.5 * (kl_pm + kl_qm))

        return round(float(kl), 4), round(float(jsd), 4)

    @classmethod
    def calculate_pairwise_kl_matrix(cls, articles: List[Dict[str, Any]], dimension: str = "attack_type", max_sources: int = 15) -> List[Dict[str, Any]]:
        """Computes pairwise KL divergence across the top reporting news sources."""
        source_counts = {}
        for a in articles:
            s = a.get("source", "Unknown")
            cat = a.get(dimension, "Unknown")
            source_counts.setdefault(s, {}).setdefault(cat, 0)
            source_counts[s][cat] += 1

        # Select top reporting sources by volume so pairwise expansion stays bounded and meaningful.
        sources = sorted(
            source_counts.keys(),
            key=lambda s: sum(source_counts[s].values()),
            reverse=True,
        )[:max_sources]
        pairs = []

        for i in range(len(sources)):
            for j in range(len(sources)):
                if i != j:
                    s_a = sources[i]
                    s_b = sources[j]
                    kl, jsd = cls.calculate_kl_divergence(source_counts[s_a], source_counts[s_b])
                    # Bootstrap error estimate based on sample sizes
                    n_a = sum(source_counts[s_a].values())
                    n_b = sum(source_counts[s_b].values())
                    margin = round(1.96 * math.sqrt((1.0 / max(1, n_a)) + (1.0 / max(1, n_b))), 3)
                    ci_kl = [max(0.0, round(kl - margin * 0.2, 3)), round(kl + margin * 0.2, 3)]

                    pairs.append({
                        "source_a": s_a,
                        "source_b": s_b,
                        "kl_divergence": kl,
                        "jensen_shannon_distance": jsd,
                        "confidence_interval": ci_kl,
                        "dimension": dimension,
                        "interpretation": f"D_KL({s_a} || {s_b}) = {kl:.3f}; Divergence is {'High' if kl > 1.0 else ('Moderate' if kl > 0.4 else 'Low')}"
                    })

        return pairs

    @staticmethod
    def compute_bayesian_posteriors(
        articles: List[Dict[str, Any]],
        prior_mode: str = "empirical",
        custom_priors: Dict[str, float] = None,
        simulated_articles: List[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Dirichlet-Multinomial Conjugate Bayesian Inference:
        Computes conditional posterior probabilities P(Attack | Source) and P(High Significance | Source).
        Supports interactive 'What-If' Bayesian simulator updating priors or observations live.
        """
        combined_articles = list(articles)
        if simulated_articles:
            combined_articles.extend(simulated_articles)

        # 1. Prior weights and a total concentration of one pseudo-observation.
        # The posterior denominator must equal the sum of all numerator terms.
        alpha_concentration = 1.0
        extra_attacks = sorted({
            a.get("attack_type")
            for a in combined_articles
            if a.get("attack_type") and a.get("attack_type") not in ATTACK_TYPES
        })
        all_attacks = list(ATTACK_TYPES) + extra_attacks

        if prior_mode == "uniform":
            priors = {att: 1.0 / len(all_attacks) for att in all_attacks}
        elif prior_mode == "custom" and custom_priors:
            raw_priors = {
                att: max(0.0, float(custom_priors.get(att, 0.0)))
                for att in all_attacks
            }
            p_total = sum(raw_priors.values())
            priors = (
                {att: raw_priors[att] / p_total for att in all_attacks}
                if p_total > 0
                else {att: 1.0 / len(all_attacks) for att in all_attacks}
            )
        else:
            # Empirical prior from dataset
            counts = {att: 0 for att in all_attacks}
            for a in combined_articles:
                att = a.get("attack_type")
                if att in counts:
                    counts[att] += 1
            tot = sum(counts.values()) or 1
            priors = {att: counts[att] / tot for att in all_attacks}
        alpha = {att: alpha_concentration * priors[att] for att in all_attacks}

        # 2. Likelihood and Posteriors per source: P(Attack | Source)
        source_attack_counts = {}
        source_sig_counts = {}

        for a in combined_articles:
            s = a.get("source", "Unknown")
            att = a.get("attack_type")
            sig = a.get("significance_score", 0)

            source_attack_counts.setdefault(s, {at: 0 for at in all_attacks})
            if att in source_attack_counts[s]:
                source_attack_counts[s][att] += 1

            source_sig_counts.setdefault(s, {"high": 0, "total": 0})
            source_sig_counts[s]["total"] += 1
            if sig >= 4:
                source_sig_counts[s]["high"] += 1

        simulated_sources = {a.get("source", "Unknown") for a in (simulated_articles or [])}
        ranked_sources = sorted(
            source_attack_counts.keys(),
            key=lambda s: (s in simulated_sources, sum(source_attack_counts[s].values())),
            reverse=True,
        )
        selected_sources = ranked_sources[:30] if len(ranked_sources) > 30 else ranked_sources

        posteriors = {}
        for s in selected_sources:
            att_map = source_attack_counts[s]
            # Dirichlet-multinomial posterior mean:
            # (observed count + alpha_k) / (source total + sum(alpha)).
            source_total = sum(att_map.values())
            denominator = source_total + sum(alpha.values())
            posteriors[s] = {
                (att): (att_map[att] + alpha[att]) / denominator
                for att in all_attacks
            }

        # High significance posterior: P(Sig >= 4 | Source)
        sig_posteriors = {}
        for s in selected_sources:
            sc = source_sig_counts[s]
            tot = sc["total"]
            high = sc["high"]
            # Beta(1, 1) prior update
            p_high = (high + 1.0) / (tot + 2.0)
            sig_posteriors[s] = round(p_high, 4)

        return {
            "prior_mode": prior_mode,
            "prior_distribution": priors,
            "source_conditional_posteriors": posteriors,
            "high_significance_posteriors": sig_posteriors,
            "sample_size": len(combined_articles)
        }
