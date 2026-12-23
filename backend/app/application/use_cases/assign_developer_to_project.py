from app.domain.models.project import Project
from app.domain.ports.repositories import DeveloperRepository, ProjectRepository
from app.domain.services.project_service import ProjectService


class AssignDeveloperToProjectUseCase:
    def __init__(
        self,
        project_repository: ProjectRepository,
        developer_repository: DeveloperRepository,
        project_service: ProjectService,
    ) -> None:
        self._project_repository = project_repository
        self._developer_repository = developer_repository
        self._project_service = project_service

    async def execute(self, project_id: str, developer_id: str) -> Project:
        raise NotImplementedError("Scheduled for Phase 3: CRUD Projects.")
