from app.domain.exceptions import DeveloperNotFoundError, ProjectNotFoundError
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
        project = await self._project_repository.get_by_id(project_id)
        if project is None:
            raise ProjectNotFoundError(f"Proyecto con id '{project_id}' no encontrado.")

        developer = await self._developer_repository.get_by_id(developer_id)
        if developer is None:
            raise DeveloperNotFoundError(
                f"Desarrollador con id '{developer_id}' no encontrado."
            )

        self._project_service.assign_developer(project, developer)
        await self._developer_repository.update(developer)
        updated_project = await self._project_repository.update(project)
        if updated_project is None:
            raise ProjectNotFoundError(f"Proyecto con id '{project_id}' no encontrado.")
        return updated_project


class UnassignDeveloperFromProjectUseCase:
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
        project = await self._project_repository.get_by_id(project_id)
        if project is None:
            raise ProjectNotFoundError(f"Proyecto con id '{project_id}' no encontrado.")

        developer = await self._developer_repository.get_by_id(developer_id)
        if developer is None:
            raise DeveloperNotFoundError(
                f"Desarrollador con id '{developer_id}' no encontrado."
            )

        self._project_service.unassign_developer(project, developer)
        await self._developer_repository.update(developer)
        updated_project = await self._project_repository.update(project)
        if updated_project is None:
            raise ProjectNotFoundError(f"Proyecto con id '{project_id}' no encontrado.")
        return updated_project

