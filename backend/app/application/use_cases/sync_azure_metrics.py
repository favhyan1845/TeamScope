from datetime import datetime, timezone
from typing import Optional

from app.domain.exceptions import ProjectNotFoundError
from app.domain.models.developer import Developer
from app.domain.models.project import Project
from app.domain.ports.repositories import (
    AzureDevOpsGateway,
    DeveloperRepository,
    KpiMetricsExtractor,
    KpiRepository,
    ProjectRepository,
)


class SyncAzureMetricsUseCase:
    def __init__(
        self,
        azure_gateway: AzureDevOpsGateway,
        project_repository: ProjectRepository,
        developer_repository: DeveloperRepository,
        kpi_repository: KpiRepository,
        kpi_extractor: KpiMetricsExtractor,
    ) -> None:
        self._azure_gateway = azure_gateway
        self._project_repository = project_repository
        self._developer_repository = developer_repository
        self._kpi_repository = kpi_repository
        self._kpi_extractor = kpi_extractor

    async def execute(self, project_id: Optional[str] = None) -> dict[str, int]:
        projects = await self._resolve_projects(project_id)
        timestamp = datetime.now(timezone.utc)
        projects_synced = 0
        snapshots_created = 0

        for project in projects:
            if not project.id:
                continue
            active_devs = await self._load_active_developers(project)
            if not active_devs:
                continue

            commits = await self._azure_gateway.fetch_commits(
                project.azure_organization,
                project.azure_project,
            )
            pull_requests = await self._azure_gateway.fetch_pull_requests(
                project.azure_organization,
                project.azure_project,
            )
            work_items = await self._azure_gateway.fetch_work_items(
                project.azure_organization,
                project.azure_project,
            )

            snapshots = self._kpi_extractor.extract_project_snapshots(
                project_id=project.id,
                developers=active_devs,
                commits=commits,
                pull_requests=pull_requests,
                work_items=work_items,
                captured_at=timestamp,
            )
            for snapshot in snapshots:
                await self._kpi_repository.save_snapshot(snapshot)
                snapshots_created += 1
            projects_synced += 1

        return {
            "projects_synced": projects_synced,
            "snapshots_created": snapshots_created,
        }

    async def _resolve_projects(self, project_id: Optional[str]) -> list[Project]:
        if project_id:
            project = await self._project_repository.get_by_id(project_id)
            if project is None:
                raise ProjectNotFoundError(f"Proyecto con id '{project_id}' no encontrado.")
            return [project]
        return await self._project_repository.list_all()

    async def _load_active_developers(self, project: Project) -> list[Developer]:
        developers: list[Developer] = []
        for dev_id in project.developer_ids:
            dev = await self._developer_repository.get_by_id(dev_id)
            if dev is not None and dev.active:
                developers.append(dev)
        return developers

