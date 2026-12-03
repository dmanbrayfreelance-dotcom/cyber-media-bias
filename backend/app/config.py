import os
from pathlib import Path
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


def _as_bool(value: str, default: bool = False) -> bool:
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

settings = Settings()
