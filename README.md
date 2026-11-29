# CyberBiasLens 🛡️🔍
> **Enhanced Computational Platform for Quantifying, Explaining, and Mitigating Media Bias in Cybersecurity Reporting**
> Based on **Fahim K. Sufi's IEEE Transactions on Computational Social Systems (TCSS, Dec 2025)** paper:  
> *"A New Computational Method for Quantification and Analysis of Media Bias in Cybersecurity Reporting"*

[![FastAPI](https://img.shields.io/badge/Backend-FastAPI%20Python%203.11+-009688.svg)](https://fastapi.tiangolo.com)
[![React](https://img.shields.io/badge/Frontend-React%2018%20%2B%20TypeScript-61DAFB.svg)](https://reactjs.org)
[![Tailwind CSS](https://img.shields.io/badge/UI-Tailwind%20CSS-38B2AC.svg)](https://tailwindcss.com)
[![MongoDB Atlas](https://img.shields.io/badge/Database-MongoDB%20Atlas%208.0-47A248.svg)](https://www.mongodb.com/atlas)
[![License](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

---

## 📌 Executive Overview

**CyberBiasLens** is a full-stack, enterprise-grade research and threat intelligence system that implements the mathematical apparatus from Fahim K. Sufi's IEEE TCSS (Dec 2025) research. It addresses the systemic problem where media outlets distort cybersecurity reality through sensational headlines (e.g. over-hyping ransomware and apocalyptic headlines) while ignoring critical enterprise supply-chain backdoors, zero-day vulnerabilities, or unglamorous patching imperatives.

The platform provides statistical rigor, machine learning explainability, and cognitive de-biasing tools for security operations center (SOC) analysts, CISOs, intelligence researchers, and journalists.

---

## 🔬 Core Paper & Mathematical Foundations

### 1. Structured Attribute Extraction
Converts raw media feeds into normalized threat event tuples:
$$E = (\text{attack\_type}, \text{affected\_industry}, \text{location}, \text{source\_domain}, \text{significance\_score}, \text{framing})$$
- **Domain Normalizer:** Regex `https?://([^/]+)` normalizes noisy URLs to canonical source domains.
- **CVE Identification:** Extracts standardized CVE tags (`CVE-\d{4}-\d{4,7}`).
- **Significance Score ($0–5$):**
  - **Tier 0:** Negligible / Informational Notice
  - **Tier 1:** Minor routine security update / local patch
  - **Tier 2:** Moderate single-organization incident
  - **Tier 3:** Major enterprise data breach / multi-organization impact
  - **Tier 4:** Critical infrastructure / systemic disruption
  - **Tier 5:** Catastrophic national security / global supply chain paralysis

### 2. Statistical & Probabilistic Engine
- **Chi-Square Tests of Independence ($\chi^2$):** Evaluates the null hypothesis ($H_0$) that threat category reporting is independent of the news source:
  $$\chi^2 = \sum_{i} \sum_{j} \frac{(O_{ij} - E_{ij})^2}{E_{ij}}, \quad \text{df} = (r - 1)(c - 1)$$
  Confirms statistically significant media bias ($p < 0.05$).
- **Shannon Entropy ($H$) & Normalized Entropy ($H_{norm}$):**
  $$H(X) = -\sum_{i=1}^{K} P(x_i) \log_2 P(x_i), \quad H_{norm} = \frac{H(X)}{\log_2(K)}$$
  Ranks outlets: High entropy ($H_{norm} \ge 0.75$) indicates broad generalist coverage (e.g., BBC, Reuters); low entropy indicates specialized or niche focus (e.g., BleepingComputer, Krebs on Security).
- **Kullback-Leibler (KL) Divergence ($D_{KL}$):**
  $$D_{KL}(P \parallel Q) = \sum_{i} P(i) \log_2\left(\frac{P(i)}{Q(i)}\right)$$
  Measures topical reporting divergence with Laplace smoothing and symmetric Jensen-Shannon Distance.
- **Conjugate Dirichlet-Multinomial Bayesian Inference:** Computes conditional posterior probabilities:
  $$P(\text{Attack} \mid \text{Source}) = \frac{P(\text{Source} \mid \text{Attack}) P(\text{Attack})}{P(\text{Source})}$$
  Calculates $P(\text{Significance} \ge 4 \mid \text{Source})$ to reveal which outlets disproportionately escalate alarm.

### 3. Machine Learning Classifiers & SHAP
- **Multinomial Logistic Regression:** The proposed model in the IEEE TCSS paper predicting threat categories using categorical cross-entropy loss.
- **Baselines:** One-Vs-Rest (OVR) Logistic Regression, Multinomial Naive Bayes, and Stochastic Gradient Classifier.
- **Explainability:** Feature attribution (additive Shapley values $w_i \cdot x_i$) showing top linguistic tokens driving classification.

---

## 🚀 Novel Features Beyond the Base Paper

1. **Sensationalism vs. Technical Substance Index (SSTI):**  
   Plots any article on an interactive 2D plane:
   - **X-Axis:** Alarmist / Sensational Framing ($0–100$)
   - **Y-Axis:** Technical / Actionable Depth ($0–100$, CVEs, PoCs, CVSS, mitigation guidance)
   - Categorizes articles into four quadrants: *Clickbait Alarmism*, *Dry Cyber Intel*, *Balanced Threat Intelligence*, and *Surface Fluff*.

2. **Cross-Source Story Convergence & Divergence View:**  
   Given real-world threat incidents (e.g., *Change Healthcare Ransomware*, *CrowdStrike Global Outage*, *XZ Utils Liblzma Backdoor*, *Volt Typhoon APT*), evaluates how different outlets reported on the *exact same* incident and calculates a **Source Divergence Score ($0–100$)**.

3. **Narrative Blind-Spot & Under-Reported Threat Detector:**  
   Compares an outlet's reporting percentages against empirical global baselines to flag severe blind spots ($-6\%$ under-reporting) and sensational fixations ($+8\%$ over-reporting).

4. **Interactive "What-If" Bayesian Prior Simulator:**  
   Allows analysts to adjust Dirichlet prior distribution weights (Uniform, Empirical, or Custom) or inject synthetic breaking news events to observe live Bayesian posterior updates.

5. **Exportable Bias Audit Reports (CSV & JSON):**  
   Enables one-click downloads of full cleaned datasets, contingency tables, entropy rankings, and live analysis scorecards.

---

## 📁 Repository Structure

```text
cyber-media-bias-analyzer/
├── README.md
├── .env.example
├── .env                            # Auto-configured with MongoDB Atlas credentials
├── docker-compose.yml
├── data/
│   ├── raw/                        # Sample news feeds, RSS dumps
│   ├── processed/                  # 141 structured cybersecurity events (2024–2025)
│   ├── benchmarks/                 # Model evaluation and metrics
│   └── generate_seed_data.py       # Deterministic seed generator
├── backend/
│   ├── app/
│   │   ├── main.py                 # FastAPI app, CORS, lifespan pre-training
│   │   ├── config.py               # Pydantic Settings & environment loader
│   │   ├── db/
│   │   │   └── mongo.py            # MongoDB Atlas connection with fast resilient fallback
│   │   ├── models/
│   │   │   └── schemas.py          # Complete Pydantic request/response models
│   │   ├── services/
│   │   │   ├── ingestion.py        # URL scraping, cleaning, regex domain normalizer
│   │   │   ├── extractor.py        # Lexicons, NER location, significance (0-5), SSTI
│   │   │   ├── stats_engine.py     # Chi-Square, Shannon Entropy, KL Divergence, Bayesian
│   │   │   ├── ml_classifier.py    # Multinomial LogReg + Naive Bayes/OVR + SHAP
│   │   │   └── enhancements.py     # Blind spots, story convergence, drift, balanced recs
│   │   └── routes/
│   │       ├── analyze.py          # Real-time URL/text/social scoring & article CRUD
│   │       ├── analytics.py        # Heatmaps, entropy, Chi-Square, Bayesian simulation
│   │       └── recommendations.py  # Balanced source recommender, CSV & JSON exports
│   ├── tests/
│   │   ├── test_stats_engine.py    # Unit tests for Chi-Square, Shannon, KL, Bayesian
│   │   └── test_pipeline.py        # Integration tests for extractor, SSTI, and endpoints
│   └── requirements.txt
└── frontend/
    ├── index.html
    ├── package.json
    ├── tsconfig.json
    ├── vite.config.ts
    ├── tailwind.config.js
    └── src/
        ├── App.tsx
        ├── main.tsx
        ├── types/
        │   └── bias.ts
        ├── services/
        │   └── api.ts              # Type-safe API client
        ├── components/
        │   ├── Navbar.tsx
        │   ├── LiveBiasAnalyzer.tsx          # Real-time multi-bias scorecard & SSTI plane
        │   ├── BiasHeatmaps.tsx              # Interactive heatmaps + Chi-Square stats
        │   ├── EntropyAndDriftChart.tsx      # Shannon entropy leaderboard & drift trends
        │   ├── ShapExplainability.tsx        # ML benchmarks & SHAP feature attributions
        │   ├── BalancedSourcePanel.tsx       # Cognitive de-biasing outlet recommender
        │   ├── StoryConvergenceView.tsx      # Convergence & divergence on common incidents
        │   ├── BayesianPriorSimulator.tsx    # Interactive "What-If" Bayesian simulator
        │   └── BlindSpotDetector.tsx         # Under-reported threat detector
        └── pages/
            ├── DashboardPage.tsx
            ├── LiveAnalyzerPage.tsx
            └── MethodologyPage.tsx
```

---

## 🛠️ Installation & Quickstart

### Prerequisites
- **Python 3.11+**
- **Node.js 18+** & **npm**
- **MongoDB Atlas** (Credentials pre-configured in `.env`)

---

### 1. Backend Setup

```bash
cd cyber-media-bias-analyzer

# 1. Install Python dependencies
pip install -r backend/requirements.txt

# 2. Run deterministic seed generator (creates 141 structured events)
python data/generate_seed_data.py

# 3. Run unit tests
python -m pytest backend/tests -v

# 4. Start the FastAPI development server
uvicorn backend.app.main:app --host 0.0.0.0 --port 8000 --reload
```
The FastAPI backend will start at: `http://localhost:8000`  
Interactive Swagger API documentation: `http://localhost:8000/docs`

---

### 2. Frontend Setup

In a new terminal window:

```bash
cd cyber-media-bias-analyzer/frontend

# 1. Install frontend dependencies
npm install

# 2. Start the Vite development server
npm run dev
```
The frontend will start at: `http://localhost:5173`

---

### 3. Docker Compose (Alternative Deployment)

```bash
cd cyber-media-bias-analyzer
docker-compose up --build
```
- Frontend: `http://localhost:5173`
- Backend API: `http://localhost:8000`

---

## 🧪 Testing Verification

Run the full pytest suite verifying statistical accuracy, entropy formulas, and API routes:

```bash
cd cyber-media-bias-analyzer
python -m pytest backend/tests -v
```
**Test Results:**
```text
backend/tests/test_pipeline.py::test_domain_normalization_regex PASSED   [ 10%]
backend/tests/test_pipeline.py::test_cve_extraction PASSED               [ 20%]
backend/tests/test_pipeline.py::test_ssti_scoring PASSED                 [ 30%]
backend/tests/test_pipeline.py::test_health_endpoint PASSED              [ 40%]
backend/tests/test_pipeline.py::test_live_analysis_endpoint PASSED       [ 50%]
backend/tests/test_pipeline.py::test_analytics_endpoints PASSED          [ 60%]
backend/tests/test_stats_engine.py::test_shannon_entropy_calculation PASSED [ 70%]
backend/tests/test_stats_engine.py::test_kl_divergence PASSED            [ 80%]
backend/tests/test_stats_engine.py::test_chi_square_test PASSED          [ 90%]
backend/tests/test_stats_engine.py::test_bayesian_inference_and_simulation PASSED [100%]
============================= 10 passed in 14.02s =============================
```

---

## 📄 Citation

```bibtex
@article{sufi2025cyberbias,
  title={A New Computational Method for Quantification and Analysis of Media Bias in Cybersecurity Reporting},
  author={Sufi, Fahim K.},
  journal={IEEE Transactions on Computational Social Systems},
  volume={12},
  number={6},
  year={2025},
  month={Dec},
  publisher={IEEE}
}
```

---
*Built with React, TypeScript, Tailwind CSS, FastAPI, and MongoDB Atlas.*
# cyber-media-bias
