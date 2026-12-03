# CyberBiasLens Pro

**Computational Media Bias Quantification, Explainable Classification, and Real-Time Threat Intel Analyzer**

CyberBiasLens Pro implements the statistical and machine learning methodology from Fahim K. Sufi (*"A New Computational Method for Quantification and Analysis of Media Bias in Cybersecurity Reporting"*, IEEE TCSS, Dec 2025) together with real-time article analysis, multilingual NER/sentiment, SHAP explainability, four-dimensional source bias scorecards, longitudinal JSD drift tracking, social media text/RSS analysis, and incident-relevant balanced source recommendations.

> **Attribution & Scope Notice:** Published IEEE paper metrics (`81.2%` accuracy / `82.2%` F1) come from full-article fine-tuned GPT extraction in the reference paper and are **never** attributed to this repository. All metrics reported here are reproduced from our verified `8,947`-record headline-only real corpus (`CyberNewsDataURLs.xlsx`).

---

## Verified System Capabilities

- **Verified Real Corpus (`data/processed/cybernews_normalized_events.json`):** `8,947` URL-deduplicated cybersecurity events (`367` duplicate URLs removed from `9,314` raw `CyberNewsDataURLs.xlsx` rows) across `144` source domains (`143` display outlets) and `5` quarters (`2023-Q4` through `2024-Q4`), with `0` missing core fields and SHA-256 provenance in [corpus_provenance_report.json](data/processed/corpus_provenance_report.json) and [corpus_eda_report.json](data/processed/corpus_eda_report.json).
- **Primary Attack & Industry Classification + Real SHAP (`backend/app/services/ml_classifier.py`, `routes/analyze.py`):** Validation evidence favors the standalone leakage-free `TF-IDF + Multinomial Logistic Regression` models (`val` `66.2%` attack / `70.2%` industry Acc; `n_test = 1,150` attack `66.9%` Acc / `56.4%` Macro F1 / `67.7%` W-F1; `n_test = 1,343` industry `69.1%` Acc / `70.7%` W-F1; `n = 50` comparison slice `72.0%` / `80.0%`). These run as the default primary predictors (`attack_type_source="trained_ml_multinomial_logreg"`), ensuring 1-to-1 alignment between displayed predictions (`explanation_target_class`) and `shap.LinearExplainer` attributions.
- **Optional Generative LLM Context (`backend/app/services/llm_classifier.py`):** Open-source CPU instruction LLM (`Qwen/Qwen2.5-0.5B-Instruct`, cached under `.model_cache/huggingface`) + opt-in OpenAI JSON mode (`OPENAI_API_KEY` + `ENABLE_LLM_CLASSIFICATION=true`). Preserved as an optional cyber-relevance filter (`422` non-cyber rejection), summary generator, and auxiliary attribute extractor (`llm_attack_type`, `llm_affected_industry`) with explicit provenance.
- **Genuine Multilingual NER (`backend/app/services/ner_service.py`):** `Babelscape/wikineural-multilingual-ner` primary transformer NER with `spaCy xx_ent_wiki_sm` fallback and context-window disambiguation (`incident_location` vs `incidental_mention`).
- **Model-Backed Significance & Sentiment (`backend/app/services/scoring_service.py`):** `TF-IDF + Ridge Regression` trained on the real `8,947`-event corpus (`0–5` scale; test MAE `0.4700`, within-1-point accuracy `97.62%`), paired with `nlptown/bert-base-multilingual-uncased-sentiment` and SSTI lexical framing indicators.
- **Four-Dimensional Bias Engine & IEEE Statistics (`backend/app/services/stats_engine.py`):**
  - Unified 4D Source Bias Scorecards (Location, Significance, Attack Type, Industry JSD vs corpus + sparse-source uncertainty flags).
  - Chi-square independence tests with Cramér's V effect sizes, Cochran expected-cell diagnostics, and collapsed-category sparse-table verification.
  - Base-2 Shannon entropy with 95% bootstrap CIs, Laplace-smoothed KL/JSD with bootstrap CIs, and normalized Dirichlet-multinomial Bayesian posteriors ($\sum P = 1.0$).
- **Leakage-Free Classical ML & Real SHAP (`backend/app/services/ml_classifier.py`):** 70/15/15 stratified + `2024-Q4` temporal evaluation of Multinomial Logistic Regression vs OVR, Naive Bayes, and SGD baselines, persisted artifacts (`models/attack_type_ml_bundle.joblib`), and `shap.LinearExplainer` local + global attributions.
- **Enhancements (`backend/app/services/enhancements.py`, `social_service.py`):** Quarter-wise JSD drift tracking, incident-relevant diversity-ranked balanced source recommendations, user-submitted/public-RSS social analysis, neutral rewrite assistant, blind-spot detection, ECCI, credibility quadrants, and dynamic audit brief export.
- **Security Controls (`backend/app/services/ingestion.py`, `config.py`):** Environment-only `MONGODB_URI`, verified TLS, SSRF protections (private/loopback/link-local/IPv4-mapped/`.local`/`.internal`/redirect/MIME/size checks), and `ALLOW_DATA_MUTATIONS=false` by default.

---

## Verified Experimental Benchmarks (`n = 8,947` Real Corpus, `random_seed = 42`)

- **Multinomial Logistic Regression (Title-Only, `n_test = 1,150`):** Accuracy `66.9%`, Macro Precision `54.7%`, Macro Recall `61.3%`, **Macro F1 `56.4%`**, Weighted F1 `67.7%`; `2024-Q4` Temporal Holdout (`n = 1,225`): Accuracy `69.2%`, Macro F1 `51.3%`, Weighted F1 `69.9%`.
- **Baselines (`n_test = 1,150`):** OVR LogReg (`68.5%` Acc, `54.7%` Macro F1), SGD (`68.7%` Acc, `51.6%` Macro F1), Multinomial Naive Bayes (`64.3%` Acc, `43.2%` Macro F1).
- **Significance Regression (`0–5` Scale, `n_test = 1,343`):** MAE `0.4700` (vs mean baseline `0.6262`), RMSE `0.6008`, Within-1-Point Accuracy `97.62%`.
- **Local Generative LLM & Hybrid Benchmarks (`models/llm_hybrid_benchmark.json`, `n = 60` independent test):**
  - Baseline Zero-Shot `Qwen2.5-0.5B-Instruct`: `100%` valid JSON, `98.0%` cyber relevance, `100%` non-cyber rejection, `24.0%` attack Acc, `48.0%` industry Acc (`10,542.7 ms`).
  - Train-Only Few-Shot `Qwen2.5-0.5B-Instruct`: `34.0%` attack Acc, `42.0%` industry Acc, `91.7%` valid JSON, `20.0%` non-cyber rejection (`15,520.6 ms`).
  - Confidence-Aware Hybrid (`Qwen` + `Multinomial LogReg`): `52.0%` attack Acc (`0.497` Macro F1), `76.0%` industry Acc (`0.730` Macro F1) with explicit LLM vs ML provenance.
  - Standalone Trained Multinomial LogReg (`n = 50` slice): `72.0%` attack Acc (`0.728` Macro F1), `80.0%` industry Acc (`0.692` Macro F1); full industry test (`n = 1,343`): `69.1%` Acc / `70.7%` Weighted F1.
- **Multilingual NER (`Babelscape/wikineural-multilingual-ner` + `xx_ent_wiki_sm`, `n = 8`):** `8/8` (`100%`) regional accuracy across EN, DE, ES, RU, ZH, HI, and No-Geo cases.

---

## Software & Hardware Requirements

- **Hardware:** 8-core x64 CPU, 8–16 GB RAM (tested on 15.69 GB RAM, CPU-only `torch`), ~5 GB free disk for cached models and node modules. No GPU required.
- **Software:** Python `3.10+`, Node.js `18+` / `24+`, npm, optional MongoDB Atlas (local JSON fallback works offline), optional Docker Desktop.

---

## Installation & Execution

```powershell
# 1. Backend dependencies & spaCy multilingual model
pip install -r backend/requirements.txt
python -m spacy download xx_ent_wiki_sm

# 2. Frontend dependencies & production build
npm --prefix frontend install
npm --prefix frontend run build

# 3. Start Backend (FastAPI on :8000) and Frontend (Vite on :5173)
$env:PYTHONPATH = "."
uvicorn backend.app.main:app --host 127.0.0.1 --port 8000
npm --prefix frontend run dev -- --port 5173 --host 127.0.0.1
```

### Reproducible Test Execution

```powershell
# Unit, security, corpus, ML, SHAP, NER, sentiment, drift & recommender tests
python -m pytest backend/tests/test_security_phase1.py backend/tests/test_stats_engine.py backend/tests/test_corpus_and_ml.py backend/tests/test_ner_provider.py backend/tests/test_advanced_features.py backend/tests/test_pipeline.py backend/tests/test_llm_provider.py -v

# Self-contained live server + API + headless browser E2E suite
python backend/tests/run_self_contained_e2e.py
```

---

## Known Limitations & Pending External Actions

1. **External MongoDB Atlas Credential Rotation:** Legacy `mongodb+srv://` strings remain in earlier git history (`ced8624`–`0aaf10e`). No secrets remain in active config, and external Atlas password rotation must be completed by the account owner.
2. **Headline-Only Empirical Corpus:** `CyberNewsDataURLs.xlsx` does not contain full article bodies (`DrSufi/CyberNews` also lists `license: None`), bounding title-only ML accuracy compared to the IEEE paper's full-article GPT pipeline.
3. **Reference PDFs:** The original approved abstract PDF and IEEE base-paper PDF are not present in this workspace; verification used the audit matrices in `audit-reports/`.
4. **Social Media & News API Scope:** Authenticated X/Twitter, Reddit OAuth (`reddit.com/r/cybersecurity/.rss` returned HTTP `404`), and commercial News APIs are not configured; free public RSS/advisory feeds (**CISA Advisories XML**, **BleepingComputer RSS**, **HN Security RSS**) and user-submitted social posts work cleanly.
5. **Docker Runtime:** `docker compose config -q` passes and `cyber-media-bias-frontend` built cleanly, while live `docker compose up` smoke testing remains **UNVERIFIED** due to host `dockerDesktopLinuxEngine` pipe disconnection during the `backend` dependency build.

---

## Documentation, Live UI Previews & Audit Index

- **Live Rendered UI Captures (Headless Chrome):**
  - [Dashboard Overview](docs/screenshots/dashboard.png) (`8,947` events, Chi-square & Cramér's V diagnostics, heatmap)
  - [Real-Time LLM + NER + SHAP Analyzer](docs/screenshots/analyzer.png)
  - [Empirical Methodology View](docs/screenshots/methodology.png)
- [Architecture & Project Report](docs/ARCHITECTURE_AND_PROJECT_REPORT.md)
- [Abstract Requirements Matrix](audit-reports/ABSTRACT_REQUIREMENTS_MATRIX.md)
- [IEEE Base-Paper Comparison](audit-reports/IEEE_COMPARISON.md)
- [Model & Data Integrity Audit](audit-reports/MODEL_AND_DATA_INTEGRITY_AUDIT.md)
- [Pending Tasks Checklist](audit-reports/PENDING_TASKS_CHECKLIST.md)
- [Project Completion Status](audit-reports/PROJECT_COMPLETION_STATUS.md)
- [Submission Checklist](audit-reports/SUBMISSION_CHECKLIST.md)
