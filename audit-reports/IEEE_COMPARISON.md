# IEEE Base-Paper Comparison

**Reference:** Fahim K. Sufi, “A New Computational Method for Quantification and Analysis of Media Bias in Cybersecurity Reporting,” IEEE Transactions on Computational Social Systems, 2025.  
**Audit rule:** The paper is a methodology baseline. Its findings and metrics are never project results unless reproduced with comparable data, task definitions, and evaluation evidence.

## Methodology reproduction

| Area | IEEE baseline | Current project evidence | Verdict |
| --- | --- | --- | --- |
| Corpus | 1.23M news articles filtered to 9,314 structured events, 144 sources, five quarters. | 141 records, 10 sources, eight quarters; exact deterministic generator output. | Not reproduced |
| Structured classification | Fine-tuned GPT-based extraction of attack type/industry and a regression significance score. | Keyword lexicons and hand-written scoring rules; no GPT/LLM/model artifact. | Not reproduced |
| Geographic extraction | Microsoft Cognitive Services deep-learning, multilingual NER. | Keyword-region lookup with default North America/United States. | Not reproduced |
| Source normalization | Main source domain extracted from URL. | Regex/string domain normalization. | Reproduced as a rule-based utility |
| Chi-square tests | Source versus attack, industry, and location association. | SciPy calculation exists, but synthetic inputs and extreme sparse expected counts prevent valid inference. | Code partial; empirical result not reproduced |
| Shannon entropy | Per-source attack-distribution entropy. | Dynamic entropy code exists. Inputs are synthetic and one generator label is omitted from a taxonomy. | Code partial; empirical result not reproduced |
| KL divergence | Directional distribution divergence. | Smoothed KL/Jensen-Shannon calculation exists. | Code partial; no real-data result |
| Multinomial logistic regression | Model predicts reporting tendencies and compares against logistic regression / Naive Bayes. | Runtime models fit only synthetic/leaky features. No trained artifact or valid evaluation; model does not determine live classification. | Not reproduced |
| Bayesian inference | Conditional source-event probabilities. | Formula returns non-normalized distributions. | Broken |
| Four bias dimensions | Location, significance, attack type, industry. | UI/service fields exist but derive from synthetic or heuristic values. | Demonstration only |

## Experimental performance comparison

| Metric | IEEE result | Our verified result | Difference | Comparison validity |
| --- | ---: | ---: | ---: | --- |
| Accuracy | 81.2% | No valid project result | Not calculable | Invalid: project data is synthetic and task/features differ |
| Precision | 83.5% | No valid project result | Not calculable | Invalid |
| Recall | 81.4% | No valid project result | Not calculable | Invalid |
| F1 score | 82.2% | No valid project result | Not calculable | Invalid |
| Proposed-model demo accuracy | Not applicable | 94.4% on a 36-record synthetic test split | Do not interpret | Invalid comparison |
| Proposed-model demo macro F1 | Not applicable | 86.3% on a 36-record synthetic test split | Do not interpret | Invalid comparison |
| SGD demo accuracy/F1 | Not applicable | 100% / 100% | Warning sign, not improvement | Invalid comparison |

The current source can reproduce a small demonstration calculation, not a research result. It must not claim an improvement over the IEEE paper.

## Claimed enhancements beyond the paper

| Enhancement promised by abstract | Current evidence | Scientifically defensible status |
| --- | --- | --- |
| Interactive real-time web analyzer | React/FastAPI UI and URL/text route exist. URL requests are SSRF-prone and failed fetches are scored as fabricated text. | Partially coded; not defensible as real-time article analysis |
| Multilingual support | Glossary substitution and optional free translation request; static regional narratives. | Not a multilingual NLP model/inference implementation |
| Social media extension | User can submit text labeled social; no X/Reddit ingestion, API, provenance, or dataset analysis. | Text-input prototype only |
| Sentiment and framing | Keyword/threshold SSTI scores. | Heuristic prototype only |
| SHAP explainability | Coefficient-times-feature contribution and hardcoded fallback; no SHAP package. | Not SHAP |
| Longitudinal drift | Synthetic eight-quarter data with defaults. | Demo visualization only |
| Balanced source recommendation | Entropy/static-domain ranking, no event matching or availability check. | Partial and not a same-incident recommender |

## Unsupported novelty claims to remove or reframe

- Do not state that the platform “empirically implements,” “validates,” or “significantly advances” the paper until valid data and evaluation exist.
- Do not call source specialization intentional manipulation, ideological bias, misinformation, or factual bias without a validated research design.
- Do not describe linear TF-IDF coefficients as SHAP.
- Do not characterize generated regional fixtures as live multilingual/social-media analysis.
- Do not present hardcoded dashboard or executive-brief values as measured outcomes.
- Do not call the project’s synthetic scores improvements over the IEEE paper.

## Accurate present-tense description

The evidence supports the following description:

> CyberBiasLens Pro is a prototype web application that demonstrates rule-based cybersecurity text extraction, classical-model experiments, and statistical visualizations on deterministic synthetic seed data. Its empirical data pipeline, model-backed extraction, Bayesian implementation, deployment security, and research-performance validation remain incomplete.

## Evidence locations

- Paper requirements and published metrics: Media_Bias_in_Cybersecurity_Reporting IEEE paper.pdf.
- Abstract extensions and approved stack: A_New_Computational_Method_for_Quantification_and_Analysis_of_Media_Bias_in_Cybersecurity_Reporting Abstract.pdf.
- Dataset generator: data/generate_seed_data.py.
- Statistics: backend/app/services/stats_engine.py.
- Model code: backend/app/services/ml_classifier.py.
- Extraction code: backend/app/services/extractor.py.
- Current report generator/UI static claims: backend/app/services/enhancements.py and frontend/src/pages/DashboardPage.tsx.
