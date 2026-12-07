"""Deduplicate and canonically normalize the owner-supplied CyberNews corpus.

Reads `data/external/cybernews_structured_events_real.json`, removes duplicate URLs,
normalizes attack types, affected industries, regions, display source names, and
calendar quarters, enriches title-level CVE/SSTI heuristics with explicit provenance,
and writes `data/processed/cybernews_normalized_events.json` plus a SHA-256
provenance report.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
from collections import Counter
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Tuple
from urllib.parse import urlparse

from backend.app.services.extractor import ExtractorService
from backend.app.services.ingestion import IngestionService

NORTH_AMERICA_TERMS = {
    "united states", "u.s.", "usa", "us", "canada", "mexico", "north america",
    "america", "washington", "washington d.c.", "new york", "california",
    "san francisco", "texas", "florida", "michigan", "virginia", "ohio", "georgia",
}
EUROPE_TERMS = {
    "united kingdom", "uk", "britain", "england", "scotland", "wales", "london",
    "ireland", "france", "paris", "germany", "berlin", "ukraine", "kyiv",
    "russia", "moscow", "spain", "italy", "netherlands", "poland", "sweden",
    "norway", "finland", "denmark", "switzerland", "belgium", "austria",
    "portugal", "greece", "czech", "czech republic", "romania", "estonia",
    "latvia", "lithuania", "europe", "european union", "eu", "baltic sea",
    "belarus", "hungary", "bulgaria",
}
ASIA_PACIFIC_TERMS = {
    "india", "mumbai", "delhi", "new delhi", "bengaluru", "bangalore",
    "hyderabad", "chennai", "china", "beijing", "shanghai", "hong kong",
    "australia", "sydney", "melbourne", "japan", "tokyo", "south korea",
    "seoul", "north korea", "pyongyang", "taiwan", "singapore", "vietnam",
    "indonesia", "malaysia", "thailand", "philippines", "pakistan",
    "bangladesh", "new zealand", "sri lanka", "asia", "southeast asia",
    "asia-pacific", "apac",
}
MIDDLE_EAST_TERMS = {
    "israel", "tel aviv", "iran", "tehran", "saudi arabia", "uae",
    "united arab emirates", "dubai", "qatar", "turkey", "egypt", "jordan",
    "kuwait", "oman", "bahrain", "iraq", "syria", "lebanon", "yemen",
    "middle east",
}
LATAM_TERMS = {
    "brazil", "sao paulo", "argentina", "colombia", "chile", "peru",
    "venezuela", "ecuador", "cuba", "costa rica", "panama",
    "latin america", "south america",
}
AFRICA_TERMS = {
    "nigeria", "zambia", "south africa", "kenya", "ghana", "ethiopia",
    "morocco", "algeria", "tunisia", "uganda", "tanzania", "africa",
}
IGNORED_GEO_TOKENS = {
    "", "global", "local", "multiple", "multiple countries", "unspecified",
    "none", "international", "worldwide", "unknown",
}


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


CONTENT_FIELDS = (
    "title", "url", "publication_date", "attack_type", "country",
    "affected_industry", "location", "significance_score", "source_domain",
)


def canonical_url_key(url: str) -> str:
    raw = (url or "").strip()
    if not raw:
        return ""
    parsed = urlparse(raw)
    host = (parsed.hostname or "").lower().removeprefix("www.")
    path = parsed.path.rstrip("/")
    query = f"?{parsed.query}" if parsed.query else ""
    return f"{host}{path}{query}" if host else raw.lower()


def normalize_attack_type(raw: str) -> str:
    s = (raw or "").strip().lower()
    if (
        not s
        or s in {"none", "unknown", "unspecified", "other/unknown", "other/unspecified", "none specified", "none of the above"}
        or "unspecified" in s
        or "not specified" in s
        or "no attack type" in s
        or "no specific attack" in s
        or "none explicitly" in s
        or "unknown attack" in s
    ):
        return "Unspecified"
    if "ransomware" in s or "extortion" in s:
        return "Ransomware"
    if "zero-day" in s or "0-day" in s:
        return "Zero-Day"
    if "supply chain" in s:
        return "Supply Chain"
    if "apt" in s or "advanced persistent" in s:
        return "APT"
    if "ddos" in s or "denial-of-service" in s:
        return "DDoS"
    if "insider" in s or "sabotage" in s:
        return "Insider Threat"
    if (
        "phishing" in s
        or "social engineering" in s
        or "business email compromise" in s
        or "bec" in s
        or "password attack" in s
        or "cyberstalking" in s
    ):
        return "Phishing"
    if "data breach" in s or "information disclosure" in s:
        return "Data Breach"
    if "malware" in s or "drive-by" in s or "cryptojacking" in s or "botnet" in s or "bots/" in s or "black hat seo" in s:
        return "Malware"
    if (
        "xss" in s
        or "sql injection" in s
        or "mitm" in s
        or "man-in-the-middle" in s
        or "bypass" in s
        or "bug" in s
        or "injection" in s
        or "misconfiguration" in s
        or "privilege escalation" in s
        or "ssrf" in s
        or "vulnerability" in s
        or "clickjacking" in s
        or "hijacking" in s
    ):
        return "Vulnerability"
    return "Unspecified"


def normalize_industry(raw: str) -> str:
    s = (raw or "").strip().lower()
    if not s or s in {"none", "global"}:
        return "Other / Unspecified"
    primary = s.split(",")[0].strip()
    if "information technology" in primary or "telecommunications" in primary:
        return "Technology & Software"
    if "government" in primary or "public administration" in primary:
        return "Government & Defense"
    if "financial" in primary:
        return "Finance & Banking"
    if "healthcare" in primary:
        return "Healthcare"
    if "manufacturing" in primary:
        return "Manufacturing"
    if "retail" in primary or "e-commerce" in primary:
        return "Retail & E-Commerce"
    if "energy" in primary or "critical infrastructure" in primary:
        return "Energy & Critical Infrastructure"
    if "education" in primary:
        return "Education"
    if "transportation" in primary:
        return "Transportation & Logistics"
    if "media" in primary:
        return "Media & Entertainment"
    return "Other / Unspecified"


def _matches_any_term(text: str, terms: set[str]) -> bool:
    for term in terms:
        pattern = rf"(?<![a-z0-9]){re.escape(term)}(?![a-z0-9])"
        if re.search(pattern, text):
            return True
    return False


def normalize_region(location_raw: str, country_raw: str) -> str:
    for candidate in (location_raw, country_raw):
        text = (candidate or "").strip().lower()
        if text in IGNORED_GEO_TOKENS:
            continue
        for region_name, lexicon in (
            ("North America", NORTH_AMERICA_TERMS),
            ("Europe", EUROPE_TERMS),
            ("Asia-Pacific", ASIA_PACIFIC_TERMS),
            ("Middle East", MIDDLE_EAST_TERMS),
            ("Latin America", LATAM_TERMS),
            ("Africa", AFRICA_TERMS),
        ):
            if _matches_any_term(text, lexicon):
                return region_name
    return "Global"


def derive_quarter(iso_date: str) -> str:
    try:
        dt = datetime.fromisoformat(iso_date.replace("Z", "+00:00"))
        q = (dt.month - 1) // 3 + 1
        return f"{dt.year}-Q{q}"
    except ValueError:
        return "Unknown"


def normalize_corpus(input_path: Path, output_path: Path, report_path: Path) -> Tuple[List[Dict[str, Any]], Dict[str, Any]]:
    raw_records = json.loads(input_path.read_text(encoding="utf-8"))
    # v2 (audit fix): one article can legitimately carry several distinct cyber events
    # (URL fragments "#0", "#1", ... with different labels). Only rows that are identical
    # on every content field are treated as verified duplicates. Events from the same
    # article share an ``article_key`` so model evaluation can split by article (no leakage).
    seen_content: set[tuple] = set()
    normalized: List[Dict[str, Any]] = []
    duplicate_count = 0

    for rec in raw_records:
        url = (rec.get("url") or "").strip()
        url_key = canonical_url_key(url)
        content_key = tuple(
            str(rec.get(k) or "").strip()
            for k in CONTENT_FIELDS
        )
        if content_key in seen_content:
            duplicate_count += 1
            continue
        seen_content.add(content_key)

        domain = IngestionService.normalize_domain(url or rec.get("source_domain", ""))
        source_name = IngestionService.get_source_name_from_domain(domain)
        title = (rec.get("title") or "").strip()
        pub_date = (rec.get("publication_date") or "").strip()
        quarter = derive_quarter(pub_date)
        attack_type = normalize_attack_type(rec.get("attack_type", ""))
        industry = normalize_industry(rec.get("affected_industry", ""))
        region = normalize_region(rec.get("location", ""), rec.get("country", ""))
        country = (rec.get("country") or "").strip() or "Global"
        ssti = ExtractorService.compute_ssti(title)
        cves = ExtractorService.extract_cves(title)

        try:
            sig = max(0, min(5, int(rec.get("significance_score", 0))))
        except (TypeError, ValueError):
            sig = 0

        normalized.append({
            "id": rec.get("id") or f"evt_{len(normalized) + 1}",
            "title": title,
            "source": source_name,
            "source_domain": domain,
            "url": url,
            "article_key": url_key or url,
            "publication_date": pub_date,
            "quarter": quarter,
            "attack_type": attack_type,
            "affected_industry": industry,
            "location": region,
            "country": country,
            "significance_score": sig,
            "framing": ssti["framing"],
            "alarmist_score": ssti["alarmist_score"],
            "technical_score": ssti["technical_score"],
            "cve_ids": cves,
            "summary": title,
            "sentiment_score": ssti["sentiment_score"],
            "language": "en",
            "raw_attack_type": rec.get("attack_type", ""),
            "raw_industry": rec.get("affected_industry", ""),
            "raw_location": rec.get("location", ""),
            "data_provenance": "CyberNewsDataURLs.xlsx (DrSufi/CyberNewsBias; exact duplicates removed & canonically normalized)",
            "scoring_method": "heuristic_rubric_on_title",
        })

    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(normalized, indent=2, ensure_ascii=False), encoding="utf-8")

    dates = sorted(r["publication_date"] for r in normalized if r["publication_date"])
    report = {
        "input_file": str(input_path),
        "input_sha256": sha256_file(input_path),
        "output_file": str(output_path),
        "output_sha256": sha256_file(output_path),
        "raw_record_count": len(raw_records),
        "exact_duplicates_removed": duplicate_count,
        "deduplication_rule": "identical on all content fields: " + ", ".join(CONTENT_FIELDS),
        "unique_articles": len({r["article_key"] for r in normalized}),
        "normalized_record_count": len(normalized),
        "unique_source_domains": len({r["source_domain"] for r in normalized}),
        "date_range": {"min": dates[0] if dates else None, "max": dates[-1] if dates else None},
        "quarters": dict(sorted(Counter(r["quarter"] for r in normalized).items())),
        "attack_type_counts": dict(Counter(r["attack_type"] for r in normalized).most_common()),
        "industry_counts": dict(Counter(r["affected_industry"] for r in normalized).most_common()),
        "region_counts": dict(Counter(r["location"] for r in normalized).most_common()),
        "notes": [
            "Structured labels (attack_type, affected_industry, location, country, significance_score, publication_date, source_domain) come from the owner-supplied CyberNewsDataURLs.xlsx workbook and are canonically mapped.",
            "Framing, alarmist_score, technical_score, sentiment_score, and cve_ids are derived deterministically from article titles via ExtractorService heuristics because full article body text is not present in the workbook.",
        ],
    }
    report_path.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    return normalized, report


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", type=Path, default=Path("data/external/cybernews_structured_events_real.json"))
    parser.add_argument("--output", type=Path, default=Path("data/processed/cybernews_normalized_events.json"))
    parser.add_argument("--report", type=Path, default=Path("data/processed/corpus_provenance_report.json"))
    args = parser.parse_args()
    _, report = normalize_corpus(args.input, args.output, args.report)
    print(json.dumps({
        "raw": report["raw_record_count"],
        "duplicates_removed": report["exact_duplicates_removed"],
        "unique_articles": report["unique_articles"],
        "normalized": report["normalized_record_count"],
        "sources": report["unique_source_domains"],
        "quarters": report["quarters"],
    }, indent=2))


if __name__ == "__main__":
    main()
