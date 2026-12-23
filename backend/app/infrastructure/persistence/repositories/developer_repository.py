import logging
import re
from typing import Any, Optional

from bson import ObjectId
from motor.motor_asyncio import AsyncIOMotorDatabase
from pymongo import ReturnDocument
from pymongo.errors import DuplicateKeyError

from app.domain.exceptions import DeveloperAlreadyExistsError
from app.domain.models.developer import Developer
from app.domain.ports.repositories import DeveloperRepository

logger = logging.getLogger(__name__)


class MongoDeveloperRepository(DeveloperRepository):
    COLLECTION = "developers"

    def __init__(self, db: AsyncIOMotorDatabase) -> None:
        self._collection = db[self.COLLECTION]

    async def ensure_indexes(self) -> None:
        try:
            await self._collection.create_index("email", unique=True)
            await self._collection.create_index("azure_devops_id", unique=True)
        except Exception as exc:  # pragma: no cover - defensive startup guard
            logger.warning("Could not ensure developer indexes: %s", exc)

    async def create(self, developer: Developer) -> Developer:
        doc = {
            "name": developer.name,
            "email": developer.email,
            "azure_devops_id": developer.azure_devops_id,
            "role": developer.role,
            "project_ids": developer.project_ids,
            "created_at": developer.created_at,
            "active": developer.active,
        }
        try:
            result = await self._collection.insert_one(doc)
        except DuplicateKeyError as exc:
            raise DeveloperAlreadyExistsError(
                "Ya existe un desarrollador con el mismo email o azure_devops_id."
            ) from exc
        developer.id = str(result.inserted_id)
        return developer

    async def get_by_id(self, developer_id: str) -> Optional[Developer]:
        if not ObjectId.is_valid(developer_id):
            return None
        doc = await self._collection.find_one({"_id": ObjectId(developer_id)})
        return self._to_entity(doc) if doc else None

    async def get_by_email(self, email: str) -> Optional[Developer]:
        doc = await self._collection.find_one({"email": email.strip().lower()})
        return self._to_entity(doc) if doc else None

    async def get_by_azure_id(self, azure_devops_id: str) -> Optional[Developer]:
        doc = await self._collection.find_one({"azure_devops_id": azure_devops_id.strip()})
        return self._to_entity(doc) if doc else None

    async def list_all(
        self,
        active_only: bool = True,
        role: Optional[str] = None,
        search: Optional[str] = None,
    ) -> list[Developer]:
        query: dict[str, Any] = {}
        if active_only:
            query["active"] = True
        if role:
            query["role"] = {"$regex": f"^{re.escape(role)}$", "$options": "i"}
        if search:
            pattern = re.escape(search)
            query["$or"] = [
                {"name": {"$regex": pattern, "$options": "i"}},
                {"email": {"$regex": pattern, "$options": "i"}},
                {"azure_devops_id": {"$regex": pattern, "$options": "i"}},
            ]

        cursor = self._collection.find(query).sort("created_at", -1)
        docs = await cursor.to_list(length=None)
        return [self._to_entity(doc) for doc in docs]

    async def update(self, developer: Developer) -> Optional[Developer]:
        if not developer.id or not ObjectId.is_valid(developer.id):
            return None
        update_doc = {
            "name": developer.name,
            "email": developer.email,
            "azure_devops_id": developer.azure_devops_id,
            "role": developer.role,
            "project_ids": developer.project_ids,
            "active": developer.active,
        }
        try:
            doc = await self._collection.find_one_and_update(
                {"_id": ObjectId(developer.id)},
                {"$set": update_doc},
                return_document=ReturnDocument.AFTER,
            )
        except DuplicateKeyError as exc:
            raise DeveloperAlreadyExistsError(
                "Ya existe un desarrollador con el mismo email o azure_devops_id."
            ) from exc
        return self._to_entity(doc) if doc else None

    async def soft_delete(self, developer_id: str) -> bool:
        if not ObjectId.is_valid(developer_id):
            return False
        result = await self._collection.update_one(
            {"_id": ObjectId(developer_id), "active": True},
            {"$set": {"active": False}},
        )
        return bool(result.matched_count > 0)

    @staticmethod
    def _to_entity(doc: dict[str, Any]) -> Developer:
        return Developer(
            id=str(doc["_id"]),
            name=doc["name"],
            email=doc["email"],
            azure_devops_id=doc["azure_devops_id"],
            role=doc["role"],
            project_ids=list(doc.get("project_ids", [])),
            created_at=doc["created_at"],
            active=bool(doc.get("active", True)),
        )

