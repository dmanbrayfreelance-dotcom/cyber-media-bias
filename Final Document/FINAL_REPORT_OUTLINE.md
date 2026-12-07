# Final Report Outline: A New Computational Method for Quantification and Analysis of Media Bias in Cybersecurity Reporting

**Status:** outline only. The full report will be written separately.

**Template:** none was found in `Final Document/` or in the original download folder, so this follows a standard B.Tech/B.E. chapter structure. If your department provides a template, map these chapters onto it.

**Rule for writing:** every number must come from the root `README.md`, the model manifests in `Codes/cyber-media-bias/models/`, or a screenshot in `Screenshots/`. Do not use figures from `audit-reports/` (superseded).

---

## Front matter
- Title page, certificate, declaration, acknowledgement
- Abstract: use the approved abstract (`Final Document/Abstract Media Bias in Cybersecurity Reporting.pdf`). Do not change its claims; add a short note that the paper's reported results are quoted, not reproduced.
- Table of contents, list of figures (Screenshots 01–24, UML diagrams 1–7), list of tables, abbreviations (MLR, LR, NB, SHAP, NER, JSD, KL, SSTI, SSRF)

## Chapter 1: Introduction
- 1.1 Background: media bias in cybersecurity news, along four dimensions (location, significance, attack type, industry)
- 1.2 Problem statement
- 1.3 Objectives: README §2
- 1.4 Scope and assumptions: headline-level dataset; CPU-only open-source tools
- 1.5 Organization of the report

## Chapter 2: Literature Survey
- 2.1 Base paper: Sufi, *IEEE TCSS* vol. 12 no. 6, 2025, DOI 10.1109/TCSS.2025.3560199. Summarise method and results (README §4).
- 2.2 Related work: **take only from the base paper's own reference list** (read them and cite correctly). Do not add papers that were not read.
- 2.3 Gaps identified: proprietary platform, no live analysis, no explainability, no same-incident recommendation, internal inconsistencies (README §4)

## Chapter 3: Existing System
- Power Automate → Dataverse → Power BI pipeline, closed GPT-3.5, Azure NER (README §5)
- Disadvantages

## Chapter 4: Proposed System
- 4.1 Overview (README §6)
- 4.2 Advantages
- 4.3 Feature list (README §7) and the 12 enhancements (README §14)

## Chapter 5: System Requirements
- 5.1 Hardware: CPU, 8–16 GB RAM, ~5 GB disk, no GPU
- 5.2 Software: Python 3.10, Node 18+, FastAPI, React/Vite, scikit-learn, SciPy, SHAP, Transformers, spaCy (`Softwares Used/SOFTWARE_REQUIREMENTS.md`)
- 5.3 Deviations from the abstract's software list: Plotly → custom charts; SQLite/PostgreSQL → local JSON (MongoDB optional); Statsmodels not used

## Chapter 6: Methodology
- 6.1 Dataset: DrSufi/CyberNewsBias, 9,314 rows → 9,311 events (3 exact duplicates), 8,947 articles, label normalization (README §10)
- 6.2 Attribute extraction: Qwen relevance filter, TF-IDF Multinomial LR, NER, Ridge significance, domain regex
- 6.3 Statistical methods: chi-square (+ Cramér's V, expected-cell check), Shannon entropy, KL/JSD, Dirichlet Bayesian posteriors, 4-D bias score
- 6.4 Paper formulation MLR (Eq. 13) with LR/NB baselines
- 6.5 Evaluation protocol: article-grouped 70/15/15 split, seed 42, grouped 5-fold CV, McNemar test, per-quarter metrics
- 6.6 Explainability: headline SHAP vs reporting-tendency SHAP vs statistical breakdown
- 6.7 Enhancements: drift, incident matcher (0.6·cosine + 0.2·date + 0.2·attributes), regional gaps, sentiment/SSTI, multilingual pipeline

## Chapter 7: System Design (Architecture and UML)
- Use `UML Diagrams and Architecture/`: architecture, DFD, use case, activity, sequence, AI/ML workflow, deployment (export from Mermaid as PNG for the report)
- Database / record schema (architecture report §4)

## Chapter 8: Implementation
- 8.1 Backend modules: table from the architecture report §3
- 8.2 Frontend pages and components
- 8.3 Key code excerpts (short): grouped split, reporting-tendency training, incident matching, SSRF guard
- 8.4 Screenshots 01–24 with captions

## Chapter 9: Experimental Results
- 9.1 Paper model: MLR 47.4 % acc / 43.3 % W-F1; LR 47.1 % / 42.9 %; NB 47.5 % / 42.6 %; majority baseline 26.5 %; McNemar p = 0.607 (README §13.1)
- 9.2 Per-quarter table and confusion matrix
- 9.3 Headline classifier results (README §13.2)
- 9.4 Statistical results vs paper (README §13.3)
- 9.5 Discussion: why 81.2 % was not reproduced; no claim of superiority

## Chapter 10: Novelty and Enhancements
- The 12 verified enhancements (README §14), described as project-level, not research-level, contributions

## Chapter 11: Testing
- Test strategy: unit, integration, live API E2E, frontend E2E, headless browser
- Results: README §16 (78 pytest passed, browser 2/2)
- Sample test cases: SSRF block, non-cyber rejection, language detection, chi-square verdict, no-match fallback

## Chapter 12: Limitations
- README §18: headlines only, paper results not reproduced, Qwen 0.5B limits, Hindi/Telugu limited, Reddit/X unverified, MongoDB credential history

## Chapter 13: Conclusion and Future Scope
- Conclusion: what was built and verified
- Future scope: article bodies, larger multilingual models, verified social API access, News API collection, cloud deployment test

## References
Cite only what was actually used:
1. F. Sufi, "Media Bias in Cybersecurity Reporting," *IEEE Transactions on Computational Social Systems*, vol. 12, no. 6, 2025, DOI 10.1109/TCSS.2025.3560199.
2. Dataset: DrSufi/CyberNewsBias, `CyberNewsDataURLs.xlsx`, GitHub.
3. Software documentation as used: scikit-learn, SciPy, SHAP, Hugging Face Transformers, spaCy, FastAPI, React, Vite. Cite each project's official citation or documentation page.
4. Models as used: Qwen2.5-0.5B-Instruct (Qwen team), Babelscape/wikineural-multilingual-ner, nlptown/bert-base-multilingual-uncased-sentiment. Cite their model cards or papers.
5. Related-work papers from the base paper's reference list (Chapter 2.2), only after reading them.

## Appendices
- A: Installation and execution (README §20)
- B: API endpoint list
- C: Requirement traceability matrix (README §12)
