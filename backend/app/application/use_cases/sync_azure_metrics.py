from app.domain.ports.repositories import (
    AzureDevOpsGateway,
    DeveloperRepository,
    KpiRepository,
    ProjectRepository,
)
from app.domain.services.kpi_service import KpiService


class SyncAzureMetricsUseCase:
    def __init__(
        self,
        azure_gateway: AzureDevOpsGateway,
        project_repository: ProjectRepository,
        developer_repository: DeveloperRepository,
        kpi_repository: KpiRepository,
        kpi_service: KpiService,
    ) -> None:
        self._azure_gateway = azure_gateway
        self._project_repository = project_repository
        self._developer_repository = developer_repository
        self._kpi_repository = kpi_repository
        self._kpi_service = kpi_service

    async def execute(self) -> dict[str, int]:
        raise NotImplementedError("Scheduled for Phase 4 & 5: Azure DevOps & KPIs.")
