from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import logging

from backend.app.config import settings
from backend.app.db.mongo import db_manager
from backend.app.services.ml_classifier import ml_service
from backend.app.routes.analyze import router as analyze_router
from backend.app.routes.analytics import router as analytics_router
from backend.app.routes.recommendations import router as recommendations_router

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(name)s: %(message)s")
logger = logging.getLogger("cyberbiaslens")

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: train ML models and initialize database
    logger.info("Initializing CyberBiasLens Computational Engine...")
    articles = db_manager.get_all_articles()
    if articles:
        logger.info(f"Pre-training baseline and multinomial ML classifiers on {len(articles)} articles...")
        ml_service.train_and_benchmark(articles)
        logger.info("ML Classifiers pre-trained successfully.")
    yield
    # Shutdown
    logger.info("Shutting down CyberBiasLens services.")

app = FastAPI(
    title="CyberBiasLens Pro API",
    description="Computational Platform for Quantifying, Explaining, and Mitigating Media Bias in Cybersecurity Reporting",
    version="2.0.0",
    lifespan=lifespan
)

# CORS setup
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS if settings.CORS_ORIGINS else ["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include Routers
app.include_router(analyze_router, prefix="/api")
app.include_router(analytics_router, prefix="/api")
app.include_router(recommendations_router, prefix="/api")

@app.get("/api/health")
async def health_check():
    return {
        "status": "healthy",
        "database_connected": db_manager.connected,
        "database_mode": "MongoDB Atlas" if db_manager.connected else "Resilient In-Memory Seed Fallback",
        "total_articles": len(db_manager.get_all_articles()),
        "ml_service_ready": ml_service.is_trained
    }
