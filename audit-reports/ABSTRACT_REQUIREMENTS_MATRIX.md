# Abstract Requirements Matrix

**Audit date:** 2 December 2026  
**Status legend:** VERIFIED COMPLETE, PARTIALLY IMPLEMENTED, MISSING, BROKEN, UNVERIFIED, MISLEADING / FAKE IMPLEMENTATION, BLOCKED.

## Coverage method

The approved abstract is the primary contract. Each requirement below received 1.0 credit for VERIFIED COMPLETE, 0.5 for PARTIALLY IMPLEMENTED, and 0 for every other status. Critical requirements have weight 3, required requirements weight 2, and supporting requirements weight 1.

- Unweighted coverage: (1 verified + 12 x 0.5 partial) / 21 = **33.3%**
- Criticality-weighted coverage: 15 credited weight / 52 total weight = **28.8%**

No unverified or unknown item is counted as complete.

| ID | Weight | Abstract requirement / expected behavior | Actual implementation and evidence | Status | Pending action |
| --- | ---: | --- | --- | --- | --- |
| ABS-01 | 3 | 1.23M collected articles, 9,314 structured events, 144 sources, five quarters. | Only 141 deterministic generated records and 10 sources. Generator and saved data match exactly. | MISSING | Acquire/provenance a legitimate dataset and publish count, source, date, and split evidence. |
| ABS-02 | 2 | RSS, news API, and web-scraping ingestion with cybersecurity filtering. | URL/RSS fetch code exists, but there is no News API pipeline; failures fall back to fabricated/static text or items. | PARTIALLY IMPLEMENTED | Build secure ingestion, retain provenance, reject fetch failures, and do not synthesize observations. |
| ABS-03 | 3 | GPT/open-source LLM classification of attack type and affected industry. | extractor.py uses static keyword lexicons and defaults; no OpenAI, LLM, transformer, or trained classifier drives output. | MISLEADING / FAKE IMPLEMENTATION | Implement real model-backed inference or label the feature explicitly as rules-only. |
| ABS-04 | 3 | Regression-based 0-5 event-significance scoring. | extractor.py uses fixed markers and hand-written score increments. | MISLEADING / FAKE IMPLEMENTATION | Train/validate an ordinal or regression model, or describe an evidence-based rule rubric as such. |
| ABS-05 | 3 | Deep-learning, multilingual NER for incident geography. | Location comes from region keyword dictionaries and defaults to North America/United States. | MISSING | Add a real multilingual NER/geocoding pipeline and evaluate incident-location accuracy. |
| ABS-06 | 1 | Regex source/domain normalization. | ingestion.py normalizes domains through regex/string handling. | VERIFIED COMPLETE | Add focused edge-case tests and preserve this as a clearly rule-based utility. |
| ABS-07 | 3 | Chi-square dependency tests for source vs attack, industry, and location. | stats_engine.py dynamically calls scipy.stats.chi2_contingency for all core dimensions. Synthetic inputs and pervasive sparse cells invalidate empirical interpretation. | PARTIALLY IMPLEMENTED | Use real data, expose expected-cell diagnostics, collapse categories or use suitable exact/permutation alternatives, and report limitations. |
| ABS-08 | 2 | Shannon entropy and KL divergence for source distributions. | Dynamic implementations exist with base-2 log and smoothing. Synthetic data and taxonomy mismatch limit results; the displayed KL interval is ad hoc. | PARTIALLY IMPLEMENTED | Correct taxonomy handling, add statistical justification/intervals, and evaluate on real corpus data. |
| ABS-09 | 3 | Genuine multinomial logistic regression with baselines and reproducible evaluation. | Four scikit-learn models fit at runtime. TF-IDF is fit before splitting, features include source/industry, labels are generated, no saved artifact/provenance/time split exists, and output does not drive classification. | PARTIALLY IMPLEMENTED | Use a pipeline fit only on training data, prevent leakage, persist model/data metadata, add validation/time splits and real baselines. |
| ABS-10 | 3 | Bayesian conditional probabilities for source tendencies. | Formula exists, but source posterior distributions sum to about 0.591-0.654 rather than 1. | BROKEN | Correct Dirichlet parameterization, normalize output, add invariants and known-answer tests. |
| ABS-11 | 3 | All four bias dimensions: location, significance, attack type, industry. | Dashboard/service calculates related fields, but labels/scores come from synthetic or heuristic inputs and are not empirical bias measurements. | PARTIALLY IMPLEMENTED | Establish valid data/extraction/definitions and communicate specialization rather than intentional bias. |
| ABS-12 | 2 | FastAPI/React interactive web dashboard and visualization layer. | React/TypeScript frontend builds; FastAPI routes exist. Docker deployment is broken and full end-to-end behavior is not independently reproduced. | PARTIALLY IMPLEMENTED | Fix deployment, route contracts, error states, and self-contained integration tests. |
| ABS-13 | 3 | Real-time URL or article-text bias scorecard. | Text and URL route/UI exist, but URL fetching is SSRF-prone and a failed fetch is scored using fabricated generic text. Output is rule-based. | PARTIALLY IMPLEMENTED | Enforce secure fetching, return clear fetch failures, use validated inference, and test the end-to-end flow. |
| ABS-14 | 3 | Genuine multilingual NLP on non-English reporting. | Language detection/glossary substitution and optional external translation are present; no multilingual model inference or validated output. | MISSING | Add a licensed multilingual model/service, language-specific evaluations, and disclosure of fallback behavior. |
| ABS-15 | 2 | Social-media extension to open-source X/Reddit feeds. | UI accepts user-submitted social text, but no real platform integration, dataset analysis, or provenance exists. | PARTIALLY IMPLEMENTED | Either define supported text-only scope honestly or implement approved ingestion with policy-compliant provenance. |
| ABS-16 | 2 | NLP-based sentiment and framing analysis. | Fixed keyword/SSTI rules generate sentiment/framing. | PARTIALLY IMPLEMENTED | Validate a rule rubric or use a trained model; do not call it AI without evidence. |
| ABS-17 | 3 | Genuine SHAP feature attribution tied to the trained model. | No SHAP dependency. The implementation uses coefficient times TF-IDF value and a hardcoded fallback. | MISLEADING / FAKE IMPLEMENTATION | Integrate and test a compatible SHAP explainer, or rename the output as linear feature contributions. |
| ABS-18 | 2 | Quarter-wise longitudinal drift tracking. | Eight-quarter synthetic series and arbitrary missing-data defaults support a UI route. | PARTIALLY IMPLEMENTED | Derive drift only from dated real observations, choose/validate a drift metric, and report sample sizes. |
| ABS-19 | 2 | Balanced alternative-source recommendations covering the same incident. | Recommender ranks static entropy/known domains; it does not establish same-incident relevance, availability, or objective neutrality. | PARTIALLY IMPLEMENTED | Add incident matching, source availability, transparent ranking, and limitation language. |
| ABS-20 | 2 | Specified software stack, database, security, and deployable integration. | Python/FastAPI/React are present, but Docker startup, API configuration, TLS, embedded credential, SSRF, and unauthenticated mutation are unresolved. | PARTIALLY IMPLEMENTED | Correct deployment/security configuration and verify containerized smoke tests. |
| ABS-21 | 2 | Reproducible validation and evidence-supported documentation/claims. | 10 focused tests and frontend build passed. Full E2E suite depends on external servers; README/reports/UI contain unsupported metrics and completion statements. | UNVERIFIED | Make tests self-contained, retain machine-readable evidence, and correct all public claims. |

## Requirement count by status

| Status | Count |
| --- | ---: |
| VERIFIED COMPLETE | 1 |
| PARTIALLY IMPLEMENTED | 12 |
| MISSING | 3 |
| BROKEN | 1 |
| MISLEADING / FAKE IMPLEMENTATION | 3 |
| UNVERIFIED | 1 |

## Evidence notes

- Direct dataset inspection: 141 records, 10 source domains, 10 attack labels, nine industry labels, six regions, and dates from 2024-01-15 to 2025-12-27.
- Direct generator comparison: data/processed/structured_cyber_events.json equals generate_articles() exactly.
- Direct Bayesian check: every source posterior sum is below 1.0.
- Direct ML run: the held-out synthetic test set contains 36 records and returns 0.944 proposed-model accuracy, 0.863 macro F1, and a 1.000 SGD score. These are demo outputs only and must not be claimed as project performance.
- Direct chi-square review: the core attack, industry, and location tables violate expected-count guidance, so their p-values must not be used to make empirical claims.

The detailed model/data audit is in MODEL_AND_DATA_INTEGRITY_AUDIT.md. The IEEE comparison and roadmap are separate so that baseline research results cannot be confused with project evidence.
