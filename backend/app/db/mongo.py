import os
import json
import logging
from typing import List, Dict, Any, Optional
from pymongo import MongoClient
from pymongo.errors import ConnectionFailure, ServerSelectionTimeoutError
from backend.app.config import settings

logger = logging.getLogger("cyberbiaslens.db")

class MongoDatabaseManager:
    def __init__(self):
        self.client: Optional[MongoClient] = None
        self.db = None
        self.connected: bool = False
        self._memory_store: List[Dict[str, Any]] = []
        self._load_memory_store()
        self._init_connection()

    def _load_memory_store(self):
        """Loads seed data from disk as in-memory fallback store."""
        try:
            if settings.DATA_PATH.exists():
                with open(settings.DATA_PATH, "r", encoding="utf-8") as f:
                    self._memory_store = json.load(f)
                logger.info(f"Loaded {len(self._memory_store)} seed records into memory store.")
            else:
                logger.warning(f"Seed data not found at {settings.DATA_PATH}")
        except Exception as e:
            logger.error(f"Error loading local seed data: {e}")
            self._memory_store = []

    def _init_connection(self):
        """Attempts connection to MongoDB Atlas with fast resilient failover."""
        if os.getenv("OFFLINE_MODE") == "1" or not settings.MONGODB_URI:
            self.connected = False
            return

        try:
            self.client = MongoClient(
                settings.MONGODB_URI,
                serverSelectionTimeoutMS=5000,
                connectTimeoutMS=5000,
                socketTimeoutMS=5000,
                tlsAllowInvalidCertificates=True
            )
            self.client.admin.command('ping')
            self.db = self.client[settings.DATABASE_NAME]
            self.connected = True
            logger.info("Successfully connected to MongoDB Atlas!")
            self._seed_database_if_empty()
        except (ConnectionFailure, ServerSelectionTimeoutError, Exception) as e:
            self.connected = False
            logger.warning(f"Operating in resilient In-Memory Seed mode ({e}).")

    def _seed_database_if_empty(self):
        """Seeds MongoDB Atlas collection if empty."""
        try:
            if not self.connected or self.db is None:
                return
            collection = self.db["articles"]
            count = collection.count_documents({})
            if count == 0 and self._memory_store:
                collection.insert_many(self._memory_store)
                logger.info(f"Seeded {len(self._memory_store)} documents into MongoDB Atlas 'articles' collection.")
            else:
                logger.info(f"MongoDB Atlas already contains {count} documents.")
        except Exception as e:
            logger.error(f"Failed to seed MongoDB Atlas: {e}")

    def get_all_articles(self) -> List[Dict[str, Any]]:
        """Retrieves all articles from MongoDB Atlas or fallback memory store."""
        if self.connected and self.db is not None:
            try:
                docs = list(self.db["articles"].find({}, {"_id": 0}))
                if docs:
                    return docs
            except Exception as e:
                logger.warning(f"Error fetching from MongoDB Atlas ({e}), falling back to memory store.")
        return list(self._memory_store)

    def insert_article(self, article: Dict[str, Any]) -> Dict[str, Any]:
        """Inserts an article into MongoDB Atlas and in-memory store."""
        self._memory_store.insert(0, article)
        if self.connected and self.db is not None:
            try:
                doc = dict(article)
                self.db["articles"].insert_one(doc)
            except Exception as e:
                logger.error(f"Failed to insert article into Atlas: {e}")
        return article

    def get_article_by_id(self, article_id: str) -> Optional[Dict[str, Any]]:
        for art in self._memory_store:
            if art.get("id") == article_id:
                return art
        if self.connected and self.db is not None:
            try:
                return self.db["articles"].find_one({"id": article_id}, {"_id": 0})
            except Exception:
                pass
        return None

db_manager = MongoDatabaseManager()
