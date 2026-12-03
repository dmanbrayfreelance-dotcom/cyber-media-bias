# External dataset workflow

`data/processed/cybernews_normalized_events.json` is the active canonical corpus (8,947 URL-deduplicated records across 144 source domains from `2023-10-03` through `2024-12-10`), produced from the owner-supplied `CyberNewsDataURLs.xlsx` via `data/import_user_workbook.py` and `data/normalize_real_corpus.py`. Provenance metadata and SHA-256 checksums live in `data/processed/corpus_provenance_report.json`.

`data/processed/structured_cyber_events.json` (141 synthetic records) is retained solely as a legacy unit-test/demo fixture.

`ingest_official_dataset.py` provides an additional opt-in download and validation workflow for the public [DrSufi/CyberNews repository](https://github.com/DrSufi/CyberNews).
