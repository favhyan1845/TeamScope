from typing import Optional

from app.domain.exceptions import DeveloperAlreadyExistsError, DeveloperNotFoundError
from app.domain.models.developer import Developer
from app.domain.ports.repositories import DeveloperRepository
from app.domain.services.developer_service import DeveloperService


class ListDevelopersUseCase:
    def __init__(self, developer_repository: DeveloperRepository) -> None:
        self._developer_repository = developer_repository

    async def execute(
        self,
        *,
        active_only: bool = True,
        role: Optional[str] = None,
        search: Optional[str] = None,
    ) -> list[Developer]:
        clean_role = role.strip() if role and role.strip() else None
        clean_search = search.strip() if search and search.strip() else None
        return await self._developer_repository.list_all(
            active_only=active_only,
            role=clean_role,
            search=clean_search,
        )


class GetDeveloperUseCase:
    def __init__(self, developer_repository: DeveloperRepository) -> None:
        self._developer_repository = developer_repository

    async def execute(self, developer_id: str) -> Developer:
        developer = await self._developer_repository.get_by_id(developer_id)
        if developer is None:
            raise DeveloperNotFoundError(
                f"Desarrollador con id '{developer_id}' no encontrado."
            )
        return developer


class UpdateDeveloperUseCase:
    def __init__(
        self,
        developer_repository: DeveloperRepository,
        developer_service: DeveloperService,
    ) -> None:
        self._developer_repository = developer_repository
        self._developer_service = developer_service

    async def execute(
        self,
        developer_id: str,
        *,
        name: Optional[str] = None,
        email: Optional[str] = None,
        azure_devops_id: Optional[str] = None,
        role: Optional[str] = None,
        active: Optional[bool] = None,
    ) -> Developer:
        current = await self._developer_repository.get_by_id(developer_id)
        if current is None:
            raise DeveloperNotFoundError(
                f"Desarrollador con id '{developer_id}' no encontrado."
            )

        updated = self._developer_service.apply_updates(
            current,
            name=name,
            email=email,
            azure_devops_id=azure_devops_id,
            role=role,
            active=active,
        )

        if updated.email != current.email:
            existing_by_email = await self._developer_repository.get_by_email(updated.email)
            if existing_by_email is not None and existing_by_email.id != current.id:
                raise DeveloperAlreadyExistsError(
                    f"Ya existe un desarrollador con el email '{updated.email}'."
                )

        if updated.azure_devops_id != current.azure_devops_id:
            existing_by_azure = await self._developer_repository.get_by_azure_id(
                updated.azure_devops_id
            )
            if existing_by_azure is not None and existing_by_azure.id != current.id:
                raise DeveloperAlreadyExistsError(
                    "Ya existe un desarrollador con el azure_devops_id "
                    f"'{updated.azure_devops_id}'."
                )

        saved = await self._developer_repository.update(updated)
        if saved is None:
            raise DeveloperNotFoundError(
                f"Desarrollador con id '{developer_id}' no encontrado."
            )
        return saved


class DeleteDeveloperUseCase:
    def __init__(self, developer_repository: DeveloperRepository) -> None:
        self._developer_repository = developer_repository

    async def execute(self, developer_id: str) -> None:
        deleted = await self._developer_repository.soft_delete(developer_id)
        if not deleted:
            raise DeveloperNotFoundError(
                f"Desarrollador con id '{developer_id}' no encontrado o ya inactivo."
            )
