from typing import Any, Optional

from bson import ObjectId
from motor.motor_asyncio import AsyncIOMotorDatabase

from app.domain.models.developer import Developer
from app.domain.ports.repositories import DeveloperRepository


class MongoDeveloperRepository(DeveloperRepository):
    COLLECTION = "developers"

    def __init__(self, db: AsyncIOMotorDatabase) -> None:
        self._collection = db[self.COLLECTION]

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
        result = await self._collection.insert_one(doc)
        developer.id = str(result.inserted_id)
        return developer

    async def get_by_id(self, developer_id: str) -> Optional[Developer]:
        if not ObjectId.is_valid(developer_id):
            return None
        doc = await self._collection.find_one({"_id": ObjectId(developer_id)})
        return self._to_entity(doc) if doc else None

    async def list_all(self, active_only: bool = True) -> list[Developer]:
        query: dict[str, Any] = {"active": True} if active_only else {}
        docs = await self._collection.find(query).to_list(length=None)
        return [self._to_entity(doc) for doc in docs]

    async def update(self, developer: Developer) -> Optional[Developer]:
        raise NotImplementedError("Scheduled for Phase 2: CRUD Developers.")

    async def soft_delete(self, developer_id: str) -> bool:
        raise NotImplementedError("Scheduled for Phase 2: CRUD Developers.")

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
