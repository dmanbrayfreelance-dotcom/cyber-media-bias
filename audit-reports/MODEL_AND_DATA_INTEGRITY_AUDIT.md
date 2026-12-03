# Model and Data Integrity Audit

**Audit date:** 2 December 2026  
**Scope:** Dataset provenance, model authenticity, statistical validity, and performance claims.

## Data provenance verdict

**The repository's only operational corpus is deterministic synthetic demo data. It is not a verified public IEEE dataset and not independently collected news evidence.**

The data generator sets random.seed(42), creates source-specific reporting preferences, then generates titles, URLs, dates, attack labels, industries, locations, significance, framing, alarmist/technical scores, CVEs, and quarter values. Direct execution of generate_articles() in memory produced an object exactly equal to data/processed/structured_cyber_events.json.

| Check | Verified result |
| --- | --- |
| Processed records | 141 |
| Raw sample records | 25 |
| Sources | 10 source domains |
| Source domains | bbc.com, bleepingcomputer.com, cnn.com, darkreading.com, krebsonsecurity.com, reuters.com, securityweek.com, theregister.com, threatpost.com, wired.com |
| Date coverage | 2024-01-15 to 2025-12-27 |
| Quarters | Eight: 2024-Q1 through 2025-Q4 |
| Abstract baseline | 1.23M articles, 9,314 events, 144 sources, five quarters |
| Duplicate URLs | 0, but URLs are generated templates rather than verified live evidence |
| Train/test provenance | No independent source-level, temporal, or real-observation split |

The processed record counts are internally coherent, but they are not a substitute for empirical data integrity. The synthetic generator intentionally makes generalized sources more diverse and specialized sources more concentrated. Therefore, it constructs the pattern that later statistical code discovers.

## Dataset quality findings

| Finding | Evidence | Impact |
| --- | --- | --- |
| Synthetic corpus presented beside empirical claims | data/generate_seed_data.py:7-11, 154-317; data/processed/structured_cyber_events.json | P0. All derived media-bias claims must be labelled demo-only. |
| Scale mismatch | 141 records / 10 sources / eight quarters versus abstract scale. | Mandatory corpus requirement is missing. |
| Template URLs and generated CVEs | Generator constructs /article/ and /cyber/ URLs and random CVE identifiers. | URLs/source domains cannot serve as verified reporting observations. |
| Taxonomy mismatch | Generator emits Manufacturing; extractor INDUSTRIES omits it. Six SecurityWeek records are Manufacturing. | Entropy code ignores those industry labels but divides by the whole source count. |
| Missing values | cluster_topic and story_cluster are absent for 116 records; cve_ids is empty for 88 records. | Acceptable for a demo only; must be documented in a real data dictionary. |
| No raw evidence/provenance | No downloaded IEEE dataset, source hashes, collection log, licensing record, or annotation protocol is present. | Results are not reproducible research evidence. |

## Model authenticity inventory

| Component | Claimed role | Actual code path | Training / inference status | Audit verdict |
| --- | --- | --- | --- | --- |
| Attack-type classifier | GPT/LLM classification | extractor.py:84-107 counts static lexicon matches. | No model loading or model call. | Rule-based, not GPT/LLM. |
| Industry classifier | GPT/LLM classification | extractor.py:110-120 counts static lexicon matches. | No model loading or model call. | Rule-based, not GPT/LLM. |
| Location extraction | Deep multilingual NER | extractor.py:123-139 counts regional/country keyword matches and defaults to North America/United States. | No spaCy, transformer, OpenAI, or NER artifact. | Missing NER. |
| Significance | Regression 0-5 | extractor.py:221-257 uses fixed marker increments/caps. | No trained regressor or validation. | Heuristic, not model-backed. |
| Sentiment/framing | NLP sentiment/framing | extractor.py:141-217 uses fixed alarmist/technical cue lists and thresholds. | No calibrated model/ground truth. | Heuristic only. |
| Classical ML | Multinomial logistic regression and baselines | ml_classifier.py:39-110 fits TF-IDF, logistic regression, OVR, Naive Bayes, and SGD. | Fitted in memory at app startup on synthetic data; not serialized. | Real fitting code, but invalid experimental evidence. |
| Live prediction | Model-backed classifications | analyze.py:57-61 calls ExtractorService and only asks ML service for attribution. | The trained classifier does not select the live attack label. | Misleading integration claim. |
| SHAP | Local feature attribution | ml_classifier.py:112-163. No SHAP package/dependency; code uses coefficient times TF-IDF value and fallback fixed keyword weights. | No SHAP explainer or baseline expectation. | Not SHAP. |
| Multilingual NLP | Model inference | ingestion.py:175-230 uses external free translation attempt then glossary substitutions. | No multilingual model or evaluation. | Missing promised model support. |

## Classical ML and performance authenticity

The local routine is genuine scikit-learn fitting, but it does not establish a valid result:

- It fits the TF-IDF vectorizer before train/test splitting at ml_classifier.py:50-60. That leaks corpus-wide vocabulary/IDF information into evaluation.
- It builds feature text from title, summary, affected industry, and source at ml_classifier.py:31-34. The generator injects source/category correlations, while titles and summaries often name the target label directly.
- It uses a 75/25 random split only, with no validation split, temporal split, source-disjoint split, model serialization, feature-data version, or experiment manifest.
- The trained classifier is not used to produce the analyzer's attack prediction.
- There is no trained artifact committed with a provenance record, and no project-specific human-labeled dataset.

Direct local reproduction on the synthetic corpus returned:

| Model | Test records | Accuracy | Macro F1 | Interpretation |
| --- | ---: | ---: | ---: | --- |
| Multinomial Logistic Regression | 36 | 0.944 | 0.863 | Synthetic/leaky demo only |
| OVR Logistic Regression | 36 | 0.972 | 0.891 | Synthetic/leaky demo only |
| Multinomial Naive Bayes | 36 | 0.917 | 0.830 | Synthetic/leaky demo only |
| SGD Classifier | 36 | 1.000 | 1.000 | Strong warning sign of a trivially separable demo; not comparable research performance |

The classes include Phishing with zero F1 under the proposed and OVR models despite headline accuracy. This also shows why accuracy alone would be misleading on the small, imbalanced synthetic split.

**No project metric is comparable to the IEEE paper's 81.2% accuracy, 83.5% precision, 81.4% recall, and 82.2% F1.**

## Statistical methodology verification

| Method | Code status | Mathematical / evidentiary status |
| --- | --- | --- |
| Chi-square | scipy.stats.chi2_contingency is called dynamically. | Formula implementation is present. Core tables are too sparse for ordinary chi-square inference: attack 100/100 expected cells under 5; industry 90/90; location 56/60. Synthetic input further prevents empirical conclusions. |
| Shannon entropy | Base-2 Shannon calculation and normalized value are present. | Formula is reasonable, but values reflect generator settings. Manufacturing omission corrupts an industry distribution. |
| KL divergence | Smoothing and base-2 KL/Jensen-Shannon computation are present. | Computation is reasonable; pairwise interval is an ad hoc margin, not a validated confidence interval. |
| Bayesian inference | Conditional count/smoothing function is present. | Broken normalization. At stats_engine.py:331-336, numerator prior mass sums to 1 while denominator adds 10 pseudocounts. Direct output sums range from 0.591 to 0.654, not 1. |
| Multinomial logistic regression | Models call fit and predict. | Has leakage, synthetic targets, no artifact/provenance, and no valid held-out research evaluation. |

Direct values on the synthetic corpus:

| Dimension | Chi-square | p value | Expected cells under 5 | Audit use |
| --- | ---: | ---: | ---: | --- |
| Attack type | 212.016 | 1.126e-13 | 100/100 | Demo computation only; not valid empirical inference |
| Affected industry | 139.553 | 3.186e-06 | 90/90 | Demo computation only; not valid empirical inference |
| Location | 65.095 | 0.0266 | 56/60 | Demo computation only; not valid empirical inference |
| Significance | 41.095 | 0.2572 | 48/50 | No significance evidence in this demo run |

## Fake or misleading production-path behavior

| Severity | Exact evidence | Why it is misleading |
| --- | --- | --- |
| P0 | analyze.py:32-44 | A failed URL fetch produces generic fabricated text and still returns an analysis scorecard. This is not analysis of the submitted article. |
| P0 | ingestion.py:271-300 | RSS fetch failure returns hardcoded “curated real-time” items rather than a failure. |
| P0 | enhancements.py:439-468 | Executive brief contains hardcoded p less than 0.001, Chi2, entropy, F1, and certification language independent of current calculation. |
| P0 | DashboardPage.tsx:14-35 and 93-107 | Dashboard renders static 141, 100%, Ransomware 28%, and 88.5% F1 values even when dynamic calls fail. |
| P0 | README.md and audit-reports/01 through 09 | Prior reports claim full completion, real model behavior, exact route counts, and verified results that do not match the current tree. |
| P1 | enhancements.py:405-410 | Regional narrative gaps are static fixtures, not measured multilingual comparisons. |
| P1 | enhancements.py:480-517 | Balanced recommendations rank entropy and fixed source lists, not coverage of the same incident. |

## Verification results and limits

### Normalized real-corpus baseline run (3 December 2026)

After deduplicating canonical URLs (`367` duplicates removed from `9,314` rows -> `8,947` unique articles across `144` domains and `5` quarters `2023-Q4`–`2024-Q4`) and canonically mapping `attack_type`, `affected_industry`, and `location`, the leakage-free **title-only** ML pipeline (excluding `"Unspecified"` targets, `source`, and `affected_industry`, with TF-IDF fit strictly on training data) achieved:

| Model | Accuracy | Macro F1 | Weighted F1 | Scope / Split |
| --- | ---: | ---: | ---: | --- |
| Multinomial Logistic Regression (Proposed, balanced) | 0.668 | 0.560 | 0.675 | 75/25 stratified (`n_test=1,916`), title-only |
| Standard Logistic Regression (OVR Baseline, balanced) | 0.683 | 0.575 | 0.685 | 75/25 stratified (`n_test=1,916`), title-only |
| Multinomial Naive Bayes | 0.651 | 0.452 | 0.629 | 75/25 stratified (`n_test=1,916`), title-only |
| Stochastic Gradient Classifier | 0.689 | 0.513 | 0.675 | 75/25 stratified (`n_test=1,916`), title-only |
| Temporal Holdout (`2024-Q4`, Multinomial LogReg) | 0.696 | 0.516 | 0.703 | `n_train=6,437`, `n_test=1,225`, title-only |

These are reproducible, leakage-free baseline metrics on headlines alone; they must still not be compared directly to the IEEE paper's full-article GPT pipeline (`81.2%` accuracy / `82.2%` F1).

| Check | Result | Limit |
| --- | --- | --- |
| `python -m pytest backend/tests/test_stats_engine.py backend/tests/test_advanced_features.py backend/tests/test_ner_provider.py backend/tests/test_corpus_and_ml.py -v` | 16 passed | Synchronous tests; covers real normalized corpus (8,947 records), Bayesian normalization, SSRF IP checks, leakage-free ML, drift, and brief generation. |
| `npm --prefix frontend run build` | Passed (1,607 modules) | Confirms React + TypeScript + Tailwind CSS compilation. |
| Async/E2E tests (`test_pipeline.py`, `test_llm_provider.py`, `test_e2e_full.py`) | Blocked in restricted Windows sandbox / external server dependent | Requires running outside sandboxed asyncio socket restrictions or against live `uvicorn`/Docker containers. |

## Required correction to public claims

Until the roadmap is complete, use language such as: “a prototype demonstrating rule-based extraction and statistical visualizations over synthetic seed data.” Do not state or imply GPT, NER, SHAP, live social ingestion, validated media-bias findings, deployment readiness, reproducible 41/41 tests, or IEEE-equivalent/project-improved performance.
