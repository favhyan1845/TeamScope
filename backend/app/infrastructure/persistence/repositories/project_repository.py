import logging
import re
from typing import Any, Optional

from bson import ObjectId
from motor.motor_asyncio import AsyncIOMotorDatabase
from pymongo import ReturnDocument
from pymongo.errors import DuplicateKeyError

from app.domain.exceptions import ProjectAlreadyExistsError
from app.domain.models.project import Project
from app.domain.ports.repositories import ProjectRepository

logger = logging.getLogger(__name__)


class MongoProjectRepository(ProjectRepository):
    COLLECTION = "projects"

    def __init__(self, db: AsyncIOMotorDatabase) -> None:
        self._collection = db[self.COLLECTION]

    async def ensure_indexes(self) -> None:
        try:
            await self._collection.create_index(
                [("azure_organization", 1), ("azure_project", 1)],
                unique=True,
            )
        except Exception as exc:  # pragma: no cover - defensive startup guard
            logger.warning("Could not ensure project indexes: %s", exc)

    async def create(self, project: Project) -> Project:
        doc = {
            "name": project.name,
            "azure_project": project.azure_project,
            "azure_organization": project.azure_organization,
            "description": project.description,
            "developer_ids": project.developer_ids,
            "created_at": project.created_at,
        }
        try:
            result = await self._collection.insert_one(doc)
        except DuplicateKeyError as exc:
            raise ProjectAlreadyExistsError(
                "Ya existe un proyecto vinculado a la misma organización y proyecto de Azure."
            ) from exc
        project.id = str(result.inserted_id)
        return project

    async def get_by_id(self, project_id: str) -> Optional[Project]:
        if not ObjectId.is_valid(project_id):
            return None
        doc = await self._collection.find_one({"_id": ObjectId(project_id)})
        return self._to_entity(doc) if doc else None

    async def get_by_azure_ref(
        self,
        azure_organization: str,
        azure_project: str,
    ) -> Optional[Project]:
        doc = await self._collection.find_one(
            {
                "azure_organization": azure_organization.strip(),
                "azure_project": azure_project.strip(),
            }
        )
        return self._to_entity(doc) if doc else None

    async def list_all(self, search: Optional[str] = None) -> list[Project]:
        query: dict[str, Any] = {}
        if search:
            pattern = re.escape(search)
            query["$or"] = [
                {"name": {"$regex": pattern, "$options": "i"}},
                {"azure_project": {"$regex": pattern, "$options": "i"}},
                {"azure_organization": {"$regex": pattern, "$options": "i"}},
                {"description": {"$regex": pattern, "$options": "i"}},
            ]

        cursor = self._collection.find(query).sort("created_at", -1)
        docs = await cursor.to_list(length=None)
        return [self._to_entity(doc) for doc in docs]

    async def update(self, project: Project) -> Optional[Project]:
        if not project.id or not ObjectId.is_valid(project.id):
            return None
        update_doc = {
            "name": project.name,
            "azure_project": project.azure_project,
            "azure_organization": project.azure_organization,
            "description": project.description,
            "developer_ids": project.developer_ids,
        }
        try:
            doc = await self._collection.find_one_and_update(
                {"_id": ObjectId(project.id)},
                {"$set": update_doc},
                return_document=ReturnDocument.AFTER,
            )
        except DuplicateKeyError as exc:
            raise ProjectAlreadyExistsError(
                "Ya existe un proyecto vinculado a la misma organización y proyecto de Azure."
            ) from exc
        return self._to_entity(doc) if doc else None

    async def delete(self, project_id: str) -> bool:
        if not ObjectId.is_valid(project_id):
            return False
        result = await self._collection.delete_one({"_id": ObjectId(project_id)})
        return bool(result.deleted_count > 0)

    @staticmethod
    def _to_entity(doc: dict[str, Any]) -> Project:
        return Project(
            id=str(doc["_id"]),
            name=doc["name"],
            azure_project=doc["azure_project"],
            azure_organization=doc["azure_organization"],
            description=doc.get("description", ""),
            developer_ids=list(doc.get("developer_ids", [])),
            created_at=doc["created_at"],
        )

