# Project Audit Report

**Project:** CyberBiasLens Pro / cyber-media-bias-analyzer  
**Audit date:** 2 December 2026  
**Audit mode:** Evidence-based, read-only code/data audit. No application code, models, datasets, credentials, or deployments were changed.  
**Primary requirements contract:** Approved five-page project abstract. The attached IEEE paper was used as a methodology baseline only.

## Executive summary

**Final status: NOT COMPLETE.**

The repository contains a React/FastAPI prototype with working source code for several calculations and a frontend that builds successfully. It does not contain the approved abstract's empirical corpus, genuine GPT/LLM or multilingual NER inference, real SHAP, or scientifically defensible project performance results. The only project corpus is a deterministic, generated 141-record demo dataset; it has 10 sources and eight quarters, not the abstract's 1.23 million articles, 9,314 events, 144 sources, and five quarters.

The audit also found material integrity and security blockers:

- A database credential is embedded in tracked configuration and must be rotated externally.
- URL and RSS fetching permit SSRF-style requests and silently replace failed fetches with fabricated analysis input.
- Bayesian posterior probabilities are not normalized.
- Docker Compose cannot start the backend image as written.
- The README, dashboard, generated executive brief, and older audit reports contain unsupported completion, metrics, and certification claims.

Existing historical audit reports were preserved. They are not treated as evidence because their claims conflict with the current source tree and reproducible checks.

## Audit estimates and resources

Initial estimate for a complete audit was 4-6 hours:

| Phase | Initial estimate |
| --- | ---: |
| Discovery, document review, and inventory | 25-40 min |
| Abstract requirements extraction and traceability | 45-60 min |
| Data, model, and methodology audit | 75-120 min |
| Application, deployment, security, and test audit | 60-90 min |
| Evidence writing and completion roadmap | 45-60 min |

Approximate audit wall-clock duration was 70 minutes, rounded because no independent session timer was available.

The official public repository located during planning is `DrSufi/CyberNews`; it exposes `CyberNews.xlsx` and `crd69_cybersDatav2.xlsx` and describes roughly 9K cyber-related reports. No file was downloaded during this phase, so license, exact schema, and full-count claims remain unverified.

The audit required only a CPU Python/Node environment, installed local dependencies, and document rendering. No large model download, training job, external scraping, paid API call, deployment change, or dataset collection was performed.

Preliminary remaining implementation estimate: **42-86 engineering hours**, excluding any new data-collection approval, account setup, model downloads, or external credential-rotation turnaround. See PENDING_TASKS_CHECKLIST.md for assumptions and acceptance tests.

## Evidence reviewed

- Approved abstract PDF: requirements, architecture, software/hardware constraints, and four named enhancements.
- IEEE paper PDF: dataset scope and reference methodology for GPT classification, NER, chi-square, entropy, KL divergence, multinomial logistic regression, and Bayesian inference.
- Entire tracked application source tree, configuration, JSON data, generator, frontend API client, tests, and existing audit reports.
- Reproducible local checks:
  - 141 stored records exactly equal the generator's in-memory output.
  - 10 focused Python tests passed: four statistical and six advanced-feature tests.
  - The frontend production build passed: TypeScript plus Vite, 1,607 modules.
  - Pytest collected 41 tests, but end-to-end tests require prestarted services and were not demonstrated as self-contained.
  - Direct reproduction of the ML routine produced a 36-record synthetic test split and high scores, including 1.000 for the SGD baseline; these are not valid real-world results.

## Verified implementation inventory

| Area | What is actually present | Audit conclusion |
| --- | --- | --- |
| Frontend | React/TypeScript dashboard and components; production build succeeds. | PARTIALLY IMPLEMENTED |
| Backend | FastAPI routes, local in-memory seed fallback, JSON analytics, and classical scikit-learn fitting. | PARTIALLY IMPLEMENTED |
| Dataset | Deterministic JSON produced by data/generate_seed_data.py. | DEMO/SYNTHETIC ONLY |
| Source normalization | Regex/domain normalization. | VERIFIED COMPLETE as a rule-based utility |
| Chi-square, entropy, KL | Dynamic calculation code using SciPy/NumPy. | PARTIALLY IMPLEMENTED; results are synthetic and chi-square assumptions are unmet |
| Multinomial logistic regression | Runtime fitting of four classical models. | PARTIALLY IMPLEMENTED; invalid as an empirical result |
| Bayesian inference | Dirichlet-style code exists. | BROKEN; returned distributions do not sum to 1 |
| Live analyzer | URL/text/social-text input UI and route exist. | PARTIALLY IMPLEMENTED; unsafe URL fetching and fabricated fallback input |
| LLM, NER, multilingual model, real SHAP | No model dependency, artifact, or inference path found. | MISSING / MISLEADING if labeled as implemented |

## Requirement alignment

The audited alignment is **33.3% unweighted** and **28.8% criticality-weighted**. These figures are coverage scores, not model performance.

Formula:

- VERIFIED COMPLETE = 1.0 credit
- PARTIALLY IMPLEMENTED = 0.5 credit
- MISSING, BROKEN, UNVERIFIED, MISLEADING / FAKE IMPLEMENTATION, and BLOCKED = 0 credit
- Unweighted coverage = sum of credits / 21 abstract requirements
- Criticality-weighted coverage = sum of credit times requirement weight / sum of weights, where critical = 3, required = 2, and supporting = 1

There is one verified complete requirement (domain normalization), 12 partial requirements, and eight missing, broken, unverified, or misleading requirements. The complete row-by-row matrix is in ABSTRACT_REQUIREMENTS_MATRIX.md.

## Dataset and scientific integrity findings

- The processed corpus has 141 records, 10 source domains, and dates from 2024-01-15 through 2025-12-27. It does not match the abstract's corpus size, source count, or five-quarter claim.
- data/generate_seed_data.py seeds Python random with 42 and generates labels, source tendencies, titles, scores, dates, CVEs, and template URLs. A direct in-memory comparison confirmed the saved JSON is exactly this generated output.
- The source code deliberately injects source-category tendencies. Any association test, entropy ranking, drift, recommendation, or ML score from that corpus is a demonstration of the generator rather than evidence about real journalism.
- All 100 expected cells in the 10-by-10 attack-type chi-square table are below 5; all 90 industry cells are below 5; 56 of 60 location cells are below 5. The reported p-values are therefore not reliable inferential evidence.
- Six records use Manufacturing, but the analytics taxonomy excludes Manufacturing, so source entropy drops those events from counted categories while using the complete article total.
- The live ML features include title, generated summary, source, and industry. The vectorizer is fit before the train/test split. These design choices create leakage and make the demo scores unsuitable for comparison with the IEEE results.

Full details are in MODEL_AND_DATA_INTEGRITY_AUDIT.md and IEEE_COMPARISON.md.

## Core integrity and security findings

| Severity | Finding | Evidence |
| --- | --- | --- |
| P0 | Tracked database credential and permissive TLS certificate setting. | docker-compose.yml:12; backend/app/config.py:19-22; backend/app/db/mongo.py:40-46 |
| P0 | Dataset is deterministic synthetic demo data but UI/docs present empirical conclusions. | data/generate_seed_data.py:7-11, 154-317; data/processed/structured_cyber_events.json |
| P0 | No actual GPT/LLM, NER, multilingual NLP model, or SHAP implementation exists. | backend/requirements.txt; backend/app/services/extractor.py; backend/app/services/ml_classifier.py |
| P0 | Bayesian posterior outputs are not normalized. | backend/app/services/stats_engine.py:293-336; direct sums ranged from 0.591 to 0.654 |
| P0 | Live analysis can score generic fabricated text after a failed URL fetch. | backend/app/routes/analyze.py:32-44 |
| P0 | Docker backend import path and data mount are incompatible. | docker-compose.yml:6-18; backend/Dockerfile:8-14; backend/app/config.py:32 |
| P1 | URL/RSS fetching follows arbitrary redirects without SSRF protections, and public POST routes can mutate the corpus. | backend/app/services/ingestion.py:96-137, 233-300; backend/app/routes/analyze.py:126-130; backend/app/routes/recommendations.py:72-113 |
| P1 | Static/hardcoded metrics and certifications appear in user-facing paths. | backend/app/services/enhancements.py:439-468; frontend/src/pages/DashboardPage.tsx:14-35, 93-107 |

## Methodology reproduction assessment

The code contains recognizable implementations of chi-square, Shannon entropy, smoothed KL divergence, and classical classifier fitting. That is not equivalent to reproducing the IEEE study. The project does not have the paper's real dataset, source scale, GPT fine-tuning/inference, multilingual NER, held-out experimental protocol, or valid Bayesian output. It must not attribute IEEE metrics to this project or describe synthetic output as replicated empirical findings.

The paper's 81.2% accuracy, 83.5% precision, 81.4% recall, and 82.2% F1 remain IEEE results, not verified project results. The project has no valid comparable result.

## Application and integration assessment

- The frontend compiles, but frontend production success does not prove backend/deployment integrity.
- Local focused unit tests pass, while the suite's E2E tests point at pre-existing localhost services and do not start the app themselves.
- Docker Compose is broken before application behavior can be tested in the intended containerized stack.
- The API URL setup can produce a duplicate /api segment in Compose and relies on a Vite environment variable that is unavailable at static-runtime configuration time.
- The app has no authentication for data-mutating article/RSS endpoints. CORS configuration combines credential allowance with permissive deployment settings.
- URL/RSS fetchers need scheme, DNS/IP, redirect, response-size, MIME-type, and timeout controls before any external use.

## Completion verdict

The project is **NOT COMPLETE** against the approved abstract. It can fairly be described as a partially working prototype and synthetic demonstration only after its claims are corrected. It must not be described as a complete empirical reproduction, a deployed research-grade analyzer, a GPT/NER/SHAP system, or a source of validated media-bias conclusions until the P0 and P1 roadmap items are completed and independently verified.

See PROJECT_COMPLETION_STATUS.md for the strict completion gate and PENDING_TASKS_CHECKLIST.md for the ordered remediation plan.
