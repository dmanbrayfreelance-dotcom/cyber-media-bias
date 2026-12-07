"""Same-incident source matching and dataset-driven regional narrative gaps.

Lightweight, CPU-only and fully derived from the genuine corpus:

* TF-IDF headline vectors + cosine similarity
* publication-date proximity (when a date is known)
* attack type / industry / region agreement

High reporting diversity (entropy) describes breadth of coverage. It is NOT a measure of
factual accuracy or neutrality, and every response says so.
"""
from __future__ import annotations

import re
from collections import Counter, defaultdict
from datetime import datetime
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer

DIVERSITY_NOTE = (
    "Sources are matched by headline similarity, date proximity and attribute agreement. "
    "High reporting diversity means broad coverage, not factual accuracy or neutrality."
)
SAME_INCIDENT_SIM = 0.45
RELATED_SIM = 0.25

# Outlet home region: from the domain's country-code TLD, or a short list of well-known outlet
# headquarters. Anything else is reported as "Unknown" rather than guessed.
_TLD_REGION = {
    "uk": ("Europe", "United Kingdom"), "ie": ("Europe", "Ireland"), "de": ("Europe", "Germany"),
    "fr": ("Europe", "France"), "eu": ("Europe", "EU"), "in": ("Asia-Pacific", "India"),
    "au": ("Asia-Pacific", "Australia"), "sg": ("Asia-Pacific", "Singapore"), "jp": ("Asia-Pacific", "Japan"),
    "ca": ("North America", "Canada"), "za": ("Africa", "South Africa"), "ng": ("Africa", "Nigeria"),
    "ae": ("Middle East", "UAE"), "il": ("Middle East", "Israel"),
}
_KNOWN_HQ = {
    "ndtv.com": ("Asia-Pacific", "India"), "indiatimes.com": ("Asia-Pacific", "India"), "livemint.com": ("Asia-Pacific", "India"),
    "thehindu.com": ("Asia-Pacific", "India"), "hindustantimes.com": ("Asia-Pacific", "India"), "scmp.com": ("Asia-Pacific", "Hong Kong"),
    "bbc.com": ("Europe", "United Kingdom"), "theguardian.com": ("Europe", "United Kingdom"), "thestack.technology": ("Europe", "United Kingdom"),
    "theregister.com": ("Europe", "United Kingdom"), "reuters.com": ("Europe", "United Kingdom"),
    "cnn.com": ("North America", "United States"), "foxnews.com": ("North America", "United States"), "wsj.com": ("North America", "United States"),
    "cnbc.com": ("North America", "United States"), "nytimes.com": ("North America", "United States"), "washingtonpost.com": ("North America", "United States"),
    "cbsnews.com": ("North America", "United States"), "nbcnews.com": ("North America", "United States"), "usatoday.com": ("North America", "United States"),
    "msn.com": ("North America", "United States"), "yahoo.com": ("North America", "United States"), "marketwatch.com": ("North America", "United States"),
    "securityweek.com": ("North America", "United States"), "darkreading.com": ("North America", "United States"),
    "cybersecuritydive.com": ("North America", "United States"), "nextgov.com": ("North America", "United States"),
    "benzinga.com": ("North America", "United States"), "seekingalpha.com": ("North America", "United States"),
    "thehackernews.com": ("Asia-Pacific", "India"), "aljazeera.com": ("Middle East", "Qatar"),
}


def outlet_region(domain: str) -> Tuple[str, str]:
    d = (domain or "").lower().removeprefix("www.")
    for known, reg in _KNOWN_HQ.items():
        if d == known or d.endswith("." + known):
            return reg
    tld = d.rsplit(".", 1)[-1] if "." in d else ""
    return _TLD_REGION.get(tld, ("Unknown", "Unknown"))


def _parse_date(value: Optional[str]) -> Optional[datetime]:
    if not value:
        return None
    try:
        return datetime.fromisoformat(str(value).replace("Z", "+00:00")).replace(tzinfo=None)
    except ValueError:
        return None


class IncidentMatcher:
    def __init__(self) -> None:
        self._key: Optional[int] = None
        self._vec: Optional[TfidfVectorizer] = None
        self._X = None
        self._articles: List[Dict[str, Any]] = []
        self._dates: List[Optional[datetime]] = []
        self._gaps_cache: Optional[List[Dict[str, Any]]] = None

    def _ensure_index(self, articles: List[Dict[str, Any]]) -> None:
        if self._key == len(articles) and self._X is not None:
            return
        titles = [str(a.get("title") or "") for a in articles]
        self._vec = TfidfVectorizer(stop_words="english", ngram_range=(1, 2), min_df=1, sublinear_tf=True)
        self._X = self._vec.fit_transform(titles)
        self._articles = articles
        self._dates = [_parse_date(a.get("publication_date")) for a in articles]
        self._key = len(articles)
        self._gaps_cache = None

    # ------------------------------------------------------------- incident matching
    def find_matches(
        self,
        articles: List[Dict[str, Any]],
        query_title: str,
        publication_date: Optional[str] = None,
        attack_type: Optional[str] = None,
        affected_industry: Optional[str] = None,
        location: Optional[str] = None,
        exclude_source: Optional[str] = None,
        exclude_id: Optional[str] = None,
        window_days: int = 7,
        top_k: int = 6,
        source_entropies: Optional[List[Dict[str, Any]]] = None,
    ) -> Dict[str, Any]:
        self._ensure_index(articles)
        assert self._vec is not None
        q = self._vec.transform([query_title or ""])
        sims = (self._X @ q.T).toarray().ravel()
        qdate = _parse_date(publication_date)
        ent_map = {str(s.get("source_domain")): s for s in (source_entropies or [])}
        excl = (exclude_source or "").lower()

        best_per_source: Dict[str, Dict[str, Any]] = {}
        for i in np.argsort(sims)[::-1][:400]:
            sim = float(sims[i])
            if sim < RELATED_SIM:
                break
            a = self._articles[i]
            if exclude_id and str(a.get("id")) == str(exclude_id):
                continue
            dom = str(a.get("source_domain") or "")
            if excl and (dom.lower() == excl or str(a.get("source", "")).lower() == excl):
                continue
            ddays = None
            date_score = 0.5  # neutral when the query date is unknown
            if qdate and self._dates[i]:
                ddays = abs((self._dates[i] - qdate).days)
                if ddays > window_days:
                    continue
                date_score = 1.0 - ddays / max(1, window_days)
            attr_hits = sum([
                bool(attack_type) and a.get("attack_type") == attack_type,
                bool(affected_industry) and a.get("affected_industry") == affected_industry,
                bool(location) and a.get("location") == location,
            ])
            n_attr = sum(bool(x) for x in (attack_type, affected_industry, location)) or 1
            score = 0.6 * sim + 0.2 * date_score + 0.2 * (attr_hits / n_attr)
            match_type = "same_incident" if sim >= SAME_INCIDENT_SIM else "closely_related"
            item = {
                "source": a.get("source"),
                "source_domain": dom,
                "title": a.get("title"),
                "url": a.get("url"),
                "publication_date": a.get("publication_date"),
                "days_apart": ddays,
                "headline_cosine_similarity": round(sim, 3),
                "attribute_matches": f"{attr_hits}/{n_attr}",
                "match_score": round(score, 3),
                "match_type": match_type,
                "attack_type": a.get("attack_type"),
                "affected_industry": a.get("affected_industry"),
                "location": a.get("location"),
                "significance_score": a.get("significance_score"),
                "source_normalized_entropy": (ent_map.get(dom) or {}).get("composite_normalized_entropy"),
            }
            prev = best_per_source.get(dom)
            if prev is None or item["match_score"] > prev["match_score"]:
                best_per_source[dom] = item

        matches = sorted(best_per_source.values(), key=lambda m: m["match_score"], reverse=True)[:top_k]
        if not matches:
            return {
                "status": "no_matching_incident",
                "message": "No other source in the corpus reported a sufficiently similar incident "
                           f"(headline cosine >= {RELATED_SIM}{f', within {window_days} days' if qdate else ''}).",
                "matches": [],
                "method": "TF-IDF headline cosine + date proximity + attack/industry/region agreement",
                "note": DIVERSITY_NOTE,
            }
        return {
            "status": "ok",
            "same_incident_count": sum(m["match_type"] == "same_incident" for m in matches),
            "matches": matches,
            "scoring": "0.6 * headline_cosine + 0.2 * date_proximity + 0.2 * attribute_agreement",
            "thresholds": {"same_incident_cosine": SAME_INCIDENT_SIM, "related_cosine": RELATED_SIM, "window_days": window_days if qdate else None},
            "method": "TF-IDF headline cosine + date proximity + attack/industry/region agreement",
            "note": DIVERSITY_NOTE,
        }

    # ------------------------------------------------------------- regional narrative gaps
    def regional_narrative_gaps(self, articles: List[Dict[str, Any]], top_n: int = 10, window_days: int = 3) -> List[Dict[str, Any]]:
        """Clusters the same incident across outlets from different home regions and compares coverage."""
        self._ensure_index(articles)
        if self._gaps_cache is not None:
            return self._gaps_cache[:top_n]
        n = len(self._articles)
        order = sorted(range(n), key=lambda i: self._dates[i] or datetime.min)
        parent = list(range(n))

        def find(x: int) -> int:
            while parent[x] != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            return x

        j0 = 0
        for pos, i in enumerate(order):
            di = self._dates[i]
            if di is None:
                continue
            while j0 < pos and self._dates[order[j0]] is not None and (di - self._dates[order[j0]]).days > window_days:
                j0 += 1
            window = order[j0:pos]
            if not window:
                continue
            sims = (self._X[window] @ self._X[i].T).toarray().ravel()
            for k, s in zip(window, sims, strict=True):
                if s >= SAME_INCIDENT_SIM and self._articles[k].get("source_domain") != self._articles[i].get("source_domain"):
                    parent[find(k)] = find(i)

        clusters: Dict[int, List[int]] = defaultdict(list)
        for i in range(n):
            clusters[find(i)].append(i)

        incidents = []
        for members in clusters.values():
            if len(members) < 2:
                continue
            by_region: Dict[str, List[Dict[str, Any]]] = defaultdict(list)
            for m in members:
                a = self._articles[m]
                reg, _ = outlet_region(str(a.get("source_domain")))
                if reg != "Unknown":
                    by_region[reg].append(a)
            if len(by_region) < 2:
                continue
            region_stats = {}
            for reg, arts in by_region.items():
                region_stats[reg] = {
                    "outlets": sorted({str(a.get("source")) for a in arts}),
                    "events": len(arts),
                    "mean_significance": round(float(np.mean([float(a.get("significance_score", 0)) for a in arts])), 2),
                    "mean_alarmist_score": round(float(np.mean([float(a.get("alarmist_score", 0)) for a in arts])), 1),
                    "attack_type_labels": dict(Counter(str(a.get("attack_type")) for a in arts)),
                    "example_headline": str(arts[0].get("title")),
                }
            sig_vals = [v["mean_significance"] for v in region_stats.values()]
            alarm_vals = [v["mean_alarmist_score"] for v in region_stats.values()]
            labels = Counter(str(self._articles[m].get("attack_type")) for m in members)
            label_disagreement = 1.0 - labels.most_common(1)[0][1] / len(members)
            sig_gap = max(sig_vals) - min(sig_vals)
            alarm_gap = max(alarm_vals) - min(alarm_vals)
            gap_score = round(100 * (0.4 * min(1.0, sig_gap / 4.0) + 0.3 * label_disagreement + 0.3 * min(1.0, alarm_gap / 100.0)), 1)
            dates = sorted(str(self._articles[m].get("publication_date"))[:10] for m in members)
            incidents.append({
                "incident_id": f"inc_{min(members)}",
                "representative_title": str(self._articles[members[0]].get("title")),
                "first_reported": dates[0],
                "last_reported": dates[-1],
                "events": len(members),
                "outlet_regions": region_stats,
                "significance_gap": round(sig_gap, 2),
                "attack_label_disagreement": round(label_disagreement, 2),
                "alarmism_gap": round(alarm_gap, 1),
                "narrative_gap_score": gap_score,
            })
        incidents.sort(key=lambda x: (x["narrative_gap_score"], x["events"]), reverse=True)
        self._gaps_cache = incidents
        return incidents[:top_n]

    def regional_gap_summary(self, articles: List[Dict[str, Any]]) -> Dict[str, Any]:
        incidents = self.regional_narrative_gaps(articles, top_n=10)
        return {
            "incidents_compared": len(self._gaps_cache or []),
            "incidents": incidents,
            "method": (
                "Same incident = headline TF-IDF cosine >= 0.45 within 3 days from different outlets (union-find). "
                "Outlet home region from country-code TLD or known headquarters; unknown outlets excluded. "
                "Gap score = 100 x (0.4 x significance gap/4 + 0.3 x attack-label disagreement + 0.3 x alarmism gap/100)."
            ),
            "note": "Derived only from the genuine corpus. A gap shows different coverage, not which outlet is correct.",
        }


incident_matcher = IncidentMatcher()


def clean_query(text: str) -> str:
    return re.sub(r"\s+", " ", text or "").strip()[:500]
