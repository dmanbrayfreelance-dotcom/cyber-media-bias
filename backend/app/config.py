import os
from pathlib import Path
from dotenv import load_dotenv

# Search for .env in current dir, parent dir, or project root
current_dir = Path(__file__).resolve().parent
env_paths = [
    current_dir / ".env",
    current_dir.parent / ".env",
    current_dir.parent.parent / ".env"
]

for p in env_paths:
    if p.exists():
        load_dotenv(p)
        break

class Settings:
    MONGODB_URI: str = os.getenv(
        "MONGODB_URI",
        "mongodb+srv://rakeyr213_db_user:Vu1trmIXfGaP2Ori@cluster0.0ejtvpt.mongodb.net/?retryWrites=true&w=majority"
    )
    DATABASE_NAME: str = os.getenv("DATABASE_NAME", "cyberbiaslens")
    HOST: str = os.getenv("HOST", "0.0.0.0")
    PORT: int = int(os.getenv("PORT", "8000"))
    DEBUG: bool = os.getenv("DEBUG", "True").lower() in ("true", "1")
    CORS_ORIGINS: list = [
        origin.strip()
        for origin in os.getenv("CORS_ORIGINS", "http://localhost:5173,http://localhost:3000,http://127.0.0.1:5173").split(",")
        if origin.strip()
    ]
    DATA_PATH: Path = current_dir.parent.parent / "data" / "processed" / "structured_cyber_events.json"

settings = Settings()
