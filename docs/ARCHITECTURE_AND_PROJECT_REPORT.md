# CyberBiasLens Pro — Technical Architecture & Final-Year Project Report

## 1. System Architecture

```mermaid
flowchart TB
    User["Analyst / Browser (React 18 + Vite + Tailwind CSS)"] -->|"HTTP /api/*"| Proxy["Vite Dev Proxy / Nginx / Vercel Rewrites"]
    Proxy --> API["FastAPI REST API (backend/app/main.py)"]

    subgraph Routes["API Route Layer"]
        R1["/api/analyze, /multilingual, /social, /rewrite"]
        R2["/api/analytics/chi-square, /entropy, /kl-divergence, /bayesian, /bias-4d, /ml-benchmark, /reporting-tendency, /reporting-tendency/explain, /drift, /regional-corpus, /regional-gaps"]
        R3["/api/recommendations/balanced, /incident-matches, /audit-brief, /export/*, /harvest-rss"]
    end

    API --> Routes

    subgraph AI["CPU-Compatible Open-Source AI & NLP Layer"]
        LLM["LLMClassifier (Qwen/Qwen2.5-0.5B-Instruct / OpenAI opt-in)"]
        NER["NERService (Babelscape/wikineural-multilingual-ner + spaCy xx_ent_wiki_sm)"]
        SIG["Significance & Sentiment (TF-IDF Ridge 0-5 + nlptown Multilingual BERT)"]
        ML["MLClassifierService (Multinomial LogReg, OVR, NB, SGD + shap.LinearExplainer)"]
        RT["ReportingTendencyService (paper Eq. 13: source + location + significance -> attack type; MLR vs LR vs NB + SHAP)"]
        SOC["SocialAnalysisService (User text, public RSS, optional Reddit OAuth / X API v2 when credentials set)"]
    end

    subgraph Stats["Statistical & Enhancement Engine"]
        SE["StatsEngine (Chi-Square + Cramér's V, Shannon Entropy + Bootstrap CI, KL/JSD, Dirichlet Bayesian, 4D Bias)"]
        ENH["EnhancementsService (JSD Drift, Topic-level Recommender, Neutral Rewrite, Blind Spots, ECCI, Audit Brief)"]
        IM["IncidentMatcher (TF-IDF cosine + date + attribute matching; dataset-derived regional narrative gaps)"]
        ING["IngestionService (SSRF/DNS/Redirect/MIME/Size Safe Fetcher)"]
    end

    subgraph Data["Persistence & Model Artifacts"]
        DB["MongoDatabaseManager (MongoDB Atlas opt-in or Read-Only Local JSON)"]
        CORPUS["data/processed/cybernews_normalized_events.json (9,311 events from 8,947 unique articles)"]
        MODELS["models/ (attack_type, industry, significance, reporting_tendency bundles + JSON manifests; v1 backups in models/_archive_v1)"]
    end

    Routes --> AI
    Routes --> Stats
    AI --> Data
    Stats --> Data
```

## 2. End-to-End Data Flow Diagram (DFD)

```mermaid
flowchart LR
    Input["URL / Article Text / Foreign Text / Social Post"] --> Fetch["SSRF-Safe Retrieval (IngestionService)"]
    Fetch --> ML["Primary Trained Multinomial LogReg (Attack + Industry) + CVE Regex + shap.LinearExplainer"]
    ML --> Extract["Optional Generative LLM (Qwen2.5-0.5B: Relevance, Summary, Auxiliary Context)"]
    Extract --> NER["Multilingual NER (WikiNEuRAL + spaCy) -> Incident vs Incidental Location"]
    NER --> Score["0-5 Significance Ridge + nlptown Sentiment + SSTI Framing"]
    Score --> Bias4D["Source Entropy & 4D Bias Comparison (Location, Significance, Attack, Industry)"]
    Score --> RT["Reporting-Tendency MLR + SHAP (source, location, significance)"]
    Bias4D --> Recs["Same-Incident Matcher (TF-IDF cosine + date + attributes) + Topic-level Diversity Ranking"]
    Recs --> UI["Interactive React Dashboard & Scorecards"]
```

## 3. Module Descriptions

| Module Path | Responsibility |
| :--- | :--- |
| `backend/app/config.py` | Environment-driven configuration (`MONGODB_URI`, `OFFLINE_MODE`, `ALLOW_DATA_MUTATIONS`, `HF_CACHE_DIR`, `MODEL_ARTIFACT_DIR`, model IDs). |
| `backend/app/db/mongo.py` | Dual-mode `MongoDatabaseManager`: connects to MongoDB Atlas only when `MONGODB_URI` is provided and `OFFLINE_MODE=false`; otherwise serves local `data/processed/cybernews_normalized_events.json`. |
| `backend/app/services/model_cache.py` | Thread-safe singleton cache ensuring HuggingFace and spaCy models load once and stay cached under `.model_cache/huggingface` on `F:`. |
| `backend/app/services/ingestion.py` | SSRF-hardened URL/RSS fetcher blocking private/loopback/link-local/IPv4-mapped/multicast/unspecified IPs and `.local`/`.internal` hosts, validating redirects (`<=3`), MIME types, and `1 MB` size limit; script + stop-word/diacritic language detection (EN/DE/FR/ES/RU/ZH/HI/TE) with NER/sentiment support flags; translation via local Qwen first, MyMemory only if `ENABLE_EXTERNAL_TRANSLATION=true` (default false), glossary fallback. |
| `backend/app/services/llm_classifier.py` | Generative instruction LLM extraction (`Qwen/Qwen2.5-0.5B-Instruct` on CPU, or opt-in OpenAI JSON mode) with strict schema parsing, canonical mapping, and explicit `LLMConfigurationError`/`LLMInferenceError` handling. |
| `backend/app/services/ner_service.py` | Multilingual deep-learning NER (`Babelscape/wikineural-multilingual-ner` primary + `spaCy xx_ent_wiki_sm` fallback) with context-window disambiguation between `incident_location` and `incidental_mention`. |
| `backend/app/services/scoring_service.py` | Trained `TF-IDF + Ridge` `0–5` event-significance regression (`significance_bundle.joblib`), `nlptown/bert-base-multilingual-uncased-sentiment` multilingual sentiment, and lexical SSTI framing indicators. |
| `backend/app/services/stats_engine.py` | Chi-square independence tests with Cramér's V and collapsed sparse-table diagnostics, base-2 Shannon entropy + 95% bootstrap CIs, Laplace-smoothed KL/JSD with bootstrap CIs, normalized Dirichlet-multinomial Bayesian posteriors, and 4D Bias Scorecards. |
| `backend/app/services/ml_classifier.py` | Headline (title text) classifier. Article-grouped 70/15/15 + `2024-Q4` temporal evaluation of Multinomial Logistic Regression vs OVR, Naive Bayes, and SGD baselines, persisted artifacts, and `shap.LinearExplainer` local + global attributions. |
| `backend/app/services/enhancements.py` | Quarter-wise JSD longitudinal drift, incident-relevant diversity-ranked balanced source recommender, semantic story clustering, blind-spot detection, ECCI, credibility matrix, neutral rewrite, and dynamic Markdown audit brief. |
| `backend/app/services/social_service.py` | User-submitted posts, public RSS, and optional Reddit OAuth / X API v2 fetchers (503 when credentials are absent; labelled demo fixture only on explicit opt-in). Misinformation *indicators* only, with a disclaimer that they are not verified detection. |
| `backend/app/services/reporting_tendency.py` | Paper-aligned reporting-tendency model: one-hot source + location + significance -> attack type. Multinomial LR vs one-vs-rest LR vs categorical NB, article-grouped split, per-quarter metrics, confusion matrices, McNemar test, grouped 5-fold CV, grouped SHAP explanations. |
| `backend/app/services/incident_matcher.py` | Same-incident alternative sources (0.6 x headline cosine + 0.2 x date proximity + 0.2 x attribute agreement; honest "no matching incident" fallback) and dataset-derived regional narrative gaps (union-find clusters covered by outlets from >= 2 home regions). |

## 4. Database & Corpus Schema

Each normalized record in `data/processed/cybernews_normalized_events.json` (and MongoDB `cyberbiaslens.articles` collection) conforms to `ArticleItem` (`backend/app/models/schemas.py`):
- **Core Identifiers:** `id`, `title`, `url`, `source`, `source_domain`, `publication_date` (ISO-8601 UTC), `quarter` (`YYYY-Q#`)
- **Structured Threat Attributes:** `attack_type`, `affected_industry`, `location` (7 canonical regions), `country`, `significance_score` (`0–5` integer)
- **Framing & Provenance:** `framing`, `alarmist_score` (`0–100`), `technical_score` (`0–100`), `sentiment_score` (`-1..+1`), `cve_ids`, `language`, `data_provenance`, `scoring_method`

## 5. Dataset Provenance & Limitations

- **Source:** Owner-supplied `CyberNewsDataURLs.xlsx` (`9,314` raw rows matching the scope of `https://github.com/DrSufi/CyberNews`, which lists `CyberNews.xlsx` and `crd69_cybersDatav2.xlsx` with `license: None`).
- **Normalized Corpus:** `9,311` events (matching the paper) from `8,947` unique articles; only `3` exact duplicate rows removed (identical on all content fields). Multi-event articles are kept, and all train/test splits are grouped by article so no article appears on both sides. `144` unique source domains (`143` display outlets), spanning `2023-10-03T22:09:01Z` through `2024-12-10T03:47:21Z` across `5` quarters (`2023-Q4`–`2024-Q4`), `0` missing core fields.
- **Limitation:** The workbook contains headlines and structured metadata only (no full article body text). Classical ML and significance regression models trained on this corpus therefore evaluate **headline-only** generalization.
- **Synthetic Separation:** `data/processed/structured_cyber_events.json` (`141` generated records) is excluded from operational analytics and retained solely as a legacy fixture.

## 6. Known Limitations & Pending External Actions

1. **External MongoDB Atlas Credential Rotation:** A `mongodb+srv://` URI with an embedded password exists in pushed commits `ced8624` and `7d6509e` (on `origin/main`). The current tree contains no secrets and `.env` is ignored. History has not been rewritten; the account owner must rotate the Atlas password (see README).
2. **Reference documents:** The abstract and IEEE base paper are in `../Final Document/` and were used for the audit.
3. **Small-Parameter CPU LLM Accuracy:** `Qwen/Qwen2.5-0.5B-Instruct` runs genuinely on CPU (`100%` JSON schema validity, `93.3%` cyber relevance, `100%` non-cyber rejection on `n=18`), but achieves `33.3%` attack-type and `46.7%` industry accuracy on short headlines (`~13s`/article CPU latency) without fine-tuning.
4. **Social Media API Scope:** Reddit OAuth and X API v2 integrations are implemented but **unverified live**: no credentials were available, so the endpoints return 503. Social analysis works on user-submitted posts and public RSS feeds.
6. **Paper accuracy not reproduced:** The paper-aligned MLR reaches 47.4% test accuracy (article-grouped) versus the paper's reported 81.2%; MLR and one-vs-rest LR are not statistically distinguishable (McNemar p = 0.607).
7. **Hindi/Telugu:** Detected but unsupported by the local NER/sentiment models; Qwen 0.5B translations of Hindi are unreliable.
5. **Docker Runtime:** `docker compose config -q` passes and `cyber-media-bias-frontend` image built cleanly, while `backend` container build / `docker compose up` smoke testing remains **UNVERIFIED** due to host `dockerDesktopLinuxEngine` pipe disconnection.
