from datetime import datetime, timezone
from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock

import pytest
from bson import ObjectId
from pymongo.errors import DuplicateKeyError

from app.domain.exceptions import ProjectAlreadyExistsError
from app.domain.models.project import Project
from app.infrastructure.persistence.repositories.project_repository import (
    MongoProjectRepository,
)


def _make_repo() -> tuple[MongoProjectRepository, MagicMock]:
    collection = MagicMock()
    db = MagicMock()
    db.__getitem__.return_value = collection
    return MongoProjectRepository(db), collection


def _sample_doc(oid: ObjectId) -> dict:
    return {
        "_id": oid,
        "name": "Sistema Ventas",
        "azure_project": "VentasAzure",
        "azure_organization": "mi-org",
        "description": "Core API",
        "developer_ids": ["dev-1"],
        "created_at": datetime.now(timezone.utc),
    }


async def test_project_repo_create_and_duplicate_key() -> None:
    repo, collection = _make_repo()
    oid = ObjectId()
    collection.insert_one = AsyncMock(return_value=SimpleNamespace(inserted_id=oid))

    created = await repo.create(Project("Ventas", "VentasAzure", "mi-org"))
    assert created.id == str(oid)

    collection.insert_one = AsyncMock(side_effect=DuplicateKeyError("dup"))
    with pytest.raises(ProjectAlreadyExistsError):
        await repo.create(Project("Ventas", "VentasAzure", "mi-org"))


async def test_project_repo_get_and_azure_ref() -> None:
    repo, collection = _make_repo()
    assert await repo.get_by_id("invalid") is None

    oid = ObjectId()
    collection.find_one = AsyncMock(return_value=_sample_doc(oid))
    found = await repo.get_by_id(str(oid))
    assert found is not None and found.azure_project == "VentasAzure"

    found_ref = await repo.get_by_azure_ref(" mi-org ", " VentasAzure ")
    assert found_ref is not None
    collection.find_one.assert_called_with(
        {"azure_organization": "mi-org", "azure_project": "VentasAzure"}
    )


async def test_project_repo_list_all_escaped_search() -> None:
    repo, collection = _make_repo()
    oid = ObjectId()
    cursor = MagicMock()
    cursor.sort.return_value = cursor
    cursor.to_list = AsyncMock(return_value=[_sample_doc(oid)])
    collection.find.return_value = cursor

    results = await repo.list_all(search="v1.0+")
    assert len(results) == 1
    query = collection.find.call_args[0][0]
    assert query["$or"][0]["name"]["$regex"] == r"v1\.0\+"


async def test_project_repo_update_and_delete() -> None:
    repo, collection = _make_repo()
    oid = ObjectId()

    assert await repo.update(Project("P", "AP", "AO", id="bad")) is None
    assert await repo.delete("bad") is False

    collection.find_one_and_update = AsyncMock(return_value=_sample_doc(oid))
    updated = await repo.update(Project("P", "AP", "AO", id=str(oid)))
    assert updated is not None and updated.id == str(oid)

    collection.find_one_and_update = AsyncMock(side_effect=DuplicateKeyError("dup"))
    with pytest.raises(ProjectAlreadyExistsError):
        await repo.update(Project("P", "AP", "AO", id=str(oid)))

    collection.delete_one = AsyncMock(return_value=SimpleNamespace(deleted_count=1))
    assert await repo.delete(str(oid)) is True
    collection.delete_one = AsyncMock(return_value=SimpleNamespace(deleted_count=0))
    assert await repo.delete(str(oid)) is False
