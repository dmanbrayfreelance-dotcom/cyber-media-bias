import os
from pathlib import Path
from typing import Optional

from dotenv import load_dotenv

current_dir = Path(__file__).resolve().parent
PROJECT_ROOT = current_dir.parent.parent
env_paths = [
    current_dir / ".env",
    current_dir.parent / ".env",
    PROJECT_ROOT / ".env",
]

for p in env_paths:
    if p.exists():
        load_dotenv(p)
        break


def _as_bool(value: Optional[str], default: bool = False) -> bool:
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


class Settings:
    # Leave this blank to use the local read-only data fallback. Never add a
    # credential-bearing URI as a source-code default.
    MONGODB_URI: str = os.getenv("MONGODB_URI", "").strip()
    DATABASE_NAME: str = os.getenv("DATABASE_NAME", "cyberbiaslens")
    HOST: str = os.getenv("HOST", "0.0.0.0")
    PORT: int = int(os.getenv("PORT", "8000"))
    DEBUG: bool = _as_bool(os.getenv("DEBUG"), default=False)
    OFFLINE_MODE: bool = _as_bool(os.getenv("OFFLINE_MODE"), default=False)
    ALLOW_DATA_MUTATIONS: bool = _as_bool(os.getenv("ALLOW_DATA_MUTATIONS"), default=False)
    CORS_ALLOW_CREDENTIALS: bool = _as_bool(os.getenv("CORS_ALLOW_CREDENTIALS"), default=False)
    CORS_ORIGINS: list = [
        origin.strip()
        for origin in os.getenv("CORS_ORIGINS", "http://localhost:5173,http://localhost:3000,http://127.0.0.1:5173").split(",")
        if origin.strip()
    ]
    DATA_PATH: Path = Path(os.getenv("DATA_PATH", str(PROJECT_ROOT / "data" / "processed" / "cybernews_normalized_events.json")))
    MODEL_ARTIFACT_DIR: Path = Path(os.getenv("MODEL_ARTIFACT_DIR", str(PROJECT_ROOT / "models")))
    HF_CACHE_DIR: Path = Path(os.getenv("HF_CACHE_DIR", str(PROJECT_ROOT / ".model_cache" / "huggingface")))
    # External translation (MyMemory public API) sends text to a third party: OFF by default.
    ENABLE_EXTERNAL_TRANSLATION: bool = _as_bool(os.getenv("ENABLE_EXTERNAL_TRANSLATION"), default=False)
    # Optional social media integrations (credentials only via environment, never in code).
    REDDIT_CLIENT_ID: str = os.getenv("REDDIT_CLIENT_ID", "").strip()
    REDDIT_CLIENT_SECRET: str = os.getenv("REDDIT_CLIENT_SECRET", "").strip()
    REDDIT_USER_AGENT: str = os.getenv("REDDIT_USER_AGENT", "CyberBiasLens/2.0 (academic project)").strip()
    X_BEARER_TOKEN: str = os.getenv("X_BEARER_TOKEN", "").strip()
    ENABLE_LOCAL_LLM: bool = _as_bool(os.getenv("ENABLE_LOCAL_LLM"), default=True)
    LOCAL_LLM_MODEL: str = os.getenv("LOCAL_LLM_MODEL", "Qwen/Qwen2.5-0.5B-Instruct").strip()
    NER_MODEL: str = os.getenv("NER_MODEL", "Babelscape/wikineural-multilingual-ner").strip()
    SPACY_NER_MODEL: str = os.getenv("SPACY_NER_MODEL", "xx_ent_wiki_sm").strip()
    SENTIMENT_MODEL: str = os.getenv("SENTIMENT_MODEL", "nlptown/bert-base-multilingual-uncased-sentiment").strip()
    EMBEDDING_MODEL: str = os.getenv("EMBEDDING_MODEL", "sentence-transformers/all-MiniLM-L6-v2").strip()

settings = Settings()
