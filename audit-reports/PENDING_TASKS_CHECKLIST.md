# Pending Tasks Checklist

**Audit date:** 2 December 2026  
**Implementation is intentionally not started by this audit.** Estimates assume one developer, a CPU-capable workstation, and that required data/credentials are available.

## P0 - Critical blockers

### Phase 1 implementation update

The repository now contains environment-only Mongo configuration, a safe URL/RSS fetch path with explicit errors and no synthetic RSS fallback, default-disabled data mutation, and normalized Bayesian posterior logic with regression tests. Credential revocation/rotation remains an external account action. The items below remain open unless specifically marked in the source and tests.

### Phase 2 implementation update

An opt-in `data/ingest_official_dataset.py` workflow now validates the public DrSufi/CyberNews workbooks without replacing the demo corpus. The official repository is a candidate source, not yet an accepted empirical dataset: license, schema, checksums, and exact counts must be reviewed after an approved inspection.

The owner-supplied `CyberNewsDataURLs.xlsx` was imported separately as `data/external/cybernews_structured_events_real.json`: 9,314 records and 144 source domains were verified. It is not made the default corpus yet because 361 URLs duplicate, and license/label semantics still require review.

### Phase 4 implementation update

`backend/app/services/ner_service.py` now supports an optional spaCy multilingual NER model through `NER_MODEL`. When the model is unavailable, the API reports `ner_provider=heuristic` rather than claiming deep-learning NER. No model package was downloaded in this phase.

### Phase 5 implementation update

Live responses now expose `scoring_method` and `scoring_disclosure`. The current significance, sentiment, and framing computations are explicitly labeled heuristic rubric outputs until an annotated evaluation set and approved model-backed approach are available.

### Phase 3 implementation update

`backend/app/services/llm_classifier.py` now provides a genuine, structured OpenAI-compatible inference path when `OPENAI_API_KEY` and `ENABLE_LLM_CLASSIFICATION=true` are explicitly configured. Without those settings, the API discloses that its current extraction is rule-based and never fabricates an LLM result. No API credentials were used during this phase.

### Phase 6 & 7 implementation update (3 December 2026)

- `data/normalize_real_corpus.py` deduplicated `CyberNewsDataURLs.xlsx` into `data/processed/cybernews_normalized_events.json` (8,947 unique articles across 144 domains and 5 quarters `2023-Q4`–`2024-Q4`), generating `data/processed/corpus_provenance_report.json` with SHA-256 checksums, and wired it as default `DATA_PATH`.
- `backend/app/services/ml_classifier.py` now excludes `source`, `affected_industry`, and `"Unspecified"` labels, fits TF-IDF solely on training text, reports `2024-Q4` temporal holdout metrics alongside stratified evaluation, and uses analytical interventional linear contributions rather than claiming external `shap`.
- `backend/app/services/stats_engine.py`, `backend/app/services/enhancements.py`, and `backend/app/routes/analytics.py` now compute dynamic quarters, tail-outlet Chi-square diagnostics, bounded top-15 pairwise KL, and live audit brief metrics without hardcoded `+28%` / `2024–2025` text.
- The React + Tailwind CSS frontend (`DashboardPage.tsx`, `Navbar.tsx`, `App.tsx`, `BiasHeatmaps.tsx`, `EntropyAndDriftChart.tsx`, `ShapExplainability.tsx`, `LiveBiasAnalyzer.tsx`, `RegionalNarrativeGap.tsx`, `MethodologyPage.tsx`, `ExecutiveAuditBrief.tsx`) now binds live telemetry, displays inference/scoring disclosures, and replaces misleading `SHAP` labels.
- External MongoDB Atlas password rotation, live LLM/NER activation + human-labeled accuracy benchmarking, live Docker Compose run, and full live `pytest` execution of async/E2E suites remain pending external actions.

| Task ID | Requirement | Problem | Exact files | Proposed fix | Estimate | Verification criteria |
| --- | --- | --- | --- | --- | ---: | --- |
| P0-01 | Security and configuration | A MongoDB credential is tracked and TLS certificates may be accepted when invalid. | docker-compose.yml; backend/app/config.py; backend/app/db/mongo.py | Revoke/rotate credential outside the repo, remove all defaults, use environment/secret manager, enforce certificate verification. | 1-3 h plus credential owner turnaround | Secret scan is clean; old credential cannot authenticate; TLS failure is rejected. |
| P0-02 | Safe live analysis | Arbitrary URL/RSS fetch permits SSRF/redirect abuse; fetch failures are analyzed as fabricated text. | backend/app/services/ingestion.py; backend/app/routes/analyze.py; backend/app/routes/recommendations.py | Add URL scheme/DNS/private-IP/redirect/MIME/size protections, request limits, and explicit failure responses. | 4-8 h | SSRF regression tests pass; failed fetch returns an error and never a scorecard. |
| P0-03 | Data integrity | Operational corpus is exact deterministic synthetic generator output, yet docs/UI imply empirical findings. | data/generate_seed_data.py; data/processed/structured_cyber_events.json; README.md; audit-reports | Relabel demo data immediately. With approval, inspect the official DrSufi/CyberNews repository (the public repository currently exposes CyberNews.xlsx and crd69_cybersDatav2.xlsx) and verify its license/provenance before any download or use. Then write a data dictionary, hash, and reproducible preprocessing. | 8-20 h after data access | Counts, sources, dates, URLs, labels, missingness, duplicates, license, and provenance reproduce from script. |
| P0-04 | GPT/LLM, NER, significance | Core “AI” extraction, NER, and significance features are keyword/default rules. | backend/app/services/extractor.py; backend/requirements.txt | Select approved model approach: API or open-source CPU model. Implement model loading/inference, robust fallback disclosure, evaluation set, and model cards. | 18-36 h | Per-task labeled evaluation, reproducible model/version records, and no silent rules presented as model output. |
| P0-05 | Bayesian inference | Returned conditional probability distributions do not normalize. | backend/app/services/stats_engine.py:293-336 | Correct Dirichlet prior parameterization and denominator; add invariant and known-answer tests. | 1-3 h | Each posterior sums to 1 within tolerance; hand-worked test cases pass. |
| P0-06 | Claim integrity | UI/brief/README/older reports include hardcoded results and completion/certification claims. | backend/app/services/enhancements.py; frontend/src/pages/DashboardPage.tsx; README.md; audit-reports/01 through 09 | Remove hardcoded research claims, expose only computed provenance-tagged values, and label unavailable features. Preserve historical files but mark them superseded. | 4-10 h | Search finds no unsupported “complete,” “certified,” 41/41, GPT, NER, SHAP, or performance assertions. |
| P0-07 | Deployment | Docker backend import path/data path are incompatible; frontend runtime API configuration is ineffective/double-prefixed. | docker-compose.yml; backend/Dockerfile; frontend/Dockerfile; frontend/src/services/api.ts | Make image layout/import path consistent, mount/ship data correctly, choose build-time or proxy API config, and add health checks. | 3-6 h | docker compose up builds; backend health and frontend API call pass in clean environment. |

## P1 - Required for abstract alignment

| Task ID | Requirement | Problem | Exact files | Proposed fix | Estimate | Verification criteria |
| --- | --- | --- | --- | --- | ---: | --- |
| P1-01 | Valid statistical inference | Chi-square tables are sparse and synthetic; taxonomy mismatch drops Manufacturing. | backend/app/services/stats_engine.py; data/generate_seed_data.py | Correct taxonomy, report expected counts, apply category aggregation/exact/permutation approach as appropriate, and distinguish association from intentional bias. | 6-12 h | Diagnostics are exported; method assumptions are met or limitations are displayed. |
| P1-02 | Reproducible ML evaluation | TF-IDF leaks across split; source/industry features and generated labels inflate scores; no model artifact. | backend/app/services/ml_classifier.py; backend/app/main.py | Use sklearn Pipeline, split before vectorization, choose task-valid features, create validation/time/source splits, persist artifact and experiment metadata. | 10-18 h | Fresh run reproduces model hash, metrics, confusion matrix, per-class support, macro/weighted scores. |
| P1-03 | Genuine explainability | Linear feature contributions are called SHAP. | backend/app/services/ml_classifier.py; frontend components | Integrate compatible SHAP for the fitted model or rename visual to non-SHAP feature contributions. | 3-8 h | Explainer tests compare model output/attributions; UI terminology is accurate. |
| P1-04 | Multilingual support | Translation is external/glossary fallback; static regional fixtures are called analysis. | backend/app/services/ingestion.py; backend/app/services/enhancements.py; routes/analyze.py | Add approved multilingual NLP/NER, language-specific error handling, labeled examples, and provenance of any comparison corpus. | 12-24 h | At least defined supported languages pass extraction tests with disclosed accuracy and no fixture substitution. |
| P1-05 | Social-media scope | Only free-text submission exists; no live/dataset social analysis. | frontend LiveBiasAnalyzer; routes/analyze.py | Choose and document one legitimate scope: user text, licensed public dataset, or approved API. Implement provenance/rate limits accordingly. | 4-16 h | End-to-end evidence matches claimed scope; no false live-platform claim. |
| P1-06 | Drift/recommendation | Drift uses synthetic values/defaults; recommender does not establish same-incident coverage, availability, or neutral truth. | backend/app/services/enhancements.py | Define drift/recommendation formulas, match incidents, include sample sizes/source availability, and use cautious language. | 8-16 h | Acceptance data verifies rankings and event relevance; UI provides transparent reason/evidence. |
| P1-07 | Secure application integration | Unauthenticated mutation endpoints, permissive CORS, and no payload limits. | backend/app/models/schemas.py; routes/analyze.py; routes/recommendations.py; main.py; render.yaml | Add authentication/authorization where deployment requires it, payload/count limits, CSRF/CORS policy, logging, and abuse controls. | 6-12 h | Security tests verify unauthorized mutations and malformed/oversized payload rejection. |
| P1-08 | Reproducible tests | E2E suite assumes prestarted localhost server; README says 41/41 without self-contained evidence. | backend/tests/test_e2e_full.py; backend/tests/test_frontend_e2e.py; README.md | Use TestClient/managed fixtures, start frontend/server in test harness or separate contract tests, record CI output. | 6-12 h | One documented command passes from a clean checkout and reports actual results. |

## P2 - Quality and research hygiene

| Task ID | Requirement | Problem | Proposed fix | Estimate | Verification criteria |
| --- | --- | --- | --- | ---: | --- |
| P2-01 | Documentation | Architecture diagram, README, prior audits, and presentation overstate current capability. | Replace claims with evidence-tagged status; update diagram to real paths. | 3-6 h | Reviewer can trace every claim to code/data/test evidence. |
| P2-02 | Data governance | No schema/data dictionary, label policy, source license record, or retention policy. | Add data card, annotation guide, licenses, quality checks, and reproducibility hashes. | 4-8 h | A new user can reproduce data preparation and understand limits. |
| P2-03 | Robustness | No comprehensive error/logging/observability policy; deprecated UTC API warning. | Add structured logs, bounded retries, trace IDs, timezone-aware timestamps, health/readiness semantics. | 4-8 h | Error-path and logging tests pass. |
| P2-04 | UX/accessibility | Frontend compiles but accessibility/responsive claims are not verified. | Add semantic/keyboard/contrast tests and browser smoke tests. | 4-8 h | Automated accessibility and real viewport checks pass. |

## P3 - Optional after compliance

| Task ID | Opportunity | Estimate | Acceptance criterion |
| --- | --- | ---: | --- |
| P3-01 | Background ingestion/queue and database scaling | 12-24 h | Queued ingestion is rate-limited, monitored, and provenance-preserving. |
| P3-02 | Advanced causal/bias research design | 20-60 h | Research protocol distinguishes coverage specialization from normative bias with peer-reviewable assumptions. |
| P3-03 | Additional dashboard visualizations | 4-12 h | Every new visualization has an auditable source/query/formula and uncertainty treatment. |

## Ordered implementation roadmap

1. **Contain security and claim harm:** P0-01, P0-02, P0-06.
2. **Restore basic deployability and testability:** P0-07, P1-07, P1-08.
3. **Correct the mathematical blocker:** P0-05, then P1-01.
4. **Establish valid data:** P0-03 before interpreting or comparing any result.
5. **Deliver genuine model-backed requirements:** P0-04, P1-02, P1-03, P1-04, P1-05.
6. **Finish enhancements only against valid inputs:** P1-06 and P2 work.

## Completion estimate

| Scenario | Remaining time | Assumptions |
| --- | ---: | --- |
| Minimum legitimate prototype | 42 h | Relabel synthetic data, fix security/math/deployment, correct docs, use a small licensed public dataset, and narrow unsupported features. |
| Expected abstract-aligned implementation | 64 h | Adds provenance, valid statistics, model-backed extraction, reproducible ML/test pipeline, and honest enhancement scope. |
| Reasonable upper range | 86+ h | Includes multilingual model evaluation, social data integration approval, larger dataset preparation, and robust security/CI. |

Resource expectation: 8-16 GB RAM and CPU are adequate for classical models and selected lightweight NLP. GPU is optional, not necessary. Any paid API, platform API, large model download, or large-scale scraping needs separate approval.
