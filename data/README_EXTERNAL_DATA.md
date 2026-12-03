# External Dataset Workflow & Provenance

`data/processed/cybernews_normalized_events.json` is the active canonical corpus (**8,947** URL-deduplicated records across **144** source domains / 143 display sources and **5** quarters `2023-Q4` through `2024-Q4`, spanning `2023-10-03T22:09:01Z` through `2024-12-10T03:47:21Z`), produced deterministically from the owner-supplied `CyberNewsDataURLs.xlsx` (`9,314` raw rows; `367` canonical URL duplicates removed) via `data/import_user_workbook.py` and `data/normalize_real_corpus.py`.

## Verification Artifacts
- SHA-256 provenance & counts: `data/processed/corpus_provenance_report.json`
- Exploratory data analysis & missingness check: `data/processed/corpus_eda_report.json`
- Official reference repository: `https://github.com/DrSufi/CyberNews` (`CyberNews.xlsx` 422,712 bytes; `crd69_cybersDatav2.xlsx` 1,263,794 bytes; repository currently has `license: None`, no `README.md`/`LICENSE` file). Used strictly for academic non-commercial research reproduction.
- Scope limitation: The workbook provides headlines, URLs, publication dates, source domains, attack types, affected industries, locations/countries, and 0–5 significance ratings, **not** full article body text.

## Synthetic Fixture Separation
- `data/processed/structured_cyber_events.json` (141 deterministic synthetic records from `data/generate_seed_data.py`) is **not** used as the empirical corpus and is retained solely as a legacy fixture.

## Historical Corpus vs. Live News & Social Ingestion Scope (Step 3 Clarification)

1. **Historical Empirical Corpus (Static):** `data/processed/cybernews_normalized_events.json` (`8,947` title-only events). Mass-scraping all `8,947` external publisher URLs to build a local full-article body archive is intentionally **not performed** due to third-party copyright, paywalls (`WSJ`, `FT`, `Bloomberg`), and publisher anti-bot/`robots.txt` restrictions, as well as the absence of a redistribution license (`license: None`) on `DrSufi/CyberNews`.
2. **Free, Lawful Live News & Security Advisories (Verified Reachable):** On-demand single-URL inspection (`POST /api/analyze`) and live RSS harvesting (`POST /api/recommendations/harvest-rss`, gated by `ALLOW_DATA_MUTATIONS=true`) support SSRF-protected public feeds:
   - **US CISA Cybersecurity Advisories (Public Domain):** `https://www.cisa.gov/cybersecurity-advisories/all.xml` (verified live)
   - **BleepingComputer Security News RSS:** `https://www.bleepingcomputer.com/feed/` (verified live)
3. **Paid News APIs & Authenticated Social APIs (Not Configured):** Commercial News APIs (NewsAPI.org, EventRegistry) and authenticated X/Twitter v2 or Reddit OAuth developer APIs are **not** configured. Instead, `POST /api/analyze/social` analyzes user-submitted social text and free public community discussion RSS feeds such as `https://hnrss.org/newest?q=cybersecurity` (verified live; direct unauthenticated `reddit.com/r/cybersecurity/.rss` returned HTTP `404` during live probing).
