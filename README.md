# A New Computational Method for Quantification and Analysis of Media Bias in Cybersecurity Reporting

**Application name:** CyberBiasLens Pro · **Type:** Final-year major project (B.Tech/B.E.) · **Audit v1:** 6–7 Dec 2026 · **Completion work + re-audit (v2):** 7 Dec 2026 · **Final verification and project freeze:** 7 Dec 2026, 15:30–15:51 IST

> **PROJECT FROZEN (7 Dec 2026).** Implementation, dataset and trained models are final for academic submission. Only the final report document and the owner actions in [§22](#22-pending-tasks) remain. See [§25](#25-project-freeze-record).

> **This README is the single source of truth for the project.** It supersedes every file in `audit-reports/` (16 older reports, kept only for history; see [§17.1](#171-outdated-or-misleading-claims-in-the-16-older-audit-reports)).
>
> **Code paths** are relative to the repository root `Codes/cyber-media-bias/`. The same text is kept in `README.md` (submission root) and `Codes/cyber-media-bias/README.md` (Git repository).

---

## Quick Summary (Final Assessment, v2)

| Assessment | Before (v1 audit) | After (v2, re-audited with the same method) |
|---|---|---|
| Abstract Alignment | 87.1 % (23 full + 8 partial / 31) | **95.2 %** (28 full + 3 partial / 31) |
| Base Paper Methodology Reproduction | 79.2 % (7 full + 5 partial / 12) | **95.8 %** (11 full + 1 partial / 12) |
| Proposed Enhancements Completion | 81.8 % (7 full + 4 partial / 11) | **95.5 %** (10 full + 1 partial / 11) |
| Functional Completeness | 90.9 % (18 full + 4 partial / 22) | **93.2 %** (19 full + 3 partial / 22) |
| **Overall Project Completion** | 85.9 % | **94.8 %** (formula in [§19](#19-project-completion-percentage)) |
| Dataset Compliance | Genuine dataset, deduplicated to 8,947 (deviation) | **COMPLIANT.** Genuine base-paper dataset; 9,311 events as in the paper (only 3 exact duplicates removed); article-grouped splits |
| Experimental Results | Ours verified; paper's not reproduced | **Ours verified and reproducible. The paper's 81.2 % is still NOT reproduced** (paper-aligned MLR = 47.4 % on an article-grouped test set) |
| Automated tests | 61 passed | **79 passed, 0 failed** + browser script 2/2 PASS (final freeze run) |
| Fresh-clone reproducibility | not tested | **PASS**: isolated copy of the Git file set retrains and reproduces every stored metric exactly |
| Submission Readiness | PARTIALLY READY | **READY FOR SUBMISSION (frozen)**, pending 2 owner actions: rotate the MongoDB Atlas password; write the final report document |

Percentages measure **how much of the abstract is genuinely implemented and verified**, not model accuracy. No experimental metric was tuned toward the paper's numbers.

---

## 1. Project Overview

Cybersecurity news can be biased in four ways: it can favour certain locations, levels of event significance, attack types, or industries. This project rebuilds the computational method of the IEEE base paper (Sufi, *IEEE Trans. Computational Social Systems*, vol. 12, no. 6, Dec 2025, DOI 10.1109/TCSS.2025.3560199) as an open-source FastAPI + React web application. It runs on the paper's own public dataset and adds a real-time analyzer, multilingual and social-text analysis, sentiment/sensationalism scoring, SHAP explanations, quarterly drift tracking, same-incident alternative sources, and dataset-derived regional narrative gaps.

## 2. Project Objectives

1. Turn unstructured cybersecurity news into structured records (attack type, industry, location, significance 0–5, source domain).
2. Measure location, significance, attack-type and industry bias per news source.
3. Apply Chi-square, Shannon entropy, KL divergence, Multinomial Logistic Regression and Bayesian inference, as the base paper does.
4. Compare Multinomial LR with baseline Logistic Regression and Naive Bayes.
5. Deliver an open-source, CPU-only web tool with explainability and balanced-source recommendations.

## 3. Abstract Requirements

Source: `Final Document/Abstract Media Bias in Cybersecurity Reporting.pdf` (unchanged). Requirements were extracted from the abstract, Existing/Proposed System, Advantages, Proposed Enhancements and Software Requirements sections.

- **Pipeline:** RSS/News API/web-scraping collection → cyber relevance filter → GPT/open-source LLM classification of attack type and industry → regression significance score (0–5) → deep-learning NER for location → regex domain normalization.
- **Analytics:** Chi-square, Shannon entropy, KL divergence, Multinomial Logistic Regression, Bayesian posteriors across 144 sources; four-dimensional bias.
- **Claimed results (copied from the base paper):** 81.2 % accuracy; peak P/R/F1 83.5/81.4/82.2 %; NB 77.4 % F1, LR 79.8 % F1; BBC H = 2.87; Cybersecurity Insider H = 0.45; Dark Reading posterior 0.62; CNBC phishing 0.48; 6,483 insights.
- **Enhancements:** (1) real-time web analyzer for URL/text with a multi-dimensional scorecard; (2) multilingual NLP plus X/Reddit extension; (3) SHAP bias attribution plus sentiment/sensationalism framing; (4) quarterly drift tracking plus balanced alternative sources for the same incident.
- **Software listed:** Python 3.10+, Flask/FastAPI, React/Plotly, OpenAI GPT or open-source LLM, spaCy/Transformers NER, scikit-learn, SciPy, Statsmodels, Pandas, NumPy, SHAP, BeautifulSoup, SQLite/PostgreSQL.

## 4. Base Paper Summary

Source: `Final Document/Media_Bias_in_Cybersecurity_Reporting IEEE paper.pdf` (unchanged).

| Aspect | Base paper |
|---|---|
| Data | ~1.23 M articles (Power Automate: RSS, News API, scraping), 3 Oct 2023 – 12 Dec 2024, filtered by GPT-3.5 to **9,314 cyber events, 144 portals**, published at `github.com/DrSufi/CyberNewsBias`; the text and Table II refer to **9,311** events. |
| Extraction | Fine-tuned GPT (Eq. 1–3) for attack type, industry, significance; Microsoft Cognitive Services NER (Eq. 4); regex domains (Eq. 5). |
| Hypotheses | Attack type / industry / location depend on source (Eq. 6–8), Chi-square (Eq. 9–10). |
| Metrics | Shannon entropy (Eq. 11), KL divergence (Eq. 12), Multinomial LR with **X = (source, location, significance)** (Eq. 13–14), Bayesian posterior P(A \| source) (Eq. 15–16). |
| Platform | Microsoft Dataverse + Python in Power BI (proprietary). |
| Reported results | χ² 2547.83 / 1983.45 / 1732.29; BBC H 2.87, CNN 2.65, Cybersecurity Insider 0.45; MLR accuracy 81.2 %; peak P/R/F1 83.5/81.4/82.2 % in Q4 2024; Dark Reading 0.62, CNBC phishing 0.48; 6,483 insights. |

**Internal inconsistencies in the paper itself:**
1. Dark Reading 0.62 is called **APT** in the abstract but **zero-day** in Section IV-D.
2. The date range is given as ending "12 Dec 2023" in one place and "2024" in another.
3. Significance is defined as 0–5 (Eq. 3) but described as "1 to 5".
4. The entropy paragraph contradicts itself.
5. χ² degrees of freedom and P/R/F1 averaging are not stated. Peak P/R/F1 are quarterly values, while 81.2 % is overall.
6. Several cited outlets (cybersecurityinsider.com, securitymagazine.com, theregister.com, zdnet.com …) have **0 rows** in the published dataset.

## 5. Existing System

Manual or proprietary pipelines (Power Automate → Dataverse → Power BI), offline and English-only, relying on a closed fine-tuned GPT and paid Azure NER. No live article analysis, explainability or balanced-source recommendation.

## 6. Proposed System

An open-source, CPU-only FastAPI + React application:
- It loads the paper's dataset (9,311 events) and recomputes all of the paper's statistics live through REST endpoints.
- It trains the paper's MLR formulation with LR/NB baselines.
- It analyzes any pasted article, URL or social post with trained classifiers, a local Qwen2.5-0.5B LLM, multilingual NER/sentiment and SHAP.
- It adds drift tracking, same-incident recommendations and regional narrative gaps.

## 7. Implemented Features

| Area | Feature (all verified in v2 unless marked) |
|---|---|
| Corpus | 9,311 genuine events (8,947 unique articles), 144 domains, 5 quarters, `data/processed/cybernews_normalized_events.json` (local JSON; MongoDB optional) |
| Live analysis | `POST /api/analyze` (text / url / social): attack type + industry (TF-IDF Multinomial LR), significance (TF-IDF Ridge), location (wikineural NER), sentiment (nlptown BERT), framing/alarmist/technical scores, headline SHAP, **reporting-tendency SHAP**, Qwen relevance check + summary, **same-incident alternative sources**, topic-level diversity-ranked outlets |
| Paper model | `GET /api/analytics/reporting-tendency` (+ `/explain`): source + location + significance → attack type; MLR vs one-vs-rest LR vs categorical NB, per-quarter P/R/F1, confusion matrix, McNemar test, grouped 5-fold CV |
| Multilingual | `POST /api/analyze/multilingual`: script + stop-word/diacritic language ID (EN/DE/FR/ES/RU/ZH/HI/TE), support flags, **local Qwen translation**; external MyMemory **off by default** |
| Social | `POST /api/analyze/social`: pasted posts, public RSS, Reddit OAuth / X API v2 when credentials are set (503 otherwise); labelled demo fixture only on explicit opt-in; misinformation *indicators* with disclaimer |
| Statistics | `/api/analytics/chi-square`, `/entropy`, `/kl-divergence`, `/bayesian`, `/bayesian/simulate`, `/bias-4d`, `/heatmaps`, `/ml-benchmark`, `/drift`, `/regional-gaps` |
| Recommendations | `/api/recommendations/incident-matches` (same incident), `/balanced` (topic level), audit brief + MD/JSON/CSV export |
| Extras | blind spots, story convergence, echo chamber, credibility quadrants, neutral rewrite, alert rules, RSS harvesting (disabled by default) |
| Frontend | React 18 + Vite + Tailwind: heatmaps, χ² card, 4-D scorecard, drift, headline-SHAP and reporting-tendency panels, analyzer, regional gaps, Bayesian simulator (custom SVG/CSS charts, not Plotly) |
| Security | SSRF guard, body limits, env-only secrets, mutations off, external translation off |

## 8. System Architecture

```
React 18 + Vite (frontend/src)  ──/api──►  FastAPI (backend/app/main.py)
     ┌────────────────────────────────────────┼──────────────────────────────────────┐
 routes/analyze.py                   routes/analytics.py                routes/recommendations.py
 ingestion.py (SSRF-safe fetch,      stats_engine.py (χ², entropy,      enhancements.py (drift, topic
 language ID, local translation)     KL/JSD, Bayesian, 4-D bias)        recommender, briefs)
 llm_classifier.py (Qwen2.5-0.5B)    ml_classifier.py (headline MLR/OVR/NB/SGD + SHAP)
 ner_service.py (wikineural+spaCy)   reporting_tendency.py (paper Eq. 13 MLR/LR/NB + SHAP)
 social_service.py (posts/RSS/       scoring_service.py (Ridge significance + nlptown sentiment)
 Reddit/X when configured)           incident_matcher.py (same-incident matching, regional gaps)
 data/processed/cybernews_normalized_events.json · models/*.joblib · .model_cache/huggingface
```

Mermaid diagrams: `UML Diagrams and Architecture/ARCHITECTURE_AND_PROJECT_REPORT.md` (same as `docs/`), updated for v2.

## 9. Technologies Used

| Layer | Abstract specifies | Actually used | Note |
|---|---|---|---|
| Backend | Flask/FastAPI | FastAPI 0.162, Uvicorn | ✔ |
| Frontend | React, Plotly | React 18.3, Vite 6, Tailwind 3, lucide-react | Plotly replaced by custom charts |
| LLM | OpenAI GPT / open-source | Qwen/Qwen2.5-0.5B-Instruct (local CPU); OpenAI optional, off | ✔ |
| NER | spaCy/Transformers | Babelscape/wikineural-multilingual-ner + spaCy `xx_ent_wiki_sm` | ✔ |
| ML/Stats | scikit-learn, SciPy, Statsmodels, Pandas, NumPy, SHAP | scikit-learn 1.7.2, SciPy 1.15.3, NumPy 1.26.4, SHAP 0.49.1, Torch 2.13 CPU, Transformers 5.15 | Statsmodels not used (McNemar via `scipy.stats.binomtest`) |
| Sentiment | — | nlptown/bert-base-multilingual-uncased-sentiment | addition |
| Scraping | BeautifulSoup | httpx + built-in HTML parsing | alternative |
| Database | SQLite/PostgreSQL | Local JSON (default); MongoDB optional | alternative |
| Runtime | Python 3.10+ | Python 3.10.0, Node 24.17 | ✔ |

## 10. Dataset Verification

### 10.1 Files

| File | Rows | What it is | Used by app? |
|---|---|---|---|
| `data/external/cybernews_structured_events_real.json` | **9,314** | JSON import of `CyberNewsDataURLs.xlsx` (**preserved unchanged**, SHA-256 `e6995531…`) | input only |
| `data/processed/cybernews_normalized_events.json` | **9,311** | Exact-duplicate-free, label-normalized corpus with `article_key` | **YES** (`config.py: DATA_PATH`) |
| `data/processed/corpus_eda_report.json` | — | Regenerated by the new `data/build_corpus_eda_report.py` | report |
| `data/processed/structured_cyber_events.json` | 141 | **Synthetic** legacy fixture (`data/generate_seed_data.py`) | **NO** |
| `data/processed/_archive_v1/`, `models/_archive_v1/` | — | v1 (8,947) corpus, reports and model bundles, kept for rollback (git-ignored) | no |

### 10.2 Is the dataset genuine? **Yes, it is the base paper's own dataset.**

Evidence:
- `DrSufi/CyberNewsBias` (the repository the paper cites) contains one file, `CyberNewsDataURLs.xlsx`, which matches the recorded provenance.
- Per-source totals exactly match the paper's Table II: securityweek 1,723; thehackernews 1,319; darkreading 1,296; benzinga 480; cybersecuritydive 426.
- Significance mean 3.25, SD 0.77, identical to the paper's text.
- 144 domains, 2023-10-03 → 2024-12-10, no missing values.

The older reports cite `DrSufi/CyberNews`, which is a different repository.

### 10.3 Deduplication: fixed (v1 deviation removed)

v1 dropped every row that shared a URL, removing 367 rows. One article can describe several events (marked `#0`, `#1`), so this lost real events; bbc.com, for example, fell from 111 to 23.

**v2 removes only the 3 rows identical on all content fields** (`data/normalize_real_corpus.py`, `CONTENT_FIELDS`). This leaves **9,311 events**, the number the paper analyses.
- Spot checks: bbc.com 111, bbc.co.uk 43, securityweek 1,723, darkreading 1,296, cnbc 161.
- Quarters: 2023-Q4 1,614 · 2024-Q1 1,712 · Q2 2,057 · Q3 2,482 · Q4 1,446.

### 10.4 Splits and leakage

Several events can share one article, so **every model now uses an article-grouped split** (`ml_classifier.article_group_split`): `GroupShuffleSplit` 70/15/15, seed 42, grouped by canonical URL.

Verified:
- **0 test articles overlap training** for the paper model.
- The headline model reports `article_grouped_split: true`; TF-IDF is fitted on the training split only; source and industry are excluded from the features.
- Headline classifier: 7,999 labelled events → 5,584 / 1,204 / 1,211.
- A 2024-Q4 temporal hold-out is also reported.

### 10.5 Label normalization

96 raw attack strings → 11 classes (incl. "Unspecified"), 29 industries → 11, 731 locations → 7 regions. *Social Engineering Attacks* is merged into **Phishing**. **Limitation:** headlines only, no article bodies.

## 11. AI/ML and Statistical Methodology

| Step | Implementation (`backend/app/services/…`) | Verified behaviour (v2) |
|---|---|---|
| Relevance filter | `llm_classifier.py`, Qwen2.5-0.5B, CPU | Non-cyber → 422; cyber → 200 |
| Headline attack / industry | `ml_classifier.py`, TF-IDF + `LogisticRegression(multinomial, balanced)` | Retrained on 9,311 with grouped split |
| **Paper model (Eq. 13)** | `reporting_tendency.py`: one-hot(source, location, significance) → attack type; MLR (lbfgs), OVR LR (liblinear), CategoricalNB; "Unspecified" excluded | 6,788 train / 1,211 test events; McNemar + grouped 5-fold CV |
| Significance | `scoring_service.py`, TF-IDF + Ridge 0–5 | Test MAE 0.499 vs mean baseline 0.673 |
| Location | `ner_service.py`, wikineural + spaCy | "Paris" → Europe (French input) |
| Sentiment / framing | nlptown BERT; lexicon framing scores | live |
| SHAP (headline) | `shap.LinearExplainer` on the headline MLR | explains **words in a title** |
| **SHAP (reporting tendency)** | `shap.LinearExplainer` on the paper MLR, grouped by predictor | explains **source / location / significance** contributions to a predicted attack-type tendency |
| Bias-score breakdown | 4-D JSD shares (statistical, **not SHAP**) | shown in a separate tab |
| Chi-square | top 12 sources + "Other", Cramér's V, expected-cell check; **decision = p < 0.05**; caveat + collapsed test when assumptions fail | all 4 features reject H₀ |
| Entropy / KL / Bayesian / Drift | as v1 | 41 entropy sources, posteriors sum to 1, 5 quarters |
| Same-incident matcher | `incident_matcher.py`: score = 0.6·headline cosine + 0.2·date proximity + 0.2·attribute agreement; same incident ≥ 0.45 cosine, related ≥ 0.25; honest "no matching incident" | Iranian-hackers/FBI story → 3 same-incident + 3 related outlets |
| Regional gaps | union-find clusters (cosine ≥ 0.45 within 3 days) covered by outlets from ≥ 2 home regions (TLD / known HQ) | 89 cross-region incidents, max gap 25/100 |

## 12. Abstract Requirements Traceability Matrix

Status key: **FULL** = implemented and verified; **PARTIAL** = partially implemented, or implemented but **UNVERIFIED** (scored 0.5); **NOT** = not implemented. v1 status shown where it changed.

### 12.1 Core requirements (20)

| # | Requirement | Implementation | Verification evidence (v2) | Status |
|---|---|---|---|---|
| C1 | News collection via RSS, News API, scraping | `ingestion.py`, `/harvest-rss` | URL fetch works; RSS gated (403 by default); no News API client | PARTIAL |
| C2 | Cyber relevance filtering | `llm_classifier.py` | 422 / 200 | FULL |
| C3 | GPT / open-source LLM classification | Qwen2.5-0.5B | Real inference, auxiliary only; low accuracy | PARTIAL |
| C4 | Attack type classification | headline MLR | Acc 66.6 %, macro-F1 53.3 % (n = 1,211, grouped) | FULL |
| C5 | Industry classification | industry MLR | Acc 70.2 %, W-F1 71.3 % (n = 1,392) | FULL |
| C6 | Location via NER | `ner_service.py` | EN/DE/FR/RU locations correct | FULL |
| C7 | Significance 0–5 | Ridge | MAE 0.499 | FULL |
| C8 | Domain normalization | normalizer | 144 domains | FULL |
| C9 | Location bias | `stats_engine` | χ² 4,162.9, heatmaps, 4-D | FULL |
| C10 | Significance bias | `stats_engine` | χ² 720.1 | FULL |
| C11 | Attack-type bias | `stats_engine` | χ² 3,669.0, entropy, Bayesian | FULL |
| C12 | Industry bias | `stats_engine` | χ² 2,549.3 | FULL |
| C13 | Chi-square testing | `calculate_chi_square` | **Fixed:** `reject_null = p < 0.05`; UI says "FAIL TO REJECT H₀ (p ≥ 0.05)" only when true (v1: PARTIAL) | FULL |
| C14 | Shannon entropy | `stats_engine` | endpoint + pytest | FULL |
| C15 | KL divergence | `stats_engine` | endpoint + pytest | FULL |
| C16 | Multinomial LR (paper formulation) | **`reporting_tendency.py`** | **Implemented with the paper's predictors**; 47.4 % test accuracy (v1: PARTIAL) | FULL |
| C17 | Bayesian posteriors | `stats_engine` | sums to 1 | FULL |
| C18 | Interactive visualization | React dashboard | browser test, 11 tabs, 0 console errors | FULL |
| C19 | LR and NB baselines | both models | on the headline task and the paper task | FULL |
| C20 | Reproducibility | seed 42, saved bundles, manifests, SHA-256 | 79 tests pass; fresh-clone retrain reproduces all metrics exactly | FULL |

**Core:** 18 FULL, 2 PARTIAL (v1: 16 / 4).

### 12.2 Proposed enhancements (11)

| # | Requirement | Verification evidence (v2) | Status |
|---|---|---|---|
| E1 | Real-time web analyzer | live + browser test | FULL |
| E2 | URL and text analysis | live | FULL |
| E3 | Multidimensional scorecard | `/bias-4d` | FULL |
| E4 | Multilingual NLP | **Fixed:** DE/FR/ES/EN/RU/HI/TE detected correctly (pytest); local Qwen translation; MyMemory off by default; HI/TE flagged unsupported (v1: PARTIAL) | FULL |
| E5 | X/Reddit social analysis | Reddit OAuth + X API v2 **implemented but UNVERIFIED** (no credentials → 503); pasted posts + RSS verified | PARTIAL |
| E6 | Sentiment and framing | nlptown + lexicon | FULL |
| E7 | Sensationalism | alarmist score | FULL |
| E8 | SHAP **bias** attribution | **New:** SHAP on the paper's reporting-tendency model (source/location/significance), separate from headline SHAP and from the statistical breakdown (v1: PARTIAL) | FULL |
| E9 | Longitudinal drift | 5 quarters + JSD | FULL |
| E10 | Balanced source recommendation | topic-level ranking | FULL |
| E11 | Alternative sources for the **same incident** | **New** incident matcher; screenshot `11` shows 3 same-incident outlets; honest fallback in `10` (v1: PARTIAL) | FULL |

**Enhancements:** 10 FULL, 1 PARTIAL (v1: 7 / 4).

### 12.3 Alignment calculation

`Alignment = (Full + 0.5 × Partial) / Total = (28 + 0.5 × 3) / 31 = 29.5 / 31 = 95.2 %` (v1: 27 / 31 = 87.1 %).

## 13. Base Paper vs Our Project Results

All "ours" numbers were recomputed on the 9,311-event corpus with article-grouped splits. No hyperparameter was tuned on the test set.

### 13.1 Paper formulation (same dataset, same task): MLR vs LR vs NB

The task is source + location + significance → attack type, on 7,999 labelled events. The test set has 1,211 events, with 0 test articles in training. The majority-class baseline is 26.5 %.

| Metric | Base paper | Our MLR | Our LR (OVR) | Our NB | Validity |
|---|---|---|---|---|---|
| Test accuracy | 81.2 % | **47.4 %** | 47.1 % | 47.5 % | Same task. **NOT REPRODUCED** |
| Weighted P / R / F1 | — | 42.4 / 47.4 / 43.3 % | 42.0 / 47.1 / 42.9 % | 43.6 / 47.5 / 42.6 % | — |
| Macro F1 | — | 25.3 % | 25.0 % | 25.2 % | — |
| Peak quarterly P / R / F1 | 83.5 / 81.4 / 82.2 % (Q4 2024) | **49.0 / 49.7 / 47.5 %** (2024-Q4, acc 49.7 %) | peak 2024-Q4 | peak 2024-Q2 | peak quarter matches; values not reproduced |
| Baseline F1 | LR 79.8 %, NB 77.4 % | — | W-F1 42.9 % | W-F1 42.6 % | NOT REPRODUCED |
| Grouped 5-fold CV accuracy | — | 46.9 ± 0.9 % | 46.8 ± 0.8 % | 46.2 ± 1.0 % | stable |
| MLR vs LR significance | "MLR better" | McNemar: MLR-right/LR-wrong 9, reverse 6, **p = 0.607** | | | **Not distinguishable** |

Per-quarter MLR test accuracy / weighted F1:

| Quarter | Accuracy | Weighted F1 |
|---|---|---|
| 2023-Q4 | 44.3 % | 39.3 % |
| 2024-Q1 | 47.1 % | 43.2 % |
| 2024-Q2 | 47.8 % | 45.2 % |
| 2024-Q3 | 47.6 % | 42.1 % |
| 2024-Q4 | 49.7 % | 47.5 % |

A 10-class confusion matrix is in `models/reporting_tendency_manifest.json` and the UI.

### 13.2 Headline classifier (our extension: title text → attack type)

| Model | Acc | Macro F1 | Weighted F1 | v1 (random split, 8,947) |
|---|---|---|---|---|
| Multinomial LR | 66.6 % | 53.3 % | 67.6 % | 66.9 / 56.4 / 67.7 % |
| OVR LR | 69.0 % | 55.1 % | 69.1 % | 68.5 / 54.7 / 68.7 % |
| Multinomial NB | 66.8 % | 47.5 % | 65.0 % | 64.3 / 43.3 / 61.8 % |
| SGD | 69.1 % | 51.1 % | 67.9 % | 68.7 / — / — |
| Temporal hold-out 2024-Q4 (MLR) | 69.2 % | 51.6 % | 69.8 % | — |

These are NOT DIRECTLY COMPARABLE with the paper (different inputs). MLR does not beat OVR/SGD on accuracy here.

### 13.3 Statistical results (9,311 events)

| Metric | Base paper | Ours | Validity |
|---|---|---|---|
| Attack-type χ² | 2547.83 | **3,669.0** (top 12 + Other), p ≈ 0 → reject H₀ | different table/df; same conclusion |
| Industry χ² | 1983.45 | **2,549.3**, reject H₀ | same conclusion |
| Location χ² | 1732.29 | **4,162.9**, reject H₀ | same conclusion |
| Significance χ² | — | 720.1, p = 1.1e-120 | — |
| BBC Shannon H (attack) | 2.87 | **1.81 bits** (BBC News, 154 events) | NOT REPRODUCED |
| Cybersecurity Insider H | 0.45 | source absent (0 rows) | CANNOT BE VERIFIED |
| CNN H | 2.65 | 1.56 bits (7 events, raw) | NOT REPRODUCED |
| Dark Reading posterior 0.62 | APT or zero-day | APT 0.118, Zero-Day 0.173 | NOT REPRODUCED |
| CNBC phishing posterior 0.48 | 0.48 | 0.217 | NOT REPRODUCED |
| 6,483 insights | output count | not a performance measure | not comparable |

### 13.4 Interpretation

- **No accuracy improvement is claimed.** The test used the paper's own formulation and dataset with a leakage-free, article-grouped protocol. MLR reaches 47.4 %: about 21 points above the majority baseline, but far below 81.2 %. MLR, LR and NB are statistically indistinguishable. The paper's figure likely depends on unpublished features or protocol.
- A higher χ² does not mean better performance. Entropy and posteriors describe sources; they are not accuracy scores.
- The project's contribution is practical and functional (§14).

## 14. Novelty and Enhancements

| Feature | Base paper | Our project | Evidence | Status |
|---|---|---|---|---|
| Open-source web app | Power BI | FastAPI + React, offline CPU | live + browser test | **Genuine enhancement** |
| Real-time article/URL analysis | batch only | `/api/analyze` | live | **Genuine enhancement** |
| Paper MLR + LR/NB with grouped split, per-quarter metrics, McNemar, CV | single accuracy figure | `reporting_tendency.py` | §13.1 | **Methodological improvement** (more rigorous evaluation, not better accuracy) |
| SHAP bias attribution | none | reporting-tendency SHAP + headline SHAP, kept separate | screenshots 04, 06, 09 | **Genuine enhancement** |
| Same-incident alternative sources | none | incident matcher | screenshot 11 | **Genuine enhancement** |
| Regional narrative gaps | none | dataset-derived clusters (hardcoded vignettes **removed**) | screenshot 14 | **Genuine enhancement** (descriptive) |
| Multilingual analysis | future work | 8-language detection, local translation, support flags | screenshots 15–16 | **Enhancement with limits** (HI/TE unsupported) |
| Social media | future work | posts/RSS verified; Reddit/X code unverified | screenshot 13 | **Partial** |
| Sentiment + sensationalism, drift, 4-D scorecard, statistical rigour (Cramér's V, CIs, JSD) | none / future work | implemented | endpoints | **Genuine enhancements** |
| Open-source LLM / NER | GPT-3.5 / Azure | Qwen 0.5B / wikineural | live | **Alternative technology** |
| SSRF-safe fetch, env-only secrets, external calls off by default | N/A | `ingestion.py`, `config.py` | tests | **Engineering improvement** |
| Higher accuracy than paper | 81.2 % | 47.4 % (same task) | §13 | **Not claimed** |

These are project-level enhancements only; no worldwide research novelty is claimed.

### 14.1 The 12 enhancements: verified against the code (final freeze)

| # | Enhancement | Code evidence | Runtime evidence |
|---|---|---|---|
| 1 | Interactive open-source web analyzer | `frontend/src/components/LiveBiasAnalyzer.jsx`, `pages/LiveAnalyzerPage.jsx` | browser test, screenshot 08 |
| 2 | Real-time text and URL analysis | `routes/analyze.py` (`input_type == "url"` → SSRF-safe fetch) | live 200, E2E tests |
| 3 | Local Qwen2.5-0.5B | `config.py: LOCAL_LLM_MODEL`, `services/llm_classifier.py` (`translate_local`, relevance) | Qwen pytest; French translation screenshot 15 |
| 4 | Multilingual NLP with documented limits | `ingestion.py: detect_and_normalize_language` (`ner_supported`, `sentiment_supported`) | pytest DE/FR/ES/EN/HI/TE; screenshots 15–16 |
| 5 | SHAP: headline + reporting tendency | `ml_classifier.py` and `reporting_tendency.py` (`shap.LinearExplainer`) | screenshots 04, 06, 09 |
| 6 | Four-dimensional bias scorecard | `stats_engine.py: calculate_4d_bias_scorecards` | `/analytics/bias-4d` 200 |
| 7 | Quarterly drift | `enhancements.py: calculate_longitudinal_drift` | `/analytics/drift`, screenshot 07 |
| 8 | Incident-based alternative sources | `incident_matcher.py: find_matches`, `/recommendations/incident-matches` | screenshots 10–11 |
| 9 | Dataset-driven regional gaps | `incident_matcher.py: regional_narrative_gaps` | `/analytics/regional-gaps`, screenshot 14 |
| 10 | Article-grouped, leakage-resistant evaluation | `ml_classifier.py: article_group_split` (`GroupShuffleSplit`), `reporting_tendency.py` (`GroupKFold`) | 0 test articles overlap training |
| 11 | Sentiment, framing, sensationalism | `extractor.py: compute_ssti`, nlptown model in `scoring_service.py` | screenshot 12 |
| 12 | Secure URL processing / SSRF protection | `ingestion.py: _assert_public_ip`, redirect/MIME/size checks | 4 test files incl. `test_security_phase1.py`; live 422s |

All 12 are implemented and working. None of them is a predictive-accuracy improvement over the base paper.

## 15. End-to-End Functional Verification

The backend ran on 127.0.0.1:8000 and the Vite frontend on 127.0.0.1:5181. Ports 5173 and 5174 were occupied by other, unrelated processes, which were left running.

| Check | v1 | v2 | Evidence |
|---|---|---|---|
| Backend startup | PASS | PASS | models auto-retrained on 9,311 (corpus size changed), health 200, 9,311 events, 144 sources |
| Frontend build | PASS | PASS | `vite build` 2.7–3.6 s |
| Frontend render | PASS | PASS | headless Chrome, 11 tabs, 0 console errors |
| Database | PARTIAL | PARTIAL | MongoDB not configured; local JSON works |
| Text analysis | PASS | PASS | incl. both SHAP cards and incident matches |
| URL analysis | PASS | PASS | |
| Non-cyber / empty input | PASS | PASS | 422 |
| SSRF (loopback, IPv4-mapped, metadata, file://) | PASS | PASS | 422 |
| Multilingual RU | PASS | PASS | |
| Multilingual DE | **FAIL** | **PASS** | detected `de` (v1: `en`) |
| Multilingual FR | — | PASS | `fr`, local Qwen: "The pirates attacked the hospital network in Paris…" |
| Hindi / Telugu | — | PASS (flag) | detected, flagged unsupported |
| Social posts | PASS | PASS | |
| Social empty / Reddit / X without credentials | silent fixture | 422 / 503 / 503 | honest |
| Analytics endpoints (9) incl. reporting-tendency | PASS | PASS | 200 |
| Incident matches: known / unknown id / short title | — | 200 / 404 / 422 | |
| RSS harvest | PASS | PASS | 403 by default |
| Credential protection | PARTIAL | PARTIAL | see §18 item 6 |
| Repo moved to `Codes/` | blocked | **PASS** | tests + build + health re-run after the move |

## 16. Test Results (final freeze run, 7 Dec 2026)

| Suite | Passed | Failed | Skipped | Blocked |
|---|---|---|---|---|
| pytest offline unit/integration (8 files, incl. `test_v2_regressions.py`, 15 tests) | **53** | 0 | 0 | 0 |
| pytest live API E2E (`test_e2e_full.py`) | **23** | 0 | 0 | 0 |
| pytest frontend E2E (`test_frontend_e2e.py`, `E2E_FRONTEND_URL=…:5181`) | **3** | 0 | 0 | 0 |
| Browser script (`test_browser_interactive.py`, headless Chrome CDP) | **2/2 PASS** | 0 | 0 | 0 |
| Ruff lint (`backend/app`, `backend/tests`) | clean | — | — | — |
| Docker compose | — | — | 1 | — |
| Live Reddit / X APIs | — | — | — | 2 (no credentials) |
| Fresh-clone simulation (isolated temp copy of the Git file set, offline suite) | **52** | 0 | 0 | 0 |
| **Total pytest (main tree)** | **79** | **0** | 0 | 0 |

Some tests were updated to match intended behaviour, not to hide failures:
- event counts 8,947 → 9,311;
- the "unique URL" check became "no exact duplicates + 8,947 unique articles";
- translation method `mymemory` → `local_qwen_translation`;
- renamed UI headings.

One defect was fixed during testing: the social disclosure text is now human-readable ("not configured").

**Defects found and fixed in the final freeze audit** (code and wording only; no retraining, no data change):
1. **Story Convergence / Echo-Chamber (regression from keeping multi-event rows):** one article's event rows were counted as separate "outlets", and the cards read the wrong keys, so they showed blank fields. `enhancements.cluster_stories_semantically` now keeps one entry per article, requires at least 2 distinct outlets, and sends `title`/`significance_score`. A regression test was added (screenshot 20).
2. **Methodology page wording:** four outdated statements were corrected: the chi-square rule, example outlets not present in the dataset (Reuters, The Register), the missing paper-formulation MLR, and the removed "Western vs local" regional vignettes.
3. **Alert recommendation text** no longer names Reuters (not in the dataset).

## 17. Remaining Gaps

| Item | Status |
|---|---|
| LLM as primary classifier | PARTIAL: Qwen 0.5B is auxiliary (low accuracy, ~10–16 s/article) |
| News API / scheduled bulk collection | PARTIAL: single URL + gated RSS |
| Live Reddit/X | UNVERIFIED: needs the owner's developer credentials in `.env` |
| MongoDB | optional, not configured |
| Final academic report + UML images | not written yet (deferred on request) |

### 17.1 Outdated or misleading claims in the 16 older audit reports

| Report | Claim | Verified fact |
|---|---|---|
| `02_abstract_requirement_matrix.md` | "100 % (11/11)" | 95.2 % of 31 requirements (v2) |
| `09_final_audit_summary.md` | "100 % mathematical parity" | paper's 81.2 % not reproduced |
| `05_experimental_results_comparison.md` | BBC H = 2.78, Reuters, BleepingComputer | from the 141-row synthetic fixture |
| `01_…`, `08_…` | "41 tests", ".tsx", `/api/stats/*` | 79 tests, `.jsx`, `/api/analytics/*` |
| `04_…` | "141 corpus events" | 9,311 events |
| `08_…` | "reproducible on Windows/macOS/Linux" | Windows only verified |
| several | dataset repo `DrSufi/CyberNews` | `DrSufi/CyberNewsBias` |

## 18. Limitations and Deviations

1. The dataset has headlines only, so accuracy is bounded. The paper's headline numbers are not reproducible from the published data.
2. The paper-aligned MLR (47.4 %) is not better than LR/NB (McNemar p = 0.607).
3. Qwen2.5-0.5B is small and slow on CPU, and its Hindi translations are unreliable (screenshot 16). Hindi/Telugu have no local NER/sentiment support, and the UI says so.
4. Reddit/X integrations are unverified without credentials. No social data is fabricated: demo posts appear only on explicit opt-in and are labelled.
5. Misinformation outputs are indicators, not verified detection.
6. **Security:** a MongoDB Atlas URI with an embedded password exists in pushed commits `ced8624` and `7d6509e` (`origin/main`; 6 occurrences in history, not printed here). The current tree has no secrets, `.env` is git-ignored, and `.env.example` holds blanks only. **History was not rewritten and no password was rotated; both need your approval or action.** To rotate:
   1. In Atlas, open Database Access and edit the user.
   2. Choose *Edit Password* and set a new password.
   3. Update your local `.env` and any deployment secret.
   4. Optionally, restrict Network Access.

   Rotation makes the leaked value useless. Rewriting history is optional and would need a force-push.
7. Chi-square uses the top 12 sources + "Other" (expected-cell validity), so the χ² values are not identical to the paper's.
8. An outlet's home region comes from its TLD or known headquarters; unknown outlets are excluded. Gaps describe coverage differences, not which outlet is correct.
9. Tested on Windows 11, Python 3.10, CPU only. Docker was not re-verified.

## 19. Project Completion Percentage

Same method and denominators as v1.

| Measure | Formula | v1 | v2 |
|---|---|---|---|
| Abstract alignment (31 requirements) | (F + 0.5·P) / 31 | (23 + 4) / 31 = 87.1 % | (28 + 1.5) / 31 = **95.2 %** |
| Methodology reproduction (12 components) | (F + 0.5·P) / 12 | (7 + 2.5) / 12 = 79.2 % | (11 + 0.5) / 12 = **95.8 %** |
| Enhancements (11) | (F + 0.5·P) / 11 | (7 + 2) / 11 = 81.8 % | (10 + 0.5) / 11 = **95.5 %** |
| Functional checks (22) | (F + 0.5·P) / 22 | (18 + 2) / 22 = 90.9 % | (19 + 1.5) / 22 = **93.2 %** |
| **Overall** | 0.4·Alignment + 0.3·Method + 0.3·Functional | 85.9 % | **94.8 %** |

Method components:
- **Full (11):** NER, significance regression, domain normalization, entropy, KL, Bayesian, LR/NB baselines, χ² decision, MLR formulation, dataset (9,311), quarterly evaluation.
- **Partial (1):** LLM extraction.

**Methodology reproduction means the method is implemented as specified. It does not mean the paper's numbers were reproduced (they were not).**

Functional partials: database, social live APIs, credential protection.

## 20. Installation and Execution Instructions

**Requirements:** Windows 10/11 or Linux, Python 3.10+, Node.js 18+, 8 GB RAM (16 GB recommended), ~5 GB disk. No GPU. Details: `Softwares Used/SOFTWARE_REQUIREMENTS.md`.

Run from `Codes/cyber-media-bias/`:

```powershell
pip install -r backend/requirements.txt
python -m spacy download xx_ent_wiki_sm
npm --prefix frontend install
$env:PYTHONPATH = "."
uvicorn backend.app.main:app --host 127.0.0.1 --port 8000
# second terminal:
npm --prefix frontend run dev -- --port 5173 --host 127.0.0.1
```

Open http://127.0.0.1:5173. Models load from `.model_cache/huggingface` (≈2.4 GB, git-ignored). If `models/*.joblib` were trained on a different corpus size, they retrain automatically in seconds. To roll back, copy the files back from `models/_archive_v1/` and `data/processed/_archive_v1/`.

**Data rebuild:** `python data/normalize_real_corpus.py` then `python data/build_corpus_eda_report.py`.

**Tests**

```powershell
python -m pytest backend/tests -q --ignore=backend/tests/test_e2e_full.py --ignore=backend/tests/test_browser_interactive.py --ignore=backend/tests/test_frontend_e2e.py
# with backend (and frontend) running:
$env:E2E_FRONTEND_URL = "http://127.0.0.1:5173"
python -m pytest backend/tests/test_e2e_full.py backend/tests/test_frontend_e2e.py -q
python backend/tests/test_browser_interactive.py
```

**Configuration:** copy `.env.example` to `.env`.
- `MONGODB_URI` blank = local JSON corpus.
- `ALLOW_DATA_MUTATIONS=true` enables RSS harvesting.
- `ENABLE_EXTERNAL_TRANSLATION=false` (default) keeps text on the machine.
- `REDDIT_CLIENT_ID` / `REDDIT_CLIENT_SECRET` / `X_BEARER_TOKEN` enable live social sources.

**Fresh clone:** `models/*.joblib` and `.model_cache/` are git-ignored. After cloning, the first backend start retrains the four scikit-learn bundles from the tracked 9,311-event corpus in seconds; this was verified to reproduce every stored metric exactly. The first use of Qwen, NER and sentiment downloads those Hugging Face models (~2.4 GB) unless `HF_CACHE_DIR` points to an existing cache.

**Deployment (unchanged, not redeployed):** `render.yaml`, `vercel.json` and `docker-compose.yml` use repository-relative paths, so the move into `Codes/` does not affect them. Before any future deployment, check two things:
1. `render.yaml` names the service `cyberbiaslens-backend`, while `vercel.json` rewrites `/api` to `cyber-media-bias.onrender.com`. Make sure that URL matches the actual Render service.
2. Small cloud instances may not fit the transformer models. Set `ENABLE_LOCAL_LLM=false` there.

## 21. Final Project Folder Structure

```
F:\Projects\Rahul\
├── Codes\
│   └── cyber-media-bias\            ← complete Git repository (moved here in v2; verified)
│       ├── backend\  (app\routes, app\services [+ reporting_tendency.py, incident_matcher.py], tests\ [+ test_v2_regressions.py])
│       ├── frontend\ (src\pages, src\components [+ ReportingTendencyPanel.jsx], src\services)
│       ├── data\     (external\ 9,314 original · processed\ 9,311 active · _archive_v1\ · scripts)
│       ├── models\   (4 .joblib bundles + JSON manifests · _archive_v1\ rollback, git-ignored)
│       ├── docs\, audit-reports\ (superseded), .model_cache\ (git-ignored)
│       └── README.md (same as root), .env.example, render.yaml, vercel.json, docker-compose.yml
├── Final Document\   (abstract PDF + DOCX, IEEE paper [unchanged]; FINAL_REPORT_OUTLINE.md;
│                      Complete_Project_Explanation_Tinglish.docx [10-page viva explanation])
├── Screenshots\      (24 genuine captures of the final application, 01–24)
├── Softwares Used\   (SOFTWARE_REQUIREMENTS.md, backend_requirements.txt, frontend_package.json)
├── UML Diagrams and Architecture\
│   ├── ARCHITECTURE_AND_PROJECT_REPORT.md   (1 system architecture, 2 data flow; module table, schema)
│   └── UML_DIAGRAMS.md                      (3 use case, 4 activity, 5 sequence, 6 AI/ML workflow, 7 deployment)
└── README.md
```

**Local submission vs GitHub repository:** the local submission folder `F:\Projects\Rahul\` has the five-folder structure shown above. The Git repository root is `Codes/cyber-media-bias/`, so on GitHub the code itself takes the place of `Codes/`, and the four documentation folders are stored inside the repository next to it:

```
cyber-media-bias/  (GitHub root = local Codes\cyber-media-bias\)
├── backend\  frontend\  data\  docs\  render.yaml  vercel.json  docker-compose.yml
├── Final Document\                  (abstract PDF + DOCX, FINAL_REPORT_OUTLINE.md, Complete_Project_Explanation_Tinglish.docx)
├── Screenshots\                     (24 genuine captures)
├── Softwares Used\                  (software requirements and installation notes)
├── UML Diagrams and Architecture\   (7 diagrams)
└── README.md                        (same as the local root README)
```

The deployment paths are unchanged because the documentation folders are not used by the backend or frontend. The IEEE base paper PDF is **not** published on GitHub (it is copyrighted). Cite it as: F. Sufi, "Media Bias in Cybersecurity Reporting," *IEEE Trans. Computational Social Systems*, vol. 12, no. 6, 2025, DOI 10.1109/TCSS.2025.3560199. The local copy stays in `Final Document\` for the submission only.

**Project explanation document:** `Final Document/Complete_Project_Explanation_Tinglish.docx` is a 10-page A4 explanation in simple Tinglish (Telugu in English letters) for guide review and viva preparation. It uses only the figures in this README and genuine screenshots, and changes no audit result.

**Screenshots (24, verified in the final freeze):** all were taken with headless Chrome against the running final application, and every one of the 11 tabs is covered. The 4 earlier captures (01–04) were removed because they showed the superseded v1 state (8,947 events, old chi-square label, empty analyzer form). Copies of three of them remain in `docs/screenshots/`.

| # | Shows | # | Shows |
|---|---|---|---|
| 01 | Dashboard overview (9,311 events) | 13 | Social demo posts (labelled fixture) |
| 02 | Chi-square + heatmap | 14 | Regional narrative gaps (dataset-derived) |
| 03 | Paper model: MLR vs LR vs NB | 15 | Multilingual: French via local Qwen |
| 04 | Reporting-tendency SHAP | 16 | Multilingual: Hindi flagged unsupported |
| 05 | Statistical bias breakdown (not SHAP) | 17 | Methodology (corrected wording) |
| 06 | Headline classifier + SHAP | 18 | Credibility quadrants |
| 07 | Quarterly drift | 19 | Neutral rewrite assistant |
| 08 | Analyzer results | 20 | Story convergence (fixed) |
| 09 | Analyzer reporting-tendency SHAP | 21 | Echo-chamber index |
| 10 | Incident match: honest no-match fallback | 22 | Alerts & RSS (harvest disabled by default) |
| 11 | Incident match: same-incident outlets | 23 | Bayesian prior simulator |
| 12 | Sentiment / framing (SSTI) | 24 | Audit brief |

**UML diagrams (7):** Mermaid source only. No exporter (mermaid-cli or Graphviz) was installed, and none was downloaded. Export them via mermaid.live for the report.

## 22. Pending Tasks

| Priority | Task | Who | Est. |
|---|---|---|---|
| P0 | Rotate the MongoDB Atlas password (§18 item 6) | account owner | 10 min |
| P1 | Write the final academic report + export Mermaid diagrams to PNG | student | 3–4 h |
| P1 | Commit and push the v2 + freeze changes (not done, as instructed; see §25 for the file list) | owner | 5 min |
| P2 | Add Reddit/X credentials and verify live social sources (optional) | owner | 20 min |
| P2 | News API client, Docker re-test, heatmap overflow | dev | 1–2 h |

## 23. Final Submission Readiness

**READY FOR ACADEMIC SUBMISSION (implementation frozen), pending 2 owner actions:** rotate the Atlas password, and write the final report document.

The application runs end to end from `Codes/cyber-media-bias`, and all 79 automated tests and the browser check pass. A simulated fresh clone rebuilds the models and reproduces every result exactly. Three limitations must be stated in the report: live Reddit/X integration is **unverified** without credentials, Hindi/Telugu analysis is **limited**, and the base paper's 81.2 % accuracy **could not be reproduced**. The dataset matches the paper (9,311 events). Every abstract enhancement except live X/Reddit is implemented and verified. Use §13 in the final document, and do not report 81.2 % as a project result.

## 24. Audit Dates and Execution Time

- **v1 audit:** 6 Dec 2026, 23:52 → 7 Dec 00:08 IST (≈ 16 min).
- **v2 completion + re-audit:** 7 Dec 2026, 00:14 → ≈ 00:58 IST, **≈ 44 min wall-clock** (estimate was 3 h).

Phase timings below were reconstructed from the session log and file modification times, so they are approximate:

| Phase | Time (IST) | ≈ min |
|---|---|---|
| 1 Repo move (first attempt blocked; succeeded at 00:53 after stopping this session's own Vite process) | 00:14–00:15, 00:53 | 2 |
| 2 Dataset fix (9,311) + grouped splits | 00:15–00:17 | 2 |
| 3 Paper MLR/LR/NB, quarterly metrics, McNemar, χ² verdict | 00:16–00:18 | 2 |
| 4 Reporting-tendency SHAP + UI panel | 00:18–00:20 | 2 |
| 5 Language detection, local translation, Reddit/X, indicator disclaimer | 00:20–00:22 | 2 |
| 6 Incident matching + dataset-derived regional gaps (UI) | 00:22–00:26 | 4 |
| 7 Security review, `.env.example` | 00:26–00:28 | 2 |
| 8 Tests, regressions, live API, build, browser | 00:28–00:37 | 9 |
| 9 Screenshots + architecture docs | 00:37–00:45 | 8 |
| 10 Re-audit, move verification, READMEs | 00:45–00:58 | 13 |

- **Compute:** local CPU only. Model retraining took seconds. No GPU/Colab, no paid APIs, no new downloads, no deep-learning training.
- **External calls:** none during v2. Git history and remote names were read locally with `git`; nothing was fetched. External translation stayed disabled.
- **Not done (as instructed):**
  - no commit, push or redeploy;
  - no history rewrite and no password rotation;
  - the abstract, the paper and the original 9,314-row file are unchanged;
  - unrelated processes (other projects' Node servers on 5173/5174, VS Code) were left running.

## 25. Project Freeze Record

**Final verification and freeze:** 7 Dec 2026, 15:30 → ≈ 15:51 IST (**≈ 21 min**; estimate 25–30 min).

| Phase | What was verified | Result |
|---|---|---|
| 1 Implementation | 23 GET endpoints + analyze/multilingual/social; 9,311-event corpus only (synthetic fixture unused); grouped splits (0 overlap); served metrics = manifests; no hardcoded results; corrected defects still fixed | PASS, after fixing 3 small defects (§16) |
| 2 Results and novelty | Paper comparison (§13) unchanged; 12 enhancements checked against code (§14.1) | PASS |
| 3 Folders | 5 folders + root README; 24 screenshots; 7 diagrams | PASS |
| 4 Documentation | Abstract, paper present; no template found; outline written | PASS |
| 5 Security / Git | `.env`, models, caches, `_archive_v1`, node_modules, dist ignored; commit set 116 files ≈ 19.9 MB (largest 12 MB); fresh-clone simulation 52/52 and exact metric reproduction | PASS (credential rotation still pending) |
| 6 README freeze | Same scoring method and denominators; scores unchanged | 95.2 / 95.8 / 95.5 / 93.2 → **94.8 %** |

**Scores did not change in the freeze.** The fixes concerned features outside the scored denominators (convergence/echo chamber) and wording, so no requirement's status moved.

**Integrity checks:** production model files are unchanged (timestamps 00:30/00:32, not retrained); the dataset is unchanged (SHA-256 `51c50c8f…` processed, `e6995531…` original). Fresh-clone retraining ran only in an isolated temp folder, which was deleted afterwards.

**GitHub push readiness:** the working tree is ready to commit. Intended changes (`git status`): 34 modified + 5 new files in the repository. No secrets are in the tree, and the largest file is under GitHub's 100 MB limit. The MongoDB credential remains in **existing** history (`ced8624`, `7d6509e`) until the password is rotated. Pushing new commits does not add or remove it.

**Files changed in the freeze:**
- `backend/app/services/enhancements.py` (convergence fix, alert wording)
- `frontend/src/pages/MethodologyPage.jsx` (wording)
- `backend/tests/test_v2_regressions.py` (1 test)
- both READMEs
- new: `UML Diagrams and Architecture/UML_DIAGRAMS.md`, `Final Document/FINAL_REPORT_OUTLINE.md`
- screenshots re-organised (4 outdated removed, 8 added, renumbered 01–24)
- the architecture report is unchanged.
