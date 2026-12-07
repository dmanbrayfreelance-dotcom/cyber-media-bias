import logging
from typing import List, Optional

from fastapi import APIRouter, HTTPException, Query, status

from backend.app.config import settings
from backend.app.db.mongo import db_manager
from backend.app.models.schemas import (
    ArticleItem,
    FeatureAttribution,
    LiveAnalysisRequest,
    LiveAnalysisResponse,
    MultilingualAnalysisRequest,
    MultilingualAnalysisResponse,
    NeutralRewriteRequest,
    NeutralRewriteResponse,
    SocialAnalysisRequest,
    SocialAnalysisResponse,
)
from backend.app.services.enhancements import EnhancementsService
from backend.app.services.extractor import ExtractorService
from backend.app.services.incident_matcher import incident_matcher
from backend.app.services.ingestion import (
    IngestionError,
    IngestionService,
    UnsafeURLError,
)
from backend.app.services.llm_classifier import (
    LLMInferenceError,
    llm_classifier,
)
from backend.app.services.ml_classifier import ml_service
from backend.app.services.ner_service import ner_service
from backend.app.services.reporting_tendency import reporting_tendency_service
from backend.app.services.scoring_service import scoring_service
from backend.app.services.social_service import fetch_reddit_posts, fetch_x_posts, social_service
from backend.app.services.stats_engine import StatsEngine

logger = logging.getLogger("cyberbiaslens.analyze")

router = APIRouter(prefix="/analyze", tags=["Real-Time Bias Analysis"])
HTTP_422_STATUS = getattr(status, "HTTP_422_UNPROCESSABLE_CONTENT", 422)

SAMPLE_SOCIAL_POSTS = [
    {
        "platform": "X (Sample Public Post)",
        "author": "soc_watch_demo",
        "text": "BREAKING: Massive LockBit ransomware attack hits European hospital network! #ransomware #infosec CVE-2024-3094 unpatched!",
    },
    {
        "platform": "Reddit r/cybersecurity (Sample)",
        "author": "netsec_analyst",
        "text": "CISA released technical remediation advisory for CVE-2024-21887 affecting enterprise VPN appliances in the US; apply vendor patch immediately.",
    },
    {
        "platform": "X (Sample Public Post)",
        "author": "threat_intel_feed",
        "text": "DDoS botnet targeting financial banking portals across Singapore and Tokyo today. Mitigation via upstream scrubbing active. #DDoS #APAC",
    },
]


@router.post("", response_model=LiveAnalysisResponse)
async def analyze_content(req: LiveAnalysisRequest):
    """
    Real-time bias analyzer endpoint:
    Input -> safe URL/text retrieval -> generative LLM extraction -> multilingual NER ->
    model-backed significance & sentiment -> 4D bias context -> ML prediction & SHAP ->
    incident-relevant balanced source recommendations.
    """
    raw_text = ""
    domain = "custom-input.org"
    source_name = req.custom_source or "User Submission"
    title = "Cybersecurity Threat Intel Assessment"

    if req.input_type == "url":
        url = req.content.strip()
        domain = IngestionService.normalize_domain(url)
        source_name = req.custom_source or IngestionService.get_source_name_from_domain(domain)

        try:
            fetch_result = await IngestionService.fetch_url_content(url)
        except UnsafeURLError as exc:
            raise HTTPException(status_code=HTTP_422_STATUS, detail=str(exc)) from exc
        except IngestionError as exc:
            raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail=str(exc)) from exc
        raw_text = fetch_result["body"]
        title = fetch_result["title"]
    else:
        raw_text = req.content.strip()
        lines = [line.strip() for line in raw_text.split("\n") if line.strip()]
        if lines:
            title = lines[0][:120]
        if req.custom_source:
            domain = IngestionService.normalize_domain(req.custom_source)

    if not raw_text or len(raw_text) < 10:
        raise HTTPException(status_code=400, detail="Input content is too short to analyze.")

    all_articles = db_manager.get_all_articles()
    if not ml_service.is_trained and all_articles:
        ml_service.load_or_train(all_articles)
    if not ml_service.is_industry_trained and all_articles:
        ml_service.load_or_train_industry(all_articles)
    if not scoring_service.is_sig_trained and all_articles:
        scoring_service.load_or_train_significance(all_articles)

    # 1. Auxiliary rule baseline (CVE extraction + baseline fallback if LLM disabled)
    extracted = ExtractorService.analyze_full_text(raw_text, domain=domain)
    inference_provider = "rule_based"
    inference_model = None
    inference_disclosure = "Rule-based baseline extraction (LLM disabled via configuration)."
    llm_result = None

    # 2. Optional generative LLM extraction (OpenAI or local Qwen2.5-0.5B-Instruct)
    # Preserved for cyber-relevance filtering, geographic fallback, and auxiliary structured context.
    llm_attack_type = None
    llm_affected_industry = None
    llm_summary = None
    if llm_classifier.enabled and getattr(req, "run_llm", True):
        try:
            llm_result = await llm_classifier.classify(raw_text)
        except LLMInferenceError as exc:
            raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail=str(exc)) from exc
        if not llm_result["cybersecurity_relevant"]:
            raise HTTPException(
                status_code=HTTP_422_STATUS,
                detail="The configured generative LLM classified this input as not cybersecurity-relevant.",
            )
        llm_attack_type = llm_result["attack_type"]
        llm_affected_industry = llm_result["affected_industry"]
        llm_summary = (llm_result.get("metadata") or {}).get("summary")
        if llm_result["location"] != "Unknown":
            extracted["location"] = llm_result["location"]
        if llm_result.get("country") and llm_result["country"] != "Unknown":
            extracted["country"] = llm_result["country"]
        inference_provider = llm_result["provider"]
        inference_model = llm_result["model"]
        inference_disclosure = (
            f"Optional generative context from {llm_result['model']} ({llm_result['provider']}); "
            "primary attack type & industry come from the higher-accuracy trained Multinomial LogReg models."
        )

    # 3. Genuine multilingual NER with incident vs incidental disambiguation
    ner_region, ner_country, ner_locations, ner_provider = ner_service.resolve_incident_geography(raw_text)
    ner_status = ner_service.status()
    if ner_locations:
        extracted["country"] = ner_country
        if ner_region != "Global" or extracted["location"] in {"Unknown", "North America"}:
            extracted["location"] = ner_region

    # 4. Trained Multinomial LogReg (default primary predictor for attack_type & affected_industry)
    ml_pred = ml_service.predict_attack_type(raw_text) if ml_service.is_trained else None
    ml_ind_pred = ml_service.predict_industry(raw_text) if ml_service.is_industry_trained else None

    if ml_pred is not None:
        extracted["attack_type"] = ml_pred["predicted_attack_type"]
        extracted["attack_type_confidence"] = ml_pred["confidence"]
        attack_type_source = "trained_ml_multinomial_logreg"
    else:
        attack_type_source = "rule_based_fallback"

    if ml_ind_pred is not None:
        extracted["affected_industry"] = ml_ind_pred["predicted_industry"]
        affected_industry_source = "trained_ml_multinomial_logreg"
    else:
        affected_industry_source = "rule_based_fallback"

    if llm_result is not None:
        hybrid_disclosure = (
            f"Primary Attack={extracted['attack_type']} & Industry={extracted['affected_industry']} "
            f"(source=trained_ml_multinomial_logreg; SHAP aligned to '{extracted['attack_type']}'). "
            f"Optional LLM extraction: Attack={llm_attack_type}, Industry={llm_affected_industry}."
        )
    else:
        hybrid_disclosure = (
            f"Primary Attack={extracted['attack_type']} & Industry={extracted['affected_industry']} "
            f"(source={attack_type_source}; SHAP aligned to '{extracted['attack_type']}'); optional generative LLM not executed."
        )

    # 5. Trained 0-5 significance regressor + multilingual BERT sentiment + SSTI framing
    scored = scoring_service.score_article(raw_text, extracted["attack_type"], extracted["affected_industry"])

    # 6. Genuine SHAP attributions strictly tied to the trained ML model and displayed prediction
    shap_target = ml_pred["predicted_attack_type"] if ml_pred else extracted["attack_type"]
    shap_attributions = ml_service.explain_prediction(raw_text, shap_target)

    # 6. Source entropy & 4D bias context + incident-relevant balanced recommendations
    source_entropies = StatsEngine.calculate_source_entropies(all_articles)
    source_context = None
    for s in source_entropies:
        if s["source"].lower() == source_name.lower() or s["source_domain"].lower() == domain.lower():
            source_context = {
                "source": s["source"],
                "composite_normalized_entropy": s["composite_normalized_entropy"],
                "category": s["category"],
                "top_attack_bias": max(s["attack_distribution"], key=s["attack_distribution"].get),
            }
            break

    bias_4d_context = None
    bias_4d = StatsEngine.calculate_4d_bias_scorecards(all_articles, min_articles=5)
    for b in bias_4d["sources"]:
        if b["source"].lower() == source_name.lower() or b["source_domain"].lower() == domain.lower():
            bias_4d_context = b
            break

    # 6b. SHAP explanation of the paper-aligned reporting-tendency model for this source/location/significance
    reporting_tendency_explanation = None
    if reporting_tendency_service.is_trained:
        try:
            reporting_tendency_explanation = reporting_tendency_service.explain(
                domain, extracted["location"], int(scored["significance_score"])
            )
        except Exception as exc:  # explanation is auxiliary; never fail the analysis
            logger.warning("Reporting-tendency explanation failed: %s", exc)

    incident_matches = incident_matcher.find_matches(
        all_articles,
        title if title and len(title) > 15 else raw_text[:300],
        attack_type=extracted["attack_type"],
        affected_industry=extracted["affected_industry"],
        location=extracted["location"],
        exclude_source=domain,
        source_entropies=source_entropies,
    )

    recs = EnhancementsService.recommend_balanced_sources(
        analyzed_source=source_name,
        source_entropies=source_entropies,
        articles=all_articles,
        attack_type=extracted["attack_type"],
        affected_industry=extracted["affected_industry"],
        query_text=raw_text[:300],
    )

    return LiveAnalysisResponse(
        extracted_title=title,
        source_domain=domain,
        detected_source=source_name,
        attack_type=extracted["attack_type"],
        attack_type_confidence=extracted["attack_type_confidence"],
        ml_predicted_attack_type=ml_pred["predicted_attack_type"] if ml_pred else None,
        ml_confidence=ml_pred["confidence"] if ml_pred else None,
        ml_class_probabilities=ml_pred["class_probabilities"] if ml_pred else None,
        affected_industry=extracted["affected_industry"],
        location=extracted["location"],
        country=extracted["country"],
        significance_score=scored["significance_score"],
        significance_raw=scored["significance_raw"],
        significance_method=scored["significance_method"],
        cve_ids=extracted["cve_ids"],
        framing=scored["framing"],
        alarmist_score=scored["alarmist_score"],
        technical_score=scored["technical_score"],
        ssti_quadrant=scored["ssti_quadrant"],
        sentiment_score=scored["sentiment_score"],
        sentiment_label=scored["sentiment_label"],
        sentiment_confidence=scored["sentiment_confidence"],
        sentiment_model=scored["sentiment_model"],
        sentiment_method=scored["sentiment_method"],
        alarmist_cues=scored["alarmist_cues"],
        technical_cues=scored["technical_cues"],
        shap_attributions=[FeatureAttribution(**attr) for attr in shap_attributions],
        explanation_method="shap.LinearExplainer" if ml_service.is_trained else "unavailable",
        source_entropy_context=source_context,
        bias_4d_context=bias_4d_context,
        divergence_flag=f"{scored['ssti_quadrant']} detected" if scored["alarmist_score"] > 65 else None,
        counter_narrative_sources=recs["recommended_balanced_outlets"],
        inference_provider=inference_provider,
        inference_model=inference_model,
        inference_disclosure=inference_disclosure,
        llm_attack_type=llm_attack_type,
        llm_affected_industry=llm_affected_industry,
        llm_summary=llm_summary,
        attack_type_source=attack_type_source,
        ml_affected_industry=ml_ind_pred["predicted_industry"] if ml_ind_pred else None,
        ml_industry_confidence=ml_ind_pred["confidence"] if ml_ind_pred else None,
        affected_industry_source=affected_industry_source,
        hybrid_disclosure=hybrid_disclosure,
        explanation_target_class=shap_target,
        ner_provider=ner_provider,
        ner_model=ner_status.get("model"),
        ner_locations=ner_locations,
        scoring_method=scored["scoring_method"],
        scoring_disclosure=scored["scoring_disclosure"],
        reporting_tendency_explanation=reporting_tendency_explanation,
        incident_matches=incident_matches,
    )


@router.get("/articles", response_model=List[ArticleItem])
async def list_articles(
    source: Optional[str] = None,
    attack_type: Optional[str] = None,
    quarter: Optional[str] = None,
    limit: int = Query(default=100, le=500),
):
    """Retrieves structured cybersecurity event articles with optional filters."""
    articles = db_manager.get_all_articles()
    filtered = articles

    if source:
        filtered = [a for a in filtered if a.get("source", "").lower() == source.lower() or a.get("source_domain", "").lower() == source.lower()]
    if attack_type:
        filtered = [a for a in filtered if a.get("attack_type", "").lower() == attack_type.lower()]
    if quarter:
        filtered = [a for a in filtered if a.get("quarter", "").lower() == quarter.lower()]

    return filtered[:limit]


@router.post("/articles", response_model=ArticleItem)
async def create_article(article: ArticleItem):
    """Inserts a new article into MongoDB and memory store."""
    if not settings.ALLOW_DATA_MUTATIONS:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Data mutation endpoints are disabled by default.",
        )
    created = db_manager.insert_article(article.model_dump())
    return created


@router.post("/multilingual", response_model=MultilingualAnalysisResponse)
async def analyze_multilingual_content(req: MultilingualAnalysisRequest):
    """
    Dynamic Multilingual Bias, NER, Sentiment & Framing Pipeline.
    Runs genuine multilingual NER and sentiment directly on submitted text,
    translates with provenance disclosure, and compares framing against the active corpus.
    """
    raw_text = req.text_or_url.strip()
    if raw_text.startswith("http://") or raw_text.startswith("https://"):
        try:
            fetch_res = await IngestionService.fetch_url_content(raw_text)
        except UnsafeURLError as exc:
            raise HTTPException(status_code=HTTP_422_STATUS, detail=str(exc)) from exc
        except IngestionError as exc:
            raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail=str(exc)) from exc
        raw_text = f"{fetch_res['title']}\n{fetch_res['body']}"

    lang_info = IngestionService.detect_and_normalize_language(raw_text)
    src_lang = req.expected_language or lang_info["lang"]

    # Multilingual NER & sentiment on original text first
    ner_region, ner_country, ner_locations, ner_provider = ner_service.resolve_incident_geography(raw_text)
    sentiment = scoring_service.analyze_sentiment(raw_text)

    translated, translation_method = IngestionService.translate_to_english_with_provenance(
        raw_text,
        src_lang,
        local_translator=llm_classifier.translate_local if llm_classifier.local_enabled else None,
    )
    translation_disclosure = {
        "native_english": "No translation needed.",
        "local_qwen_translation": "Translated locally by Qwen2.5-0.5B-Instruct; text did not leave this machine. Small-model translation may be imperfect.",
        "mymemory_public_api_external": "Translated by the external MyMemory public API (ENABLE_EXTERNAL_TRANSLATION=true): the text was sent to a third-party service.",
        "offline_lexicon_fallback": "No translator available: only a domain-glossary gloss was applied, so English-trained classifiers may be unreliable.",
    }.get(translation_method, translation_method)
    support_note = None
    if not lang_info.get("ner_supported", True) or not lang_info.get("sentiment_supported", True):
        support_note = (
            f"{lang_info['name']} is not supported by the local "
            + ", ".join(
                n for n, ok in (("NER model", lang_info.get("ner_supported", True)), ("sentiment model", lang_info.get("sentiment_supported", True))) if not ok
            )
            + "; those outputs are unreliable for this language."
        )

    all_articles = db_manager.get_all_articles()
    if not ml_service.is_trained and all_articles:
        ml_service.load_or_train(all_articles)
    if not ml_service.is_industry_trained and all_articles:
        ml_service.load_or_train_industry(all_articles)
    if not scoring_service.is_sig_trained and all_articles:
        scoring_service.load_or_train_significance(all_articles)

    extracted = ExtractorService.analyze_full_text(translated, domain="regional-source.org")
    inference_provider = "trained_ml_multinomial_logreg" if ml_service.is_trained else "rule_based"
    if ml_service.is_trained:
        extracted["attack_type"] = ml_service.predict_attack_type(translated)["predicted_attack_type"]
    if ml_service.is_industry_trained:
        extracted["affected_industry"] = ml_service.predict_industry(translated)["predicted_industry"]

    if llm_classifier.enabled:
        try:
            llm_res = await llm_classifier.classify(translated)
            if llm_res["location"] != "Unknown":
                extracted["location"] = llm_res["location"]
            if ml_service.is_trained:
                inference_provider = f"trained_ml+{llm_res['provider']}"
            else:
                extracted["attack_type"] = llm_res["attack_type"]
                extracted["affected_industry"] = llm_res["affected_industry"]
                inference_provider = llm_res["provider"]
        except LLMInferenceError:
            pass

    if ner_locations:
        extracted["location"] = ner_region if ner_region != "Global" else extracted["location"]
    else:
        ner_country = extracted["country"]

    scored = scoring_service.score_article(translated, extracted["attack_type"], extracted["affected_industry"])

    corpus_alarm = (
        round(sum(float(a.get("alarmist_score", 0.0)) for a in all_articles) / max(1, len(all_articles)), 2)
        if all_articles
        else None
    )
    gap_score = round(abs(scored["alarmist_score"] - corpus_alarm), 2) if corpus_alarm is not None else None
    framing_expl = (
        f"Computed alarmism delta ({gap_score} pts) against active {len(all_articles)}-record English corpus mean "
        f"({corpus_alarm}); translation method: {translation_method}."
        if corpus_alarm is not None
        else "Active corpus baseline unavailable."
    )

    return MultilingualAnalysisResponse(
        detected_language=src_lang,
        language_name=lang_info["name"],
        confidence=lang_info["confidence"],
        original_text_snippet=raw_text[:300] + "..." if len(raw_text) > 300 else raw_text,
        translated_english_text=translated[:600] + "..." if len(translated) > 600 else translated,
        translation_method=translation_method,
        extracted_attack_type=extracted["attack_type"],
        affected_industry=extracted["affected_industry"],
        location=extracted["location"],
        country=ner_country,
        ner_provider=ner_provider,
        ner_locations=ner_locations,
        significance_score=scored["significance_score"],
        sentiment_score=sentiment["sentiment_score"],
        sentiment_label=sentiment["sentiment_label"],
        sentiment_model=sentiment["sentiment_model"],
        regional_framing=scored["framing"],
        regional_alarmist_score=scored["alarmist_score"],
        regional_technical_score=scored["technical_score"],
        western_baseline_gap_score=gap_score,
        western_corpus_baseline_alarmist=corpus_alarm,
        framing_discrepancy_explanation=framing_expl,
        cve_ids=extracted["cve_ids"],
        inference_provider=inference_provider,
        detection_method=lang_info.get("method"),
        translation_disclosure=translation_disclosure,
        local_model_support={
            "ner_supported": lang_info.get("ner_supported"),
            "sentiment_supported": lang_info.get("sentiment_supported"),
            "note": support_note,
        },
    )


@router.post("/social", response_model=SocialAnalysisResponse)
async def analyze_social_feed(req: SocialAnalysisRequest):
    """
    Social media (user-submitted X/Reddit text or public Reddit RSS) analysis endpoint.
    Explicitly discloses that authenticated X/Reddit APIs are not configured.
    """
    all_articles = db_manager.get_all_articles()
    posts_payload: List[dict] = []
    source_mode = "user_submitted_posts"

    if req.reddit_rss_url:
        try:
            items = await IngestionService.fetch_rss_feed(req.reddit_rss_url, max_items=10)
        except UnsafeURLError as exc:
            raise HTTPException(status_code=HTTP_422_STATUS, detail=str(exc)) from exc
        except IngestionError as exc:
            raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail=str(exc)) from exc
        posts_payload = [
            {"platform": "Public RSS Social Feed", "author": item.get("source", "rss"), "text": f"{item['title']} {item['summary']}"}
            for item in items
        ]
        source_mode = "public_rss_feed"
    elif req.reddit_subreddit or req.x_query:
        try:
            if req.reddit_subreddit:
                posts_payload = await fetch_reddit_posts(req.reddit_subreddit)
                source_mode = "reddit_official_api"
            else:
                posts_payload = await fetch_x_posts(req.x_query or "")
                source_mode = "x_api_v2"
        except RuntimeError as exc:  # credentials not configured
            raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail=str(exc)) from exc
        except ValueError as exc:
            raise HTTPException(status_code=HTTP_422_STATUS, detail=str(exc)) from exc
        except Exception as exc:
            raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail=f"Social API request failed: {type(exc).__name__}") from exc
    elif req.posts:
        posts_payload = [p.model_dump() for p in req.posts]
    elif req.use_sample_fixture:
        # Explicit opt-in only: clearly labelled demonstration posts, never used silently.
        posts_payload = list(SAMPLE_SOCIAL_POSTS)
        source_mode = "sample_social_fixture_demo"
    else:
        raise HTTPException(
            status_code=HTTP_422_STATUS,
            detail="Provide posts, a public RSS URL, a subreddit (Reddit API) or an X query, or set use_sample_fixture=true for the labelled demo.",
        )

    return social_service.analyze_posts(posts_payload, all_articles, source_mode=source_mode)


@router.post("/rewrite", response_model=NeutralRewriteResponse)
async def rewrite_neutral_summary(req: NeutralRewriteRequest):
    """
    Neutral / Fact-Focused Rewrite & De-Biasing Assistant.
    Strips hype words and emotional adjectives, producing an objective, CVE-anchored technical brief.
    """
    return EnhancementsService.generate_neutral_rewrite(
        headline=req.headline,
        content=req.content,
        source_domain=req.source_domain or "input-article.com",
    )
