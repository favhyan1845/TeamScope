from copy import deepcopy
from typing import Optional

import pytest

from app.domain.models.developer import Developer
from app.domain.ports.repositories import DeveloperRepository


class InMemoryDeveloperRepository(DeveloperRepository):
    """In-memory implementation of DeveloperRepository for isolated unit tests."""

    def __init__(self) -> None:
        self._items: dict[str, Developer] = {}
        self._seq = 1

    async def create(self, developer: Developer) -> Developer:
        dev_id = f"dev-{self._seq}"
        self._seq += 1
        stored = deepcopy(developer)
        stored.id = dev_id
        self._items[dev_id] = stored
        return deepcopy(stored)

    async def get_by_id(self, developer_id: str) -> Optional[Developer]:
        item = self._items.get(developer_id)
        return deepcopy(item) if item else None

    async def get_by_email(self, email: str) -> Optional[Developer]:
        target = email.strip().lower()
        for item in self._items.values():
            if item.email == target:
                return deepcopy(item)
        return None

    async def get_by_azure_id(self, azure_devops_id: str) -> Optional[Developer]:
        target = azure_devops_id.strip()
        for item in self._items.values():
            if item.azure_devops_id == target:
                return deepcopy(item)
        return None

    async def list_all(
        self,
        active_only: bool = True,
        role: Optional[str] = None,
        search: Optional[str] = None,
    ) -> list[Developer]:
        results: list[Developer] = []
        for item in self._items.values():
            if active_only and not item.active:
                continue
            if role and item.role.lower() != role.lower():
                continue
            if search:
                needle = search.lower()
                haystack = f"{item.name} {item.email} {item.azure_devops_id}".lower()
                if needle not in haystack:
                    continue
            results.append(deepcopy(item))
        return results

    async def update(self, developer: Developer) -> Optional[Developer]:
        if not developer.id or developer.id not in self._items:
            return None
        stored = deepcopy(developer)
        self._items[developer.id] = stored
        return deepcopy(stored)

    async def soft_delete(self, developer_id: str) -> bool:
        item = self._items.get(developer_id)
        if item is None or not item.active:
            return False
        item.active = False
        return True


@pytest.fixture
def developer_repo() -> InMemoryDeveloperRepository:
    return InMemoryDeveloperRepository()
