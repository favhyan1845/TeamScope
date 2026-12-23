import logging
from typing import Optional

from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase

logger = logging.getLogger(__name__)


class MongoManager:
    def __init__(self, uri: str, db_name: str, timeout_ms: int = 3000) -> None:
        self._uri = uri
        self._db_name = db_name
        self._timeout_ms = timeout_ms
        self._client: Optional[AsyncIOMotorClient] = None
        self._db: Optional[AsyncIOMotorDatabase] = None

    async def connect(self) -> None:
        if self._client is not None:
            return
        self._client = AsyncIOMotorClient(
            self._uri,
            serverSelectionTimeoutMS=self._timeout_ms,
        )
        self._db = self._client[self._db_name]
        logger.info("MongoDB client initialized for database '%s'", self._db_name)

    async def close(self) -> None:
        if self._client is not None:
            self._client.close()
            self._client = None
            self._db = None
            logger.info("MongoDB connection closed")

    def get_database(self) -> AsyncIOMotorDatabase:
        if self._db is None:
            raise RuntimeError("MongoDB client is not connected.")
        return self._db

    async def ping(self) -> bool:
        if self._client is None:
            return False
        try:
            result = await self._client.admin.command("ping")
            return bool(result.get("ok") == 1)
        except Exception as exc:  # pragma: no cover - defensive connectivity check
            logger.warning("MongoDB ping failed: %s", exc)
            return False
