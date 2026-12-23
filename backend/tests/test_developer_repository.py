from datetime import datetime, timezone
from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock

import pytest
from bson import ObjectId
from pymongo.errors import DuplicateKeyError

from app.domain.exceptions import DeveloperAlreadyExistsError
from app.domain.models.developer import Developer
from app.infrastructure.persistence.repositories.developer_repository import (
    MongoDeveloperRepository,
)


def _make_repo() -> tuple[MongoDeveloperRepository, MagicMock]:
    collection = MagicMock()
    db = MagicMock()
    db.__getitem__.return_value = collection
    return MongoDeveloperRepository(db), collection


def _sample_doc(oid: ObjectId, active: bool = True) -> dict:
    return {
        "_id": oid,
        "name": "Juan Pérez",
        "email": "juan@empresa.com",
        "azure_devops_id": "guid-123",
        "role": "Backend Developer",
        "project_ids": ["proj-1"],
        "created_at": datetime.now(timezone.utc),
        "active": active,
    }


async def test_repo_create_sets_id_and_handles_duplicate_key() -> None:
    repo, collection = _make_repo()
    oid = ObjectId()
    collection.insert_one = AsyncMock(return_value=SimpleNamespace(inserted_id=oid))

    dev = Developer("Juan", "juan@empresa.com", "guid-123", "Backend")
    created = await repo.create(dev)
    assert created.id == str(oid)

    collection.insert_one = AsyncMock(side_effect=DuplicateKeyError("dup"))
    with pytest.raises(DeveloperAlreadyExistsError):
        await repo.create(Developer("Juan", "juan@empresa.com", "guid-123", "Backend"))


async def test_repo_get_by_id_handles_invalid_object_id_and_maps_doc() -> None:
    repo, collection = _make_repo()
    assert await repo.get_by_id("not-an-object-id") is None

    oid = ObjectId()
    collection.find_one = AsyncMock(return_value=_sample_doc(oid))
    found = await repo.get_by_id(str(oid))
    assert found is not None
    assert found.id == str(oid)
    assert found.project_ids == ["proj-1"]


async def test_repo_list_all_builds_escaped_filters() -> None:
    repo, collection = _make_repo()
    oid = ObjectId()
    cursor = MagicMock()
    cursor.sort.return_value = cursor
    cursor.to_list = AsyncMock(return_value=[_sample_doc(oid)])
    collection.find.return_value = cursor

    results = await repo.list_all(active_only=True, role="Backend", search="a.b")
    assert len(results) == 1

    query_arg = collection.find.call_args[0][0]
    assert query_arg["active"] is True
    assert query_arg["role"] == {"$regex": "^Backend$", "$options": "i"}
    assert query_arg["$or"][0]["name"]["$regex"] == r"a\.b"


async def test_repo_update_and_soft_delete() -> None:
    repo, collection = _make_repo()
    oid = ObjectId()

    # Invalid IDs return None / False without hitting DB
    assert await repo.update(Developer("A", "a@b.com", "g", "R", id="bad")) is None
    assert await repo.soft_delete("bad") is False

    collection.find_one_and_update = AsyncMock(return_value=_sample_doc(oid))
    updated = await repo.update(
        Developer("Juan Pérez", "juan@empresa.com", "guid-123", "Backend Developer", id=str(oid))
    )
    assert updated is not None
    assert updated.id == str(oid)

    collection.find_one_and_update = AsyncMock(side_effect=DuplicateKeyError("dup"))
    with pytest.raises(DeveloperAlreadyExistsError):
        await repo.update(
            Developer("Juan", "dup@empresa.com", "guid-123", "Backend", id=str(oid))
        )

    collection.update_one = AsyncMock(return_value=SimpleNamespace(matched_count=1))
    assert await repo.soft_delete(str(oid)) is True
    collection.update_one = AsyncMock(return_value=SimpleNamespace(matched_count=0))
    assert await repo.soft_delete(str(oid)) is False
