from app.application.use_cases.assign_developer_to_project import (
    AssignDeveloperToProjectUseCase,
    UnassignDeveloperFromProjectUseCase,
)
from app.application.use_cases.create_developer import CreateDeveloperUseCase
from app.application.use_cases.developer_use_cases import (
    DeleteDeveloperUseCase,
    GetDeveloperUseCase,
    ListDevelopersUseCase,
    UpdateDeveloperUseCase,
)
from app.application.use_cases.get_developer_progress import (
    GetDashboardSummaryUseCase,
    GetDeveloperProgressUseCase,
    GetProjectProgressUseCase,
)
from app.application.use_cases.project_use_cases import (
    CreateProjectUseCase,
    DeleteProjectUseCase,
    GetProjectUseCase,
    ListProjectsUseCase,
    UpdateProjectUseCase,
)
from app.application.use_cases.sync_azure_metrics import SyncAzureMetricsUseCase
from app.core.config import Settings
from app.domain.services.developer_service import DeveloperService
from app.domain.services.kpi_service import KpiService
from app.domain.services.project_service import ProjectService
from app.infrastructure.azure_devops.azure_client import AzureDevOpsClient
from app.infrastructure.azure_devops.kpi_extractor import KpiExtractor
from app.infrastructure.persistence.mongo_client import MongoManager
from app.infrastructure.persistence.repositories.developer_repository import (
    MongoDeveloperRepository,
)
from app.infrastructure.persistence.repositories.kpi_repository import MongoKpiRepository
from app.infrastructure.persistence.repositories.project_repository import (
    MongoProjectRepository,
)


class Container:
    """Lightweight dependency injection container for the hexagonal monolith."""

    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self.mongo = MongoManager(
            uri=settings.mongo_uri,
            db_name=settings.mongo_db_name,
        )
        self.azure_client = AzureDevOpsClient(
            organization=settings.azure_devops_org,
            pat=settings.azure_devops_pat,
        )
        self.developer_service = DeveloperService()
        self.project_service = ProjectService()
        self.kpi_service = KpiService()
        self.kpi_extractor = KpiExtractor()

    @property
    def developer_repository(self) -> MongoDeveloperRepository:
        return MongoDeveloperRepository(self.mongo.get_database())

    @property
    def project_repository(self) -> MongoProjectRepository:
        return MongoProjectRepository(self.mongo.get_database())

    @property
    def kpi_repository(self) -> MongoKpiRepository:
        return MongoKpiRepository(self.mongo.get_database())

    @property
    def create_developer_use_case(self) -> CreateDeveloperUseCase:
        return CreateDeveloperUseCase(
            developer_repository=self.developer_repository,
            developer_service=self.developer_service,
        )

    @property
    def list_developers_use_case(self) -> ListDevelopersUseCase:
        return ListDevelopersUseCase(developer_repository=self.developer_repository)

    @property
    def get_developer_use_case(self) -> GetDeveloperUseCase:
        return GetDeveloperUseCase(developer_repository=self.developer_repository)

    @property
    def update_developer_use_case(self) -> UpdateDeveloperUseCase:
        return UpdateDeveloperUseCase(
            developer_repository=self.developer_repository,
            developer_service=self.developer_service,
        )

    @property
    def delete_developer_use_case(self) -> DeleteDeveloperUseCase:
        return DeleteDeveloperUseCase(developer_repository=self.developer_repository)

    @property
    def create_project_use_case(self) -> CreateProjectUseCase:
        return CreateProjectUseCase(
            project_repository=self.project_repository,
            project_service=self.project_service,
        )

    @property
    def list_projects_use_case(self) -> ListProjectsUseCase:
        return ListProjectsUseCase(project_repository=self.project_repository)

    @property
    def get_project_use_case(self) -> GetProjectUseCase:
        return GetProjectUseCase(project_repository=self.project_repository)

    @property
    def update_project_use_case(self) -> UpdateProjectUseCase:
        return UpdateProjectUseCase(
            project_repository=self.project_repository,
            project_service=self.project_service,
        )

    @property
    def delete_project_use_case(self) -> DeleteProjectUseCase:
        return DeleteProjectUseCase(
            project_repository=self.project_repository,
            developer_repository=self.developer_repository,
            project_service=self.project_service,
        )

    @property
    def assign_developer_to_project_use_case(self) -> AssignDeveloperToProjectUseCase:
        return AssignDeveloperToProjectUseCase(
            project_repository=self.project_repository,
            developer_repository=self.developer_repository,
            project_service=self.project_service,
        )

    @property
    def unassign_developer_from_project_use_case(
        self,
    ) -> UnassignDeveloperFromProjectUseCase:
        return UnassignDeveloperFromProjectUseCase(
            project_repository=self.project_repository,
            developer_repository=self.developer_repository,
            project_service=self.project_service,
        )

    @property
    def sync_azure_metrics_use_case(self) -> SyncAzureMetricsUseCase:
        return SyncAzureMetricsUseCase(
            azure_gateway=self.azure_client,
            project_repository=self.project_repository,
            developer_repository=self.developer_repository,
            kpi_repository=self.kpi_repository,
            kpi_extractor=self.kpi_extractor,
        )

    @property
    def get_developer_progress_use_case(self) -> GetDeveloperProgressUseCase:
        return GetDeveloperProgressUseCase(
            developer_repository=self.developer_repository,
            kpi_repository=self.kpi_repository,
            kpi_service=self.kpi_service,
        )

    @property
    def get_project_progress_use_case(self) -> GetProjectProgressUseCase:
        return GetProjectProgressUseCase(
            project_repository=self.project_repository,
            kpi_repository=self.kpi_repository,
            kpi_service=self.kpi_service,
        )

    @property
    def get_dashboard_summary_use_case(self) -> GetDashboardSummaryUseCase:
        return GetDashboardSummaryUseCase(
            developer_repository=self.developer_repository,
            project_repository=self.project_repository,
            kpi_repository=self.kpi_repository,
            kpi_service=self.kpi_service,
        )
