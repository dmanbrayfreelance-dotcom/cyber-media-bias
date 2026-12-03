# CyberBiasLens Pro

## Current project status: PROTOTYPE HARDENED — EXTERNAL CREDENTIAL ROTATION & LIVE MODEL EVALUATION PENDING

This repository implements an interactive **React + Tailwind CSS** frontend and **FastAPI** backend for quantifying media specialization, topic concentration, and framing patterns across cybersecurity news reporting.

Do not present project outputs as causal proof of intentional media bias or attribute IEEE base-paper metrics (`81.2%` accuracy / `82.2%` F1) to this repository.

## What is currently implemented & verified

- **Frontend (`frontend/`):** React 18 + JSX/JavaScript + Tailwind CSS dashboard, live analyzer, heatmaps, longitudinal drift, Bayesian prior simulator, story convergence, credibility matrix, rewrite assistant, echo-chamber consensus, and dynamic executive audit brief. Production build passes (`npm run build`, 1,607 modules).
- **Normalized Corpus (`data/processed/cybernews_normalized_events.json`):** 8,947 URL-deduplicated records (367 duplicate URLs removed from 9,314 raw rows imported from `CyberNewsDataURLs.xlsx`) across 144 source domains and 5 quarters (`2023-Q4` through `2024-Q4`), generated deterministically via [normalize_real_corpus.py](data/normalize_real_corpus.py) with SHA-256 checksums in [corpus_provenance_report.json](data/processed/corpus_provenance_report.json).
- **Statistical Engine (`backend/app/services/stats_engine.py`):**
  - Chi-square tests of independence with expected-frequency diagnostics (`expected_frequency_min`, `expected_cells_below_five`, `assumptions_met`) and tail-outlet aggregation (`>20` sources).
  - Normalized Dirichlet-multinomial Bayesian posteriors summing strictly to `1.0`.
  - Shannon entropy with 95% bootstrap confidence intervals and top-15 pairwise KL/Jensen-Shannon divergence.
- **Leakage-Free Classical ML (`backend/app/services/ml_classifier.py`):** Fits TF-IDF strictly inside the training split using article text only (excluding `source` and `affected_industry`), reports stratified and `2024-Q4` temporal holdout metrics, and labels linear TF-IDF contributions honestly rather than claiming the external `shap` package.
- **Security & Safety Controls:** Environment-only `MONGODB_URI`, verified TLS, SSRF/redirect/MIME/size guards in `IngestionService`, explicit error responses instead of fabricated URL/RSS fallbacks, and `ALLOW_DATA_MUTATIONS=false` by default.
- **Opt-In Model Providers:** [llm_classifier.py](backend/app/services/llm_classifier.py) (OpenAI JSON mode) and [ner_service.py](backend/app/services/ner_service.py) (spaCy `NER_MODEL`) remain opt-in and transparently report `rule_based` / `heuristic` status when disabled or uninstalled.

## Remaining limitations & pending external actions

- **MongoDB credential rotation:** The old MongoDB credential was present in earlier git commits and must be rotated externally in MongoDB Atlas.
- **Title-only heuristic framing:** `CyberNewsDataURLs.xlsx` does not include full article body text, so corpus `framing`, `alarmist_score`, `technical_score`, and `sentiment_score` are computed on titles via `ExtractorService` rules and disclosed as `heuristic_rubric_on_title`.
- **Opt-in LLM & multilingual NER:** `spacy`, multilingual model packages, and `shap` are not included in `backend/requirements.txt`; live LLM/NER accuracy against human annotations remains to be benchmarked once approved credentials/models are enabled.
- **Async / Docker runtime checks:** 16 synchronous Python unit/corpus/ML tests pass (`pytest backend/tests/test_stats_engine.py backend/tests/test_advanced_features.py backend/tests/test_ner_provider.py backend/tests/test_corpus_and_ml.py`) and the React/Tailwind frontend builds cleanly; async API tests (`test_pipeline.py`, `test_llm_provider.py`), live `test_e2e_full.py`, and `docker compose up` require a full local/Docker runtime outside sandboxed asyncio limits.

## Audit documentation

- [Project audit report](audit-reports/PROJECT_AUDIT_REPORT.md)
- [Abstract requirements matrix](audit-reports/ABSTRACT_REQUIREMENTS_MATRIX.md)
- [Model and data integrity audit](audit-reports/MODEL_AND_DATA_INTEGRITY_AUDIT.md)
- [IEEE comparison](audit-reports/IEEE_COMPARISON.md)
- [Prioritized pending tasks](audit-reports/PENDING_TASKS_CHECKLIST.md)
- [Project completion status](audit-reports/PROJECT_COMPLETION_STATUS.md)

## Reference materials

- Approved project abstract: `A New Computational Method for Quantification and Analysis of Media Bias in Cybersecurity Reporting Abstract.pdf`
- IEEE base paper: `Media_Bias_in_Cybersecurity_Reporting IEEE paper.pdf`
