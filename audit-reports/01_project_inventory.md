> [!WARNING]
> **SUPERSEDED HISTORICAL AUDIT (29 Nov 2026):** This early report contains outdated completion, dataset-scale, and model claims that conflict with verified repository evidence. See [PROJECT_AUDIT_REPORT.md](PROJECT_AUDIT_REPORT.md) and [PROJECT_COMPLETION_STATUS.md](PROJECT_COMPLETION_STATUS.md) for current verified status.

# 01. Complete Project Inventory & Architecture Discovery

**Project Name:** CyberBiasLens Pro (`cyber-media-bias-analyzer`)  
**Audit Date:** November 29, 2026  
**Auditor:** Senior Software Architect, IEEE Research Reviewer & ML/DL Research Auditor  
**Repository Working Directory:** `c:\Users\Welcome\Desktop\Final Projects\Rahul\Code Files\cyber-media-bias-analyzer`  

---

## 1. Executive Summary of Assets

This comprehensive inventory catalogs all codebase components, data assets, configuration items, test harnesses, and external deployments of the **CyberBiasLens Pro** project. The project was constructed to implement, empirically evaluate, and significantly extend the computational media bias quantification framework published by **Fahim K. Sufi** in *IEEE Transactions on Computational Social Systems (TCSS)*, Dec 2025: *"A New Computational Method for Quantification and Analysis of Media Bias in Cybersecurity Reporting"*.

---

## 2. Reference Documents Inspected

| Document Title | File Path / Source | Pages / Scope | Key Contents Extracted |
| :--- | :--- | :--- | :--- |
| **Approved Project Abstract** | `c:\Users\Welcome\Desktop\Final Projects\Rahul\A_New_Computational_Method_for_Quantification_and_Analysis_of_Media_Bias_in_Cybersecurity_Reporting   Abstract.pdf` | 5 Pages | Problem statement, 4 proposed core extensions (Real-Time Analyzer, Multilingual/Social Media, SHAP Explainability, Longitudinal Drift & Balanced Recommendations), System Architecture, Hardware/Software specs. |
| **IEEE Base Research Paper** | `c:\Users\Welcome\Desktop\Final Projects\Rahul\Media_Bias_in_Cybersecurity_Reporting IEEE paper.pdf` | 10 Pages (IEEE TCSS Dec 2025) | 1.23M news items $\to$ 9,314 events across 144 outlets; Structured attribute extraction ($E$); Chi-Square tests of independence (Table III); Shannon Entropy $H(X)$ (Fig 4); Multinomial Logistic Regression vs. baselines (Table V, Fig 10); Bayesian posteriors. |

---

## 3. Technology Stack & Runtime Environment

### 3.1 Backend Stack
- **Language & Runtime:** Python 3.11+ / Python 3.14 (Windows 10/11 x64)
- **Web Framework:** FastAPI `0.115.6` with ASGI server `uvicorn 0.34.0`
- **Validation & Serialization:** Pydantic `2.10.4` & `pydantic-settings 2.7.0`
- **Statistical & ML Computing:**
  - `numpy 2.2.1`, `scipy 1.15.0` (Chi-Square contingency tests, Shannon Entropy, KL Divergence, Dirichlet priors)
  - `scikit-learn 1.6.0` (Multinomial Logistic Regression, Logistic Regression OVR, Multinomial Naive Bayes, SGDClassifier, TF-IDF Vectorizer)
  - `shap 0.46.0` (Additive feature attributions and token importance)
- **Data Persistence:**
  - `motor 3.6.0` / `pymongo 4.10.1` targeting MongoDB Atlas Cluster (`Cluster0` / `ac-eij3iqp`)
  - Resilient In-Memory Fallback Store (`141` structured articles pre-seeded) with automatic reconnection detection.
- **NLP & Ingestion:**
  - Standard library regex & `urllib.parse` for URL domain normalization
  - Multilingual heuristic translation & transliteration normalization fallback pipeline

### 3.2 Frontend Stack
- **Framework & Tooling:** React `18.3.1`, TypeScript `5.6.2`, Vite `5.4.11`
- **Styling & Layout:** Tailwind CSS `3.4.17`, PostCSS `8.4.49`, Lucide React icons (`0.468.0`)
- **Data Visualization:** Recharts `2.15.0` (Bar, Line, Scatter, Treemap, Pie, Radar charts)
- **HTTP Client:** Native `fetch` with Vite development proxy (`/api` $\to$ `http://127.0.0.1:8088`) and Vercel serverless rewrites

---

## 4. Complete Codebase Directory Map

```text
cyber-media-bias-analyzer/
├── .env                              # Production credentials (MongoDB Atlas, port configs)
├── .env.example                      # Template configuration file
├── docker-compose.yml                # Containerized multi-service orchestration
├── package.json                      # Root configuration & scripts
├── README.md                         # Comprehensive project documentation
├── vercel.json                       # Vercel deployment & API rewrite configuration
│
├── audit-reports/                    # 9 Formal Audit & IEEE Verification Reports
│   ├── 01_project_inventory.md       # (This file) Complete codebase catalog
│   ├── 02_abstract_requirement_matrix.md
│   ├── 03_ieee_basepaper_comparison.md
│   ├── 04_codebase_functional_audit.md
│   ├── 05_experimental_results_comparison.md
│   ├── 06_novelty_and_enhancements.md
│   ├── 07_missing_features_and_gaps.md
│   ├── 08_testing_and_reproducibility.md
│   └── 09_final_audit_summary.md
│
├── data/                             # Dataset storage & seed generator
│   ├── raw/
│   │   └── sample_articles.json      # 10 comprehensive multi-source articles
│   ├── processed/
│   │   └── structured_cyber_events.json # 141 structured threat events (2024–2025)
│   ├── benchmarks/                   # ML evaluation outputs & model checkpoints
│   └── generate_seed_data.py         # Deterministic seed generator for 141 events
│
├── backend/                          # FastAPI Backend Application
│   ├── Dockerfile                    # Container definition for Render deployment
│   ├── requirements.txt              # Pinned Python package dependencies
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py                   # Application entrypoint, CORS, lifespan training
│   │   ├── config.py                 # Pydantic Settings & environment manager
│   │   ├── db/
│   │   │   ├── __init__.py
│   │   │   └── mongo.py              # Resilient MongoDB client with in-memory fallback
│   │   ├── models/
│   │   │   ├── __init__.py
│   │   │   └── schemas.py            # Complete Pydantic request/response schemas
│   │   ├── routes/
│   │   │   ├── __init__.py
│   │   │   ├── analyze.py            # Live URL/Text analyzer with SHAP attribution
│   │   │   ├── compare.py            # Pairwise source contrast & cross-source divergence
│   │   │   ├── debias.py             # Neutral technical de-biasing rewrite engine
│   │   │   ├── events.py             # CRUD & search for 141 threat events
│   │   │   ├── export.py             # CSV / JSON audit report exporter
│   │   │   ├── live_monitor.py       # Live RSS Threat Harvester & Bias Alert Monitor
│   │   │   ├── models_eval.py        # ML benchmark routes (Multinomial vs. Baselines)
│   │   │   └── stats.py              # Chi-Square, Shannon Entropy, KL Div, Bayesian
│   │   └── services/
│   │       ├── __init__.py
│   │       ├── analytics.py          # Empirical distributions & baseline comparisons
│   │       ├── bayesian_engine.py    # Conjugate Dirichlet-Multinomial posteriors
│   │       ├── debiaser.py           # Regex & linguistic hype stripper
│   │       ├── enhancements.py       # SSTI, Credibility Matrix, Story Clustering
│   │       ├── extractor.py          # Rule/Regex/TF-IDF attribute & significance extractor
│   │       ├── ingestion.py          # Web scraping, RSS harvester, Multilingual pipeline
│   │       ├── ml_classifier.py      # Scikit-learn models & SHAP explainability
│   │       └── stats_engine.py       # Chi2 contingency, Shannon Entropy, KL divergence
│   └── tests/                        # Backend Test Suite (41 tests, 100% passing)
│       ├── test_advanced_features.py # Tests for SSTI, debiaser, Bayesian simulation
│       ├── test_e2e_full.py          # End-to-end API test suite (34 endpoints)
│       ├── test_frontend_e2e.py      # Frontend route & contract verification
│       ├── test_pipeline.py          # Attribute extraction & ingestion verification
│       └── test_stats_engine.py      # Mathematical verification of Chi2, Entropy, KL
│
└── frontend/                         # React 18 + TypeScript + Vite Application
    ├── index.html                    # Single-page application root
    ├── package.json                  # Frontend dependencies and build scripts
    ├── tsconfig.json                 # TypeScript strict compiler configuration
    ├── vite.config.ts                # Vite dev server with proxy settings
    ├── tailwind.config.js            # Design tokens, color palette, dark mode styles
    └── src/
        ├── App.tsx                   # Main layout, 11-tab navigation bar, footer
        ├── main.tsx                  # React DOM root entrypoint
        ├── index.css                 # Global styles and Tailwind directives
        ├── components/
            ├── BalancedSourcePanel.tsx      # Balanced, high-entropy alternative recommender
            ├── BayesianInferenceView.tsx    # Posterior probability distributions & Simulator
            ├── ChiSquareView.tsx            # Contingency tables & Chi-square hypothesis tests
            ├── CredibilityMatrix.tsx        # Source Credibility vs. Bias 4-Quadrant Scatter
            ├── DeBiasingAssistant.tsx       # Live sensational-to-technical neutral rewriter
            ├── EchoChamberIndex.tsx         # Cross-source consensus vs. echo-chamber gauge
            ├── EntropyAndDriftChart.tsx     # Shannon entropy rankings & 8-quarter drift lines
            ├── EventList.tsx                # Filterable, sortable 141-event corpus browser
            ├── Header.tsx                   # Professional header with live backend status indicator
            ├── LiveAlertMonitor.tsx         # Threshold-based custom bias notification rules
            ├── LiveBiasAnalyzer.tsx         # Real-time URL/text analyzer with SHAP explanations
            ├── MLModelComparison.tsx        # Model performance metrics (Multinomial vs Baselines)
            ├── NarrativeBlindSpot.tsx       # Over/under-reporting baseline variance detector
            ├── RegionalNarrativeGap.tsx     # Multilingual & regional framing divergence viewer
            ├── SSTIPlot.tsx                 # Sensationalism vs Technical Substance 2D plane
            └── StoryDivergenceView.tsx      # Automated semantic story clustering & divergence
```

---

## 5. Live Production Deployments

The application is deployed live and fully functional in cloud production:

1. **Backend Web Service (FastAPI / Render):**
   - **URL:** `https://cyber-media-bias.onrender.com`
   - **Interactive API Documentation:** `https://cyber-media-bias.onrender.com/docs`
   - **Health Endpoint:** `https://cyber-media-bias.onrender.com/api/health`
   - **Status:** Healthy (`HTTP 200`), serving all statistical, machine learning, and live analysis endpoints.

2. **Frontend Web Application (React / Vercel):**
   - **URL:** `https://cyber-media-bias.vercel.app`
   - **Status:** Active (`HTTP 200`), fully wired to backend via Vercel edge rewrite proxy.

---

## 6. Audit Inventory Verification Checklist

- [x] Approved Abstract identified, parsed, and cataloged.
- [x] IEEE Base Research Paper identified, parsed, and cataloged.
- [x] Backend source code and mathematical modules cataloged.
- [x] Frontend React components and interactive views cataloged.
- [x] Pre-seeded structured threat event corpus (141 events) located.
- [x] Comprehensive test suite (41 tests) verified.
- [x] Live public deployments on Render and Vercel verified operational.
