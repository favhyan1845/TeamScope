from typing import Any

from app.domain.exceptions import DeveloperNotFoundError, ProjectNotFoundError
from app.domain.ports.repositories import (
    DeveloperRepository,
    KpiRepository,
    ProjectRepository,
)
from app.domain.services.kpi_service import KpiService


class GetDeveloperProgressUseCase:
    def __init__(
        self,
        developer_repository: DeveloperRepository,
        kpi_repository: KpiRepository,
        kpi_service: KpiService,
    ) -> None:
        self._developer_repository = developer_repository
        self._kpi_repository = kpi_repository
        self._kpi_service = kpi_service

    async def execute(self, developer_id: str) -> dict[str, Any]:
        developer = await self._developer_repository.get_by_id(developer_id)
        if developer is None:
            raise DeveloperNotFoundError(
                f"Desarrollador con id '{developer_id}' no encontrado."
            )
        snapshots = self._kpi_service.sort_by_date_desc(
            await self._kpi_repository.get_by_developer(developer_id)
        )
        return {
            "developer": developer,
            "summary": self._kpi_service.summarize(snapshots),
            "snapshots": snapshots,
        }


class GetProjectProgressUseCase:
    def __init__(
        self,
        project_repository: ProjectRepository,
        kpi_repository: KpiRepository,
        kpi_service: KpiService,
    ) -> None:
        self._project_repository = project_repository
        self._kpi_repository = kpi_repository
        self._kpi_service = kpi_service

    async def execute(self, project_id: str) -> dict[str, Any]:
        project = await self._project_repository.get_by_id(project_id)
        if project is None:
            raise ProjectNotFoundError(f"Proyecto con id '{project_id}' no encontrado.")
        snapshots = self._kpi_service.sort_by_date_desc(
            await self._kpi_repository.get_by_project(project_id)
        )
        return {
            "project": project,
            "summary": self._kpi_service.summarize(snapshots),
            "snapshots": snapshots,
        }


class GetDashboardSummaryUseCase:
    def __init__(
        self,
        developer_repository: DeveloperRepository,
        project_repository: ProjectRepository,
        kpi_repository: KpiRepository,
        kpi_service: KpiService,
    ) -> None:
        self._developer_repository = developer_repository
        self._project_repository = project_repository
        self._kpi_repository = kpi_repository
        self._kpi_service = kpi_service

    async def execute(self) -> dict[str, Any]:
        developers = await self._developer_repository.list_all(active_only=False)
        projects = await self._project_repository.list_all()
        snapshots = self._kpi_service.sort_by_date_desc(await self._kpi_repository.list_all())
        latest = self._kpi_service.latest_per_pair(snapshots)

        by_dev: dict[str, list] = {}
        by_project: dict[str, list] = {}
        for snap in latest:
            by_dev.setdefault(snap.developer_id, []).append(snap)
            by_project.setdefault(snap.project_id, []).append(snap)

        developer_items = []
        for dev in developers:
            if not dev.id:
                continue
            developer_items.append(
                {
                    "developer_id": dev.id,
                    "name": dev.name,
                    "role": dev.role,
                    "active": dev.active,
                    "summary": self._kpi_service.summarize(by_dev.get(dev.id, [])),
                }
            )
        developer_items.sort(
            key=lambda item: (item["summary"].work_items_completed, item["summary"].commits),
            reverse=True,
        )

        project_items = []
        for proj in projects:
            if not proj.id:
                continue
            project_items.append(
                {
                    "project_id": proj.id,
                    "name": proj.name,
                    "azure_ref": f"{proj.azure_organization}/{proj.azure_project}",
                    "developers_count": len(proj.developer_ids),
                    "summary": self._kpi_service.summarize(by_project.get(proj.id, [])),
                }
            )

        return {
            "total_developers": len(developers),
            "active_developers": sum(1 for d in developers if d.active),
            "total_projects": len(projects),
            "summary": self._kpi_service.summarize(snapshots),
            "developers": developer_items,
            "projects": project_items,
            "last_synced_at": snapshots[0].captured_at if snapshots else None,
        }

