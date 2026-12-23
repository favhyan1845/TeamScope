from app.core.config import Settings
from app.domain.services.developer_service import DeveloperService
from app.domain.services.kpi_service import KpiService
from app.domain.services.project_service import ProjectService
from app.infrastructure.azure_devops.azure_client import AzureDevOpsClient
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

    @property
    def developer_repository(self) -> MongoDeveloperRepository:
        return MongoDeveloperRepository(self.mongo.get_database())

    @property
    def project_repository(self) -> MongoProjectRepository:
        return MongoProjectRepository(self.mongo.get_database())

    @property
    def kpi_repository(self) -> MongoKpiRepository:
        return MongoKpiRepository(self.mongo.get_database())
