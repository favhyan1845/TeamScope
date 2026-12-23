import logging
from typing import Any

from motor.motor_asyncio import AsyncIOMotorDatabase

from app.domain.models.kpi import KpiSnapshot
from app.domain.ports.repositories import KpiRepository

logger = logging.getLogger(__name__)


class MongoKpiRepository(KpiRepository):
    COLLECTION = "kpi_snapshots"

    def __init__(self, db: AsyncIOMotorDatabase) -> None:
        self._collection = db[self.COLLECTION]

    async def ensure_indexes(self) -> None:
        try:
            await self._collection.create_index([("developer_id", 1), ("captured_at", -1)])
            await self._collection.create_index([("project_id", 1), ("captured_at", -1)])
        except Exception as exc:  # pragma: no cover - defensive startup guard
            logger.warning("Could not ensure KPI indexes: %s", exc)

    async def save_snapshot(self, snapshot: KpiSnapshot) -> KpiSnapshot:
        doc = {
            "developer_id": snapshot.developer_id,
            "project_id": snapshot.project_id,
            "commits": snapshot.commits,
            "pull_requests": snapshot.pull_requests,
            "prs_merged": snapshot.prs_merged,
            "work_items_completed": snapshot.work_items_completed,
            "bugs_closed": snapshot.bugs_closed,
            "code_churn": snapshot.code_churn,
            "captured_at": snapshot.captured_at,
        }
        result = await self._collection.insert_one(doc)
        snapshot.id = str(result.inserted_id)
        return snapshot

    async def get_by_developer(self, developer_id: str) -> list[KpiSnapshot]:
        cursor = self._collection.find({"developer_id": developer_id}).sort("captured_at", -1)
        docs = await cursor.to_list(length=None)
        return [self._to_entity(doc) for doc in docs]

    async def get_by_project(self, project_id: str) -> list[KpiSnapshot]:
        cursor = self._collection.find({"project_id": project_id}).sort("captured_at", -1)
        docs = await cursor.to_list(length=None)
        return [self._to_entity(doc) for doc in docs]

    async def list_all(self) -> list[KpiSnapshot]:
        cursor = self._collection.find({}).sort("captured_at", -1)
        docs = await cursor.to_list(length=None)
        return [self._to_entity(doc) for doc in docs]

    @staticmethod
    def _to_entity(doc: dict[str, Any]) -> KpiSnapshot:
        return KpiSnapshot(
            id=str(doc["_id"]),
            developer_id=doc["developer_id"],
            project_id=doc["project_id"],
            commits=int(doc.get("commits", 0)),
            pull_requests=int(doc.get("pull_requests", 0)),
            prs_merged=int(doc.get("prs_merged", 0)),
            work_items_completed=int(doc.get("work_items_completed", 0)),
            bugs_closed=int(doc.get("bugs_closed", 0)),
            code_churn=int(doc.get("code_churn", 0)),
            captured_at=doc["captured_at"],
        )

