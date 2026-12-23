from typing import Optional

from app.domain.exceptions import ProjectAlreadyExistsError, ProjectNotFoundError
from app.domain.models.project import Project
from app.domain.ports.repositories import DeveloperRepository, ProjectRepository
from app.domain.services.project_service import ProjectService


class CreateProjectUseCase:
    def __init__(
        self,
        project_repository: ProjectRepository,
        project_service: ProjectService,
    ) -> None:
        self._project_repository = project_repository
        self._project_service = project_service

    async def execute(self, project: Project) -> Project:
        self._project_service.normalize(project)
        self._project_service.validate(project)

        existing = await self._project_repository.get_by_azure_ref(
            project.azure_organization,
            project.azure_project,
        )
        if existing is not None:
            raise ProjectAlreadyExistsError(
                "Ya existe un proyecto vinculado a "
                f"'{project.azure_organization}/{project.azure_project}'."
            )
        return await self._project_repository.create(project)


class ListProjectsUseCase:
    def __init__(self, project_repository: ProjectRepository) -> None:
        self._project_repository = project_repository

    async def execute(self, *, search: Optional[str] = None) -> list[Project]:
        clean_search = search.strip() if search and search.strip() else None
        return await self._project_repository.list_all(search=clean_search)


class GetProjectUseCase:
    def __init__(self, project_repository: ProjectRepository) -> None:
        self._project_repository = project_repository

    async def execute(self, project_id: str) -> Project:
        project = await self._project_repository.get_by_id(project_id)
        if project is None:
            raise ProjectNotFoundError(f"Proyecto con id '{project_id}' no encontrado.")
        return project


class UpdateProjectUseCase:
    def __init__(
        self,
        project_repository: ProjectRepository,
        project_service: ProjectService,
    ) -> None:
        self._project_repository = project_repository
        self._project_service = project_service

    async def execute(
        self,
        project_id: str,
        *,
        name: Optional[str] = None,
        azure_project: Optional[str] = None,
        azure_organization: Optional[str] = None,
        description: Optional[str] = None,
    ) -> Project:
        current = await self._project_repository.get_by_id(project_id)
        if current is None:
            raise ProjectNotFoundError(f"Proyecto con id '{project_id}' no encontrado.")

        updated = self._project_service.apply_updates(
            current,
            name=name,
            azure_project=azure_project,
            azure_organization=azure_organization,
            description=description,
        )

        ref_changed = (
            updated.azure_organization != current.azure_organization
            or updated.azure_project != current.azure_project
        )
        if ref_changed:
            existing = await self._project_repository.get_by_azure_ref(
                updated.azure_organization,
                updated.azure_project,
            )
            if existing is not None and existing.id != current.id:
                raise ProjectAlreadyExistsError(
                    "Ya existe un proyecto vinculado a "
                    f"'{updated.azure_organization}/{updated.azure_project}'."
                )

        saved = await self._project_repository.update(updated)
        if saved is None:
            raise ProjectNotFoundError(f"Proyecto con id '{project_id}' no encontrado.")
        return saved


class DeleteProjectUseCase:
    def __init__(
        self,
        project_repository: ProjectRepository,
        developer_repository: DeveloperRepository,
        project_service: ProjectService,
    ) -> None:
        self._project_repository = project_repository
        self._developer_repository = developer_repository
        self._project_service = project_service

    async def execute(self, project_id: str) -> None:
        project = await self._project_repository.get_by_id(project_id)
        if project is None:
            raise ProjectNotFoundError(f"Proyecto con id '{project_id}' no encontrado.")

        for dev_id in list(project.developer_ids):
            developer = await self._developer_repository.get_by_id(dev_id)
            if developer is not None and project_id in developer.project_ids:
                self._project_service.unassign_developer(project, developer)
                await self._developer_repository.update(developer)

        deleted = await self._project_repository.delete(project_id)
        if not deleted:
            raise ProjectNotFoundError(f"Proyecto con id '{project_id}' no encontrado.")
