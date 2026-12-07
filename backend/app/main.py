import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.app.config import settings
from backend.app.db.mongo import db_manager
from backend.app.routes.analytics import router as analytics_router
from backend.app.routes.analyze import router as analyze_router
from backend.app.routes.recommendations import router as recommendations_router
from backend.app.services.ml_classifier import ml_service
from backend.app.services.reporting_tendency import reporting_tendency_service
from backend.app.services.scoring_service import scoring_service

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(name)s: %(message)s")
logger = logging.getLogger("cyberbiaslens")

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: train ML models and initialize database
    logger.info("Initializing CyberBiasLens Computational Engine...")
    articles = db_manager.get_all_articles()
    if articles:
        logger.info(f"Loading or training baseline and multinomial ML classifiers on {len(articles)} articles...")
        ml_service.load_or_train(articles)
        ml_service.load_or_train_industry(articles)
        scoring_service.load_or_train_significance(articles)
        reporting_tendency_service.load_or_train(articles)
        logger.info("ML Classifiers and significance regression ready.")
    yield
    # Shutdown
    logger.info("Shutting down CyberBiasLens services.")

app = FastAPI(
    title="CyberBiasLens Pro API",
    description="Computational Platform for Quantifying, Explaining, and Mitigating Media Bias in Cybersecurity Reporting",
    version="2.0.0",
    lifespan=lifespan
)

cors_origins = settings.CORS_ORIGINS or ["http://localhost:5173"]
app.add_middleware(
    CORSMiddleware,
    allow_origins=cors_origins,
    allow_credentials=settings.CORS_ALLOW_CREDENTIALS and "*" not in cors_origins,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include Routers
app.include_router(analyze_router, prefix="/api")
app.include_router(analytics_router, prefix="/api")
app.include_router(recommendations_router, prefix="/api")

@app.get("/api/health")
async def health_check():
    articles = db_manager.get_all_articles()
    quarters = sorted({str(q) for a in articles if (q := a.get("quarter")) and q != "Unknown"})
    sources = {a.get("source_domain") for a in articles if a.get("source_domain")}
    provenance = next((a.get("data_provenance") for a in articles if a.get("data_provenance")), "Local JSON corpus")
    return {
        "status": "healthy",
        "database_connected": db_manager.connected,
        "database_mode": "MongoDB Atlas" if db_manager.connected else "Local Processed Corpus",
        "total_articles": len(articles),
        "total_sources": len(sources),
        "quarters": quarters,
        "corpus_provenance": provenance,
        "ml_service_ready": ml_service.is_trained,
    }
