from fastapi import APIRouter, HTTPException, Query
from typing import List, Optional
from fastapi import APIRouter, HTTPException, Query, status

from backend.app.models.schemas import (
    LiveAnalysisRequest, LiveAnalysisResponse, ArticleItem,
    MultilingualAnalysisRequest, MultilingualAnalysisResponse,
    NeutralRewriteRequest, NeutralRewriteResponse
)
from backend.app.config import settings
from backend.app.db.mongo import db_manager
from backend.app.services.ingestion import IngestionError, IngestionService, UnsafeURLError
from backend.app.services.extractor import ExtractorService
from backend.app.services.ml_classifier import ml_service
from backend.app.services.stats_engine import StatsEngine
from backend.app.services.enhancements import EnhancementsService
from backend.app.services.llm_classifier import LLMInferenceError, llm_classifier
from backend.app.services.ner_service import ner_service

router = APIRouter(prefix="/analyze", tags=["Real-Time Bias Analysis"])

@router.post("", response_model=LiveAnalysisResponse)
async def analyze_content(req: LiveAnalysisRequest):
    """
    Real-time bias analyzer endpoint:
    Accepts any cybersecurity news URL, raw article text, or social media post.
    Returns a prototype scorecard and linear model-feature contributions when available.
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
            raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(exc)) from exc
        except IngestionError as exc:
            raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail=str(exc)) from exc
        raw_text = fetch_result["body"]
        title = fetch_result["title"]
    else:
        raw_text = req.content.strip()
        # Derive title from first line if available
        lines = [line.strip() for line in raw_text.split("\n") if line.strip()]
        if lines:
            title = lines[0][:120]
        if req.custom_source:
            domain = IngestionService.normalize_domain(req.custom_source)

    if not raw_text or len(raw_text) < 10:
        raise HTTPException(status_code=400, detail="Input content is too short to analyze.")

    # Rule-based extraction remains the safe default. A configured LLM may
    # override only the structured classification fields; failures are explicit.
    extracted = ExtractorService.analyze_full_text(raw_text, domain=domain)
    inference_provider = "rule_based"
    inference_model = None
    inference_disclosure = "Rule-based prototype extraction; not an LLM result."
    if llm_classifier.enabled:
        try:
            llm_result = await llm_classifier.classify(raw_text)
        except LLMInferenceError as exc:
            raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail=str(exc)) from exc
        if not llm_result["cybersecurity_relevant"]:
            raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="The configured model marked this input as not cybersecurity-relevant.")
        extracted["attack_type"] = llm_result["attack_type"]
        extracted["affected_industry"] = llm_result["affected_industry"]
        extracted["location"] = llm_result["location"]
        extracted["significance_score"] = llm_result["event_significance"]
        extracted["attack_type_confidence"] = llm_result["confidence"]
        inference_provider = llm_result["provider"]
        inference_model = llm_result["model"]
        inference_disclosure = "Structured classification produced by the configured OpenAI model; verify model/version and prompt provenance."
    
    # The legacy response field name is retained for frontend compatibility. These
    # are linear feature contributions, not SHAP values.
    feature_attributions = ml_service.explain_prediction(raw_text, extracted["attack_type"])
    ner_locations = ner_service.extract_locations(raw_text)

    # Fetch articles to get source entropy context and counter-narrative recommendations
    all_articles = db_manager.get_all_articles()
    source_entropies = StatsEngine.calculate_source_entropies(all_articles)
    
    # Check if this source exists in historical data
    source_context = None
    for s in source_entropies:
        if s["source"].lower() == source_name.lower() or s["source_domain"].lower() == domain.lower():
            source_context = {
                "source": s["source"],
                "composite_normalized_entropy": s["composite_normalized_entropy"],
                "category": s["category"],
                "top_attack_bias": max(s["attack_distribution"], key=s["attack_distribution"].get)
            }
            break

    # Recommendations for counter-narratives
    recs = EnhancementsService.recommend_balanced_sources(source_name, source_entropies)

    return LiveAnalysisResponse(
        extracted_title=title,
        source_domain=domain,
        detected_source=source_name,
        attack_type=extracted["attack_type"],
        attack_type_confidence=extracted["attack_type_confidence"],
        affected_industry=extracted["affected_industry"],
        location=extracted["location"],
        country=extracted["country"],
        significance_score=extracted["significance_score"],
        cve_ids=extracted["cve_ids"],
        framing=extracted["framing"],
        alarmist_score=extracted["alarmist_score"],
        technical_score=extracted["technical_score"],
        ssti_quadrant=extracted["ssti_quadrant"],
        sentiment_score=extracted["sentiment_score"],
        alarmist_cues=extracted["alarmist_cues"],
        technical_cues=extracted["technical_cues"],
        shap_attributions=feature_attributions,
        source_entropy_context=source_context,
        divergence_flag=f"{extracted['ssti_quadrant']} detected" if extracted["alarmist_score"] > 65 else None,
        counter_narrative_sources=recs["recommended_balanced_outlets"]
        ,inference_provider=inference_provider
        ,inference_model=inference_model
        ,inference_disclosure=inference_disclosure
        ,ner_provider="spacy" if ner_service.status()["available"] else "heuristic"
        ,ner_model=ner_service.status()["model"]
        ,ner_locations=ner_locations
        ,scoring_method="heuristic_rubric"
        ,scoring_disclosure="Significance, sentiment, and framing are heuristic prototype outputs, not validated model predictions."
    )

@router.get("/articles", response_model=List[ArticleItem])
async def list_articles(
    source: Optional[str] = None,
    attack_type: Optional[str] = None,
    quarter: Optional[str] = None,
    limit: int = Query(default=100, le=500)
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
    NEW FEATURE: Dynamic Multilingual Bias & Framing Pipeline.
    Accepts non-English / regional news text or URLs (Chinese, Russian, Spanish, German, Hindi/Telugu).
    Detects language, translates to English, and scores framing divergence against Western baseline.
    """
    raw_text = req.text_or_url.strip()
    if raw_text.startswith("http://") or raw_text.startswith("https://"):
        try:
            fetch_res = await IngestionService.fetch_url_content(raw_text)
        except UnsafeURLError as exc:
            raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(exc)) from exc
        except IngestionError as exc:
            raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail=str(exc)) from exc
        raw_text = f"{fetch_res['title']}\n{fetch_res['body']}"

    # Detect language
    lang_info = IngestionService.detect_and_normalize_language(raw_text)
    src_lang = req.expected_language or lang_info["lang"]

    # Translate
    translated = IngestionService.translate_to_english_free(raw_text, src_lang)

    # Extract attributes & framing on translated content
    domain = "regional-source.org"
    extracted = ExtractorService.analyze_full_text(translated, domain=domain)

    gap = None
    framing_expl = (
        "No validated cross-regional baseline is configured. This prototype output "
        "must not be interpreted as a measured regional framing gap."
    )

    return MultilingualAnalysisResponse(
        detected_language=src_lang,
        language_name=lang_info["name"],
        confidence=lang_info["confidence"],
        original_text_snippet=raw_text[:300] + "..." if len(raw_text) > 300 else raw_text,
        translated_english_text=translated[:600] + "..." if len(translated) > 600 else translated,
        extracted_attack_type=extracted["attack_type"],
        affected_industry=extracted["affected_industry"],
        location=extracted["location"],
        significance_score=extracted["significance_score"],
        regional_framing=extracted["framing"],
        regional_alarmist_score=extracted["alarmist_score"],
        regional_technical_score=extracted["technical_score"],
        western_baseline_gap_score=gap,
        framing_discrepancy_explanation=framing_expl,
        cve_ids=extracted["cve_ids"]
    )

@router.post("/rewrite", response_model=NeutralRewriteResponse)
async def rewrite_neutral_summary(req: NeutralRewriteRequest):
    """
    NEW FEATURE: Neutral / Fact-Focused Rewrite & De-Biasing Assistant.
    Strips hype words and emotional adjectives, producing an objective, CVE-anchored technical brief.
    """
    return EnhancementsService.generate_neutral_rewrite(
        headline=req.headline,
        content=req.content,
        source_domain=req.source_domain or "input-article.com"
    )

