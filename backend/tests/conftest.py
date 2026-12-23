from copy import deepcopy
from typing import Any, Optional

import pytest

from app.domain.models.developer import Developer
from app.domain.models.kpi import KpiSnapshot
from app.domain.models.project import Project
from app.domain.ports.repositories import (
    AzureDevOpsGateway,
    DeveloperRepository,
    KpiRepository,
    ProjectRepository,
)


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


class InMemoryProjectRepository(ProjectRepository):
    """In-memory implementation of ProjectRepository for isolated unit tests."""

    def __init__(self) -> None:
        self._items: dict[str, Project] = {}
        self._seq = 1

    async def create(self, project: Project) -> Project:
        project_id = f"proj-{self._seq}"
        self._seq += 1
        stored = deepcopy(project)
        stored.id = project_id
        self._items[project_id] = stored
        return deepcopy(stored)

    async def get_by_id(self, project_id: str) -> Optional[Project]:
        item = self._items.get(project_id)
        return deepcopy(item) if item else None

    async def get_by_azure_ref(
        self,
        azure_organization: str,
        azure_project: str,
    ) -> Optional[Project]:
        org = azure_organization.strip()
        proj = azure_project.strip()
        for item in self._items.values():
            if item.azure_organization == org and item.azure_project == proj:
                return deepcopy(item)
        return None

    async def list_all(self, search: Optional[str] = None) -> list[Project]:
        results: list[Project] = []
        for item in self._items.values():
            if search:
                needle = search.lower()
                haystack = (
                    f"{item.name} {item.azure_project} "
                    f"{item.azure_organization} {item.description}"
                ).lower()
                if needle not in haystack:
                    continue
            results.append(deepcopy(item))
        return results

    async def update(self, project: Project) -> Optional[Project]:
        if not project.id or project.id not in self._items:
            return None
        stored = deepcopy(project)
        self._items[project.id] = stored
        return deepcopy(stored)

    async def delete(self, project_id: str) -> bool:
        return self._items.pop(project_id, None) is not None


class InMemoryKpiRepository(KpiRepository):
    """In-memory implementation of KpiRepository for isolated unit tests."""

    def __init__(self) -> None:
        self._items: list[KpiSnapshot] = []
        self._seq = 1

    async def save_snapshot(self, snapshot: KpiSnapshot) -> KpiSnapshot:
        stored = deepcopy(snapshot)
        stored.id = f"kpi-{self._seq}"
        self._seq += 1
        self._items.append(stored)
        return deepcopy(stored)

    async def get_by_developer(self, developer_id: str) -> list[KpiSnapshot]:
        return [deepcopy(s) for s in self._items if s.developer_id == developer_id]

    async def get_by_project(self, project_id: str) -> list[KpiSnapshot]:
        return [deepcopy(s) for s in self._items if s.project_id == project_id]

    async def list_all(self) -> list[KpiSnapshot]:
        return [deepcopy(s) for s in self._items]


class FakeAzureDevOpsGateway(AzureDevOpsGateway):
    def __init__(
        self,
        commits: Optional[list[dict[str, Any]]] = None,
        pull_requests: Optional[list[dict[str, Any]]] = None,
        work_items: Optional[list[dict[str, Any]]] = None,
    ) -> None:
        self.commits = commits or []
        self.pull_requests = pull_requests or []
        self.work_items = work_items or []
        self.calls: list[tuple[str, str]] = []

    async def fetch_commits(self, organization: str, project: str) -> list[dict[str, Any]]:
        self.calls.append((organization, project))
        return list(self.commits)

    async def fetch_pull_requests(
        self,
        organization: str,
        project: str,
    ) -> list[dict[str, Any]]:
        return list(self.pull_requests)

    async def fetch_work_items(self, organization: str, project: str) -> list[dict[str, Any]]:
        return list(self.work_items)


@pytest.fixture
def developer_repo() -> InMemoryDeveloperRepository:
    return InMemoryDeveloperRepository()


@pytest.fixture
def project_repo() -> InMemoryProjectRepository:
    return InMemoryProjectRepository()


@pytest.fixture
def kpi_repo() -> InMemoryKpiRepository:
    return InMemoryKpiRepository()
