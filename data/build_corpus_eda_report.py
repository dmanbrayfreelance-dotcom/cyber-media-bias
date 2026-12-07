"""Regenerate data/processed/corpus_eda_report.json from the normalized corpus.

Usage (from repo root):  python data/build_corpus_eda_report.py
"""
import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "external" / "cybernews_structured_events_real.json"
NORM = ROOT / "data" / "processed" / "cybernews_normalized_events.json"
OUT = ROOT / "data" / "processed" / "corpus_eda_report.json"
REQUIRED = ["id", "title", "source", "source_domain", "url", "publication_date", "quarter",
            "attack_type", "affected_industry", "location", "country", "significance_score"]


def main() -> dict:
    raw = json.loads(RAW.read_text(encoding="utf-8"))
    recs = json.loads(NORM.read_text(encoding="utf-8"))
    report = {
        "raw_count": len(raw),
        "normalized_count": len(recs),
        "exact_duplicates_removed": len(raw) - len(recs),
        "unique_articles": len({r.get("article_key") or r["url"] for r in recs}),
        "unique_sources": len({r["source"] for r in recs}),
        "unique_source_domains": len({r["source_domain"] for r in recs}),
        "missing_required_fields": {f: sum(1 for r in recs if r.get(f) in (None, "")) for f in REQUIRED},
        "significance_distribution": {str(k): v for k, v in sorted(Counter(int(r["significance_score"]) for r in recs).items())},
        "quarters": dict(sorted(Counter(r["quarter"] for r in recs).items())),
        "attack_type_counts": dict(Counter(r["attack_type"] for r in recs).most_common()),
        "industry_counts": dict(Counter(r["affected_industry"] for r in recs).most_common()),
        "region_counts": dict(Counter(r["location"] for r in recs).most_common()),
        "top_15_sources": Counter(r["source"] for r in recs).most_common(15),
        "top_15_countries": Counter(r["country"] for r in recs).most_common(15),
        "sample_raw_attack_labels": Counter(r.get("raw_attack_type") for r in recs).most_common(15),
        "sample_raw_industry_labels": Counter(r.get("raw_industry") for r in recs).most_common(15),
    }
    OUT.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    return report


if __name__ == "__main__":
    r = main()
    print(f"normalized_count={r['normalized_count']} exact_duplicates_removed={r['exact_duplicates_removed']} unique_articles={r['unique_articles']}")
