# Pending Tasks Checklist

**Last updated:** 3 December 2026 (Phase 18 Re-Audit)  
**Project codebase implementation:** Complete across Phases 1–19 within verified open-source, CPU-compatible hardware and title-only dataset constraints.

---

## Completed Implementation Log (Phases 1–19)

1. **Phase 1 — Security & Integrity Recovery:** Removed tracked database credentials, enforced environment-only `MONGODB_URI` + verified TLS, hardened SSRF URL/DNS/IPv4-mapped/redirect/MIME/size guards, disabled fabricated URL/RSS fallbacks, fixed Bayesian normalization + empty-corpus fallback, updated UTC timestamps, and added `[!WARNING] SUPERSEDED HISTORICAL AUDIT` banners to `01`–`09` (`test_security_phase1.py`: 5/5 passed).
2. **Phase 2 — Verified Corpus & EDA:** Audited and deduplicated `8,947` unique records (`367` duplicate URLs removed from `9,314` rows in `CyberNewsDataURLs.xlsx`, `144` domains / `143` display outlets, `5` quarters `2023-Q4`–`2024-Q4`, `0` missing core fields), generated `corpus_provenance_report.json` + `corpus_eda_report.json`, and isolated synthetic `structured_cyber_events.json` (`test_corpus_and_ml.py`: 4/4 passed).
3. **Phase 3 — Genuine Generative Instruction LLM:** Integrated `Qwen/Qwen2.5-0.5B-Instruct` (CPU, cached under `.model_cache/huggingface`) + opt-in OpenAI JSON mode in `llm_classifier.py`; evaluated on `n=18` test set (`models/qwen_llm_eval.json`: `100%` valid JSON, `93.3%` cyber relevance, `100%` negative rejection, `33.3%` attack / `46.7%` industry headline accuracy, `~13.0s` latency; `test_llm_provider.py`: 3/3 passed).
4. **Phase 4 — Multilingual Deep-Learning NER:** Integrated `Babelscape/wikineural-multilingual-ner` primary + `spaCy xx_ent_wiki_sm` fallback + incident vs incidental disambiguation in `ner_service.py`; evaluated across EN, DE, ES, RU, ZH, HI, No-Geo (`models/ner_multilingual_eval.json`: `8/8` accuracy; `test_ner_provider.py`: 2/2 passed).
5. **Phase 5 — Trained Significance & Multilingual Sentiment:** Trained `TF-IDF + Ridge` `0–5` significance model (`models/significance_bundle.joblib`, test MAE `0.4700` vs mean baseline `0.6262`, within-1-pt `97.62%`) paired with `nlptown/bert-base-multilingual-uncased-sentiment` + SSTI framing in `scoring_service.py`.
6. **Phases 6 & 7 — 4D Bias Engine & IEEE Statistical Rigor:** Added unified `calculate_4d_bias_scorecards`, Cramér's V effect sizes, Cochran diagnostics, collapsed sparse-table tests, 95% bootstrap entropy CIs, multinomial bootstrap KL/JSD CIs, and hand-worked mathematical tests (`test_stats_engine.py`: 7/7 passed; `models/ieee_reproduction_summary.json`).
7. **Phases 8 & 9 — Leakage-Free Classical ML & Real SHAP:** Evaluated 70/15/15 split + `2024-Q4` temporal holdout across Multinomial LogReg (`56.4%` Macro F1, `66.9%` Acc, `67.7%` Weighted F1), OVR, SGD, NB; persisted `models/attack_type_ml_bundle.joblib`; integrated `shap.LinearExplainer` with verified additivity invariant (`test_corpus_and_ml.py`).
8. **Phases 10–13 — Real-Time Pipeline, Multilingual/Social, Drift & Recommender:** Wired Qwen/ML/NER/Sentiment/SHAP in `/api/analyze`, `/api/analyze/multilingual`, `/api/analyze/social`, quarter-over-quarter JSD drift (`corpus_jsd_drift` + `<5` guard), and topic-relevant diversity recommender (`no_suitable_alternatives` empty handling).
9. **Phases 14–17 — Frontend, E2E Suite, IEEE Comparison & Docs:** Rebuilt React UI (`1,607` modules), captured and verified 3 headless Chrome UI screenshots (`docs/screenshots/`), passed self-contained E2E suite (`23/23` API + `3/3` UI = `26/26` in `61.36s`), `37/37` unit/ML/NER/LLM/security tests (`40.99s`), `docker compose config --quiet`, and updated `IEEE_COMPARISON.md`, `README.md`, and `ARCHITECTURE_AND_PROJECT_REPORT.md`.

---

## Remaining External / Non-Code Blockers (Cannot Be Resolved Locally Without Owner / Host Action)

| ID | Category | Remaining Item | Impact & Required Owner Action |
| :--- | :--- | :--- | :--- |
| EXT-01 | Security | **External MongoDB Atlas credential rotation** | Legacy `mongodb+srv://` credentials remain in git history commits (`ced8624`–`0aaf10e`). Active config is clean; account owner must rotate/revoke the MongoDB Atlas password externally and optionally rewrite git history before public distribution. |
| EXT-02 | Deployment | **Live Docker Compose runtime check** | `docker compose config -q` passed and `cyber-media-bias-frontend` image built cleanly (`node:18-alpine` -> `nginx:alpine`), while `backend` image build / `docker compose up` was interrupted by host `dockerDesktopLinuxEngine` pipe disconnection; container runtime remains **UNVERIFIED**. Run `docker compose up --build` on a host with an active Docker Desktop GUI/WSL session. |
| EXT-03 | Dataset Scope | **Title-only empirical corpus (`8,947` events vs `1.23M` bodies)** | Owner-supplied `CyberNewsDataURLs.xlsx` contains headlines + structured metadata only (`DrSufi/CyberNews` specifies `license: None`), bounding title-only ML accuracy (`66.9%` attack / `69.1%` industry) and CPU `Qwen2.5-0.5B` headline accuracy compared to IEEE's full-article pipeline (`81.2%`). |
| EXT-04 | Social API | **Live authenticated X / Reddit & News API keys** | User-submitted text and verified free public RSS feeds (**CISA XML**, **BleepingComputer**, **HN Security RSS**) work cleanly; authenticated X/Twitter v2, Reddit OAuth (`reddit.com/.../.rss` returned `404`), and commercial News API ingestion remain unconfigured. |
| EXT-05 | Documentation | **Original abstract & IEEE PDFs absent from workspace** | Neither PDF is present in `f:\Projects\cyber-media-bias`; alignment verification relied on the baseline audit matrices and user approvals. |
