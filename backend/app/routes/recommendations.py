from datetime import datetime, timezone
from typing import Optional

from fastapi import APIRouter, HTTPException, Query, Response, status

from backend.app.config import settings
from backend.app.db.mongo import db_manager
from backend.app.models.schemas import (
    AuditBriefResponse,
    RSSFeedIngestRequest,
    RSSFeedIngestResponse,
)
from backend.app.services.enhancements import EnhancementsService
from backend.app.services.extractor import ExtractorService
from backend.app.services.incident_matcher import incident_matcher
from backend.app.services.ingestion import IngestionError, IngestionService
from backend.app.services.stats_engine import StatsEngine

router = APIRouter(prefix="/recommendations", tags=["Balanced Recommendations & Reports"])

@router.get("/balanced")
async def get_balanced_recommendations(
    source: str = "CNN Tech",
    attack_type: Optional[str] = Query(default=None),
    affected_industry: Optional[str] = Query(default=None),
    query: Optional[str] = Query(default=None),
):
    articles = db_manager.get_all_articles()
    source_entropies = StatsEngine.calculate_source_entropies(articles)
    return EnhancementsService.recommend_balanced_sources(
        analyzed_source=source,
        source_entropies=source_entropies,
        articles=articles,
        attack_type=attack_type,
        affected_industry=affected_industry,
        query_text=query,
    )

@router.get("/incident-matches")
async def get_incident_matches(
    title: Optional[str] = Query(default=None, max_length=500),
    article_id: Optional[str] = Query(default=None, max_length=100),
    publication_date: Optional[str] = Query(default=None, max_length=40),
    attack_type: Optional[str] = Query(default=None, max_length=64),
    affected_industry: Optional[str] = Query(default=None, max_length=64),
    location: Optional[str] = Query(default=None, max_length=64),
    exclude_source: Optional[str] = Query(default=None, max_length=255),
    window_days: int = Query(default=7, ge=1, le=60),
):
    """Alternative sources that reported the same or a closely related incident (genuine corpus only)."""
    articles = db_manager.get_all_articles()
    if article_id:
        ref = next((a for a in articles if str(a.get("id")) == article_id), None)
        if ref is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Article not found.")
        title = ref.get("title")
        publication_date = ref.get("publication_date")
        attack_type, affected_industry, location = ref.get("attack_type"), ref.get("affected_industry"), ref.get("location")
        exclude_source = ref.get("source_domain")
    if not title or len(title.strip()) < 5:
        raise HTTPException(status_code=422, detail="Provide a headline (title) of at least 5 characters or an article_id.")
    return incident_matcher.find_matches(
        articles, title, publication_date, attack_type, affected_industry, location,
        exclude_source=exclude_source, exclude_id=article_id, window_days=window_days,
        source_entropies=StatsEngine.calculate_source_entropies(articles),
    )


@router.get("/audit-brief", response_model=AuditBriefResponse)
async def get_executive_audit_brief():
    """
    NEW FEATURE 7: Returns structured executive audit brief with Markdown content.
    """
    articles = db_manager.get_all_articles()
    source_entropies = StatsEngine.calculate_source_entropies(articles)
    return EnhancementsService.generate_executive_audit_brief(articles, source_entropies)

@router.get("/audit-brief/markdown")
async def export_audit_markdown():
    """
    Downloads executive audit brief as Markdown (.md).
    """
    articles = db_manager.get_all_articles()
    source_entropies = StatsEngine.calculate_source_entropies(articles)
    brief = EnhancementsService.generate_executive_audit_brief(articles, source_entropies)
    filename = f"cyberbiaslens_audit_brief_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md"
    return Response(
        content=brief["markdown_content"],
        media_type="text/markdown",
        headers={"Content-Disposition": f"attachment; filename={filename}"}
    )

@router.get("/export/csv")
async def export_audit_csv():
    articles = db_manager.get_all_articles()
    csv_data = EnhancementsService.generate_csv_report(articles)
    filename = f"cyberbiaslens_audit_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
    return Response(
        content=csv_data,
        media_type="text/csv",
        headers={"Content-Disposition": f"attachment; filename={filename}"}
    )

@router.get("/export/json")
async def export_audit_json():
    articles = db_manager.get_all_articles()
    source_entropies = StatsEngine.calculate_source_entropies(articles)
    blind_spots = EnhancementsService.detect_narrative_blind_spots(articles)

    return {
        "platform": "CyberBiasLens Pro",
        "methodology": "Quantitative Media Bias Assessment Framework",
        "generated_at": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
        "total_articles": len(articles),
        "source_entropy_rankings": source_entropies,
        "narrative_blind_spots": blind_spots,
        "articles_sample": articles[:50]
    }

@router.post("/harvest-rss", response_model=RSSFeedIngestResponse)
async def harvest_rss_threat_feed(req: RSSFeedIngestRequest):
    """
    NEW FEATURE: Live RSS Threat Harvester & Incremental Recalculation.
    Fetches real cybersecurity feeds, extracts attributes/framing, persists new articles,
    and returns refreshed metrics.
    """
    if not settings.ALLOW_DATA_MUTATIONS:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="RSS ingestion is disabled by default.",
        )
    try:
        items = await IngestionService.fetch_rss_feed(req.feed_url, max_items=req.max_items)
    except IngestionError as exc:
        raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail=str(exc)) from exc
    added_count = 0
    import uuid

    for item in items:
        # Check if already present by title
        existing = db_manager.get_all_articles()
        if any(a.get("title") == item["title"] for a in existing):
            continue

        text_to_analyze = f"{item['title']} {item['summary']}"
        extracted = ExtractorService.analyze_full_text(text_to_analyze, domain=item["source_domain"])

        article_doc = {
            "id": f"rss_{uuid.uuid4().hex[:8]}",
            "title": item["title"],
            "source": item["source"],
            "source_domain": item["source_domain"],
            "url": item["url"],
            "publication_date": item.get("publication_date", "2026-11-29"),
            "quarter": "2025-Q4",
            "attack_type": extracted["attack_type"],
            "affected_industry": extracted["affected_industry"],
            "location": extracted["location"],
            "country": extracted["country"],
            "significance_score": extracted["significance_score"],
            "framing": extracted["framing"],
            "alarmist_score": extracted["alarmist_score"],
            "technical_score": extracted["technical_score"],
            "cve_ids": extracted["cve_ids"],
            "summary": item["summary"],
            "sentiment_score": extracted["sentiment_score"],
            "language": "en"
        }
        db_manager.insert_article(article_doc)
        added_count += 1

    updated_articles = db_manager.get_all_articles()
    updated_entropies = StatsEngine.calculate_source_entropies(updated_articles)

    recalculated = {
        "total_articles": len(updated_articles),
        "top_source_entropy": updated_entropies[0]["composite_normalized_entropy"] if updated_entropies else 0.0,
        "active_sources_count": len(updated_entropies)
    }

    return RSSFeedIngestResponse(
        status="success",
        items_fetched=len(items),
        new_articles_added=added_count,
        total_corpus_size=len(updated_articles),
        feed_source=req.feed_url or "https://www.bleepingcomputer.com/feed/",
        recalculated_metrics=recalculated
    )

