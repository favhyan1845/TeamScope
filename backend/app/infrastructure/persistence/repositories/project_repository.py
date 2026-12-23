from typing import Any, Optional

from bson import ObjectId
from motor.motor_asyncio import AsyncIOMotorDatabase

from app.domain.models.project import Project
from app.domain.ports.repositories import ProjectRepository


class MongoProjectRepository(ProjectRepository):
    COLLECTION = "projects"

    def __init__(self, db: AsyncIOMotorDatabase) -> None:
        self._collection = db[self.COLLECTION]

    async def create(self, project: Project) -> Project:
        doc = {
            "name": project.name,
            "azure_project": project.azure_project,
            "azure_organization": project.azure_organization,
            "description": project.description,
            "developer_ids": project.developer_ids,
            "created_at": project.created_at,
        }
        result = await self._collection.insert_one(doc)
        project.id = str(result.inserted_id)
        return project

    async def get_by_id(self, project_id: str) -> Optional[Project]:
        if not ObjectId.is_valid(project_id):
            return None
        doc = await self._collection.find_one({"_id": ObjectId(project_id)})
        return self._to_entity(doc) if doc else None

    async def list_all(self) -> list[Project]:
        docs = await self._collection.find({}).to_list(length=None)
        return [self._to_entity(doc) for doc in docs]

    async def update(self, project: Project) -> Optional[Project]:
        raise NotImplementedError("Scheduled for Phase 3: CRUD Projects.")

    async def delete(self, project_id: str) -> bool:
        raise NotImplementedError("Scheduled for Phase 3: CRUD Projects.")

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
