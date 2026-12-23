from datetime import datetime, timezone
from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock

from bson import ObjectId

from app.domain.models.kpi import KpiSnapshot
from app.infrastructure.persistence.repositories.kpi_repository import MongoKpiRepository


def _make_repo() -> tuple[MongoKpiRepository, MagicMock]:
    collection = MagicMock()
    db = MagicMock()
    db.__getitem__.return_value = collection
    return MongoKpiRepository(db), collection


def _sample_doc(oid: ObjectId) -> dict:
    return {
        "_id": oid,
        "developer_id": "dev-1",
        "project_id": "proj-1",
        "commits": 12,
        "pull_requests": 4,
        "prs_merged": 3,
        "work_items_completed": 5,
        "bugs_closed": 2,
        "code_churn": 180,
        "captured_at": datetime.now(timezone.utc),
    }


async def test_kpi_repo_save_snapshot() -> None:
    repo, collection = _make_repo()
    oid = ObjectId()
    collection.insert_one = AsyncMock(return_value=SimpleNamespace(inserted_id=oid))

    saved = await repo.save_snapshot(KpiSnapshot(developer_id="dev-1", project_id="proj-1", commits=7))
    assert saved.id == str(oid)
    collection.insert_one.assert_awaited_once()


async def test_kpi_repo_queries_sort_by_captured_at_desc() -> None:
    repo, collection = _make_repo()
    oid = ObjectId()
    cursor = MagicMock()
    cursor.sort.return_value = cursor
    cursor.to_list = AsyncMock(return_value=[_sample_doc(oid)])
    collection.find.return_value = cursor

    assert len(await repo.get_by_developer("dev-1")) == 1
    collection.find.assert_called_with({"developer_id": "dev-1"})
    cursor.sort.assert_called_with("captured_at", -1)

    assert len(await repo.get_by_project("proj-1")) == 1
    collection.find.assert_called_with({"project_id": "proj-1"})

    assert len(await repo.list_all()) == 1
    collection.find.assert_called_with({})
