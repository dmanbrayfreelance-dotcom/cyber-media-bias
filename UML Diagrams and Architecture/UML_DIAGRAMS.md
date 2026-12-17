# CyberBiasLens Pro: UML and Workflow Diagrams

These diagrams describe the implementation as it exists in `Codes/cyber-media-bias`, as verified on 7 Dec 2026. They are written in Mermaid, which renders on GitHub, in VS Code (Markdown preview with a Mermaid extension) and at https://mermaid.live. Rendered PNG versions of every diagram, drawn from the same source code, are in this folder and listed in the table below.

The **system architecture** and **data flow** diagrams are in [`ARCHITECTURE_AND_PROJECT_REPORT.md`](ARCHITECTURE_AND_PROJECT_REPORT.md) §1–§2 and are not repeated here.

| # | Diagram | Mermaid source | Image |
|---|---|---|---|
| 1 | System architecture | `ARCHITECTURE_AND_PROJECT_REPORT.md` §1 | [`01_system_architecture.png`](01_system_architecture.png) |
| 2 | Data flow (DFD) | `ARCHITECTURE_AND_PROJECT_REPORT.md` §2 | [`02_data_flow_diagram.png`](02_data_flow_diagram.png) |
| 3 | Use case | this file §3 | [`03_use_case_diagram.png`](03_use_case_diagram.png) |
| 4 | Activity (live analysis) | this file §4 | [`04_activity_diagram.png`](04_activity_diagram.png) |
| 5 | Sequence (`POST /api/analyze`) | this file §5 | [`05_sequence_diagram.png`](05_sequence_diagram.png) |
| 6 | AI/ML processing workflow | this file §6 | [`06_ai_ml_workflow.png`](06_ai_ml_workflow.png) |
| 7 | Deployment architecture | this file §7 | [`07_deployment_architecture.png`](07_deployment_architecture.png) |
| 8 | Class diagram (main backend classes) | image only | [`08_class_diagram.png`](08_class_diagram.png) |

---

## 3. Use Case Diagram

Mermaid has no native UML use-case shape, so actors are drawn as stadium nodes and use cases as rounded nodes. All use cases exist in the running application.

```mermaid
flowchart LR
    Analyst([Analyst / Student / Researcher])
    Admin([Administrator / Deployer])
    Ext([External services: optional Reddit API, X API, MongoDB Atlas])

    subgraph System["CyberBiasLens Pro"]
        UC1(View bias dashboard: heatmaps, chi-square, 4-D scorecard, entropy)
        UC2(Analyze article text or URL in real time)
        UC3(Analyze social posts or public RSS)
        UC4(Analyze non-English text)
        UC5(View paper model: MLR vs LR vs NB)
        UC6(View SHAP explanations: headline and reporting tendency)
        UC7(Track quarterly drift)
        UC8(Get same-incident alternative sources)
        UC9(Explore regional narrative gaps)
        UC10(Credibility, convergence, echo chamber, blind spots)
        UC11(Bayesian what-if simulation)
        UC12(Generate and export audit brief MD / JSON / CSV)
        UC13(Neutral rewrite of a sensational headline)
        UC14(Configure environment: .env flags, credentials)
    end

    Analyst --> UC1 & UC2 & UC3 & UC4 & UC5 & UC6 & UC7 & UC8 & UC9 & UC10 & UC11 & UC12 & UC13
    Admin --> UC14
    UC2 -. includes .-> UC6
    UC2 -. includes .-> UC8
    UC3 -. optional .-> Ext
    UC14 -. optional .-> Ext
```

## 4. Activity Diagram: Live Article Analysis

```mermaid
flowchart TD
    A([Start: user submits text, URL or social post]) --> B{Input type?}
    B -- URL --> C[SSRF-safe fetch: scheme, DNS/IP, redirect, MIME and size checks]
    C --> C1{Safe and reachable?}
    C1 -- No --> X1([422 or 502 error shown in UI])
    C1 -- Yes --> D[Extract title and text]
    B -- Text / Social --> D
    D --> E{Length >= minimum?}
    E -- No --> X2([400: input too short])
    E -- Yes --> F[Qwen2.5-0.5B relevance check + summary]
    F --> G{Cybersecurity relevant?}
    G -- No --> X3([422: not cybersecurity-relevant])
    G -- Yes --> H[TF-IDF Multinomial LR: attack type + industry]
    H --> I[Multilingual NER: incident location -> region]
    I --> J[Ridge significance 0-5 + nlptown sentiment + SSTI framing]
    J --> K[Headline SHAP + reporting-tendency SHAP]
    K --> L[Source entropy / 4-D context]
    L --> M[Incident matcher: same-incident and related outlets]
    M --> N{Any match >= 0.25 cosine?}
    N -- No --> O[Show honest 'no matching incident' + topic-level outlets]
    N -- Yes --> P[Show same-incident / related outlets + topic-level outlets]
    O --> Q([Render scorecard in React UI])
    P --> Q
```

## 5. Sequence Diagram: `POST /api/analyze`

```mermaid
sequenceDiagram
    actor U as User (browser)
    participant FE as React UI (LiveBiasAnalyzer)
    participant API as FastAPI routes/analyze.py
    participant ING as IngestionService
    participant LLM as LLMClassifier (Qwen)
    participant ML as MLClassifierService
    participant NER as NERService
    participant SC as ScoringService
    participant RT as ReportingTendencyService
    participant IM as IncidentMatcher
    participant DB as Local JSON corpus (9,311 events)

    U->>FE: Paste text / URL, click Run Bias Analysis
    FE->>API: POST /api/analyze {input_type, content}
    alt input_type = url
        API->>ING: safe_fetch(url)
        ING-->>API: title + text (or UnsafeURLError -> 422)
    end
    API->>LLM: relevance + summary
    LLM-->>API: relevant? (else 422)
    API->>ML: predict attack type, industry + SHAP
    API->>NER: extract locations
    API->>SC: significance, sentiment, framing
    API->>DB: get_all_articles()
    API->>RT: explain(source, location, significance)
    API->>IM: find_matches(title, attributes)
    IM-->>API: same_incident / closely_related / no_matching_incident
    API-->>FE: LiveAnalysisResponse JSON
    FE-->>U: Scorecard, SHAP cards, alternative sources
```

## 6. AI/ML Processing Workflow (training and evaluation)

```mermaid
flowchart TD
    R[(data/external: 9,314 raw rows, DrSufi/CyberNewsBias)] --> N1[normalize_real_corpus.py: remove 3 exact duplicates, map labels, canonical article_key]
    N1 --> C[(data/processed: 9,311 events, 8,947 articles)]
    C --> S[Article-grouped split: GroupShuffleSplit 70/15/15, seed 42]
    S --> M1[Headline model: TF-IDF fit on train -> Multinomial LR vs OVR LR, NB, SGD]
    S --> M2[Paper model Eq. 13: one-hot source + location + significance -> MLR vs OVR LR vs Categorical NB]
    S --> M3[Significance: TF-IDF + Ridge 0-5]
    S --> M4[Industry: TF-IDF + Multinomial LR]
    M1 --> E1[Test metrics, 2024-Q4 temporal hold-out, SHAP LinearExplainer]
    M2 --> E2[Test + per-quarter P/R/F1, confusion matrix, McNemar, grouped 5-fold CV, SHAP by predictor]
    M3 --> E3[MAE vs mean baseline]
    M1 & M2 & M3 & M4 --> J[(models/*.joblib + JSON manifests)]
    C --> ST[StatsEngine: chi-square, entropy, KL/JSD, Bayesian, 4-D bias, drift]
    C --> IMX[IncidentMatcher: TF-IDF cosine clusters -> regional gaps]
    J --> APIX[FastAPI endpoints] 
    ST --> APIX
    IMX --> APIX
```

Models retrain automatically (seconds, CPU) only when the stored `corpus_size` differs from the active corpus.

## 7. Deployment Architecture

```mermaid
flowchart LR
    subgraph Local["Local / lab machine (verified)"]
        B1[Browser] --> V[Vite dev server :5173<br/>proxy /api -> :8000]
        V --> U1[Uvicorn FastAPI :8000]
        U1 --> F1[(data/processed JSON)]
        U1 --> F2[(models/*.joblib)]
        U1 --> F3[(.model_cache/huggingface<br/>Qwen, wikineural, nlptown)]
    end

    subgraph Cloud["Cloud configuration (present, not redeployed)"]
        B2[Browser] --> VC[Vercel static frontend<br/>vercel.json rewrites /api/*]
        VC --> RD[Render web service<br/>render.yaml: uvicorn backend.app.main:app]
        RD -.optional.-> MA[(MongoDB Atlas<br/>MONGODB_URI secret)]
    end

    subgraph Docker["docker-compose.yml (optional, not re-verified)"]
        DF[frontend container] --> DB2[backend container]
    end
```

Notes:
- The cloud and Docker paths are configuration only. They were not redeployed or re-tested in this freeze.
- Small cloud instances may not have enough memory for the local transformer models. Set `ENABLE_LOCAL_LLM=false` there.
