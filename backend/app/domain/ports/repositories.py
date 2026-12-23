from abc import ABC, abstractmethod
from typing import Any, Optional

from app.domain.models.developer import Developer
from app.domain.models.kpi import KpiSnapshot
from app.domain.models.project import Project


class DeveloperRepository(ABC):
    @abstractmethod
    async def create(self, developer: Developer) -> Developer:
        raise NotImplementedError

    @abstractmethod
    async def get_by_id(self, developer_id: str) -> Optional[Developer]:
        raise NotImplementedError

    @abstractmethod
    async def get_by_email(self, email: str) -> Optional[Developer]:
        raise NotImplementedError

    @abstractmethod
    async def get_by_azure_id(self, azure_devops_id: str) -> Optional[Developer]:
        raise NotImplementedError

    @abstractmethod
    async def list_all(
        self,
        active_only: bool = True,
        role: Optional[str] = None,
        search: Optional[str] = None,
    ) -> list[Developer]:
        raise NotImplementedError

    @abstractmethod
    async def update(self, developer: Developer) -> Optional[Developer]:
        raise NotImplementedError

    @abstractmethod
    async def soft_delete(self, developer_id: str) -> bool:
        raise NotImplementedError


class ProjectRepository(ABC):
    @abstractmethod
    async def create(self, project: Project) -> Project:
        raise NotImplementedError

    @abstractmethod
    async def get_by_id(self, project_id: str) -> Optional[Project]:
        raise NotImplementedError

    @abstractmethod
    async def get_by_azure_ref(
        self,
        azure_organization: str,
        azure_project: str,
    ) -> Optional[Project]:
        raise NotImplementedError

    @abstractmethod
    async def list_all(self, search: Optional[str] = None) -> list[Project]:
        raise NotImplementedError

    @abstractmethod
    async def update(self, project: Project) -> Optional[Project]:
        raise NotImplementedError

    @abstractmethod
    async def delete(self, project_id: str) -> bool:
        raise NotImplementedError


class KpiRepository(ABC):
    @abstractmethod
    async def save_snapshot(self, snapshot: KpiSnapshot) -> KpiSnapshot:
        raise NotImplementedError

    @abstractmethod
    async def get_by_developer(self, developer_id: str) -> list[KpiSnapshot]:
        raise NotImplementedError

    @abstractmethod
    async def get_by_project(self, project_id: str) -> list[KpiSnapshot]:
        raise NotImplementedError


class AzureDevOpsGateway(ABC):
    @abstractmethod
    async def fetch_commits(self, organization: str, project: str) -> list[dict[str, Any]]:
        raise NotImplementedError

    @abstractmethod
    async def fetch_pull_requests(self, organization: str, project: str) -> list[dict[str, Any]]:
        raise NotImplementedError

    @abstractmethod
    async def fetch_work_items(self, organization: str, project: str) -> list[dict[str, Any]]:
        raise NotImplementedError
