from app.domain.exceptions import DeveloperAlreadyExistsError
from app.domain.models.developer import Developer
from app.domain.ports.repositories import DeveloperRepository
from app.domain.services.developer_service import DeveloperService


class CreateDeveloperUseCase:
    def __init__(
        self,
        developer_repository: DeveloperRepository,
        developer_service: DeveloperService,
    ) -> None:
        self._developer_repository = developer_repository
        self._developer_service = developer_service

    async def execute(self, developer: Developer) -> Developer:
        self._developer_service.normalize(developer)
        self._developer_service.validate(developer)

        existing_by_email = await self._developer_repository.get_by_email(developer.email)
        if existing_by_email is not None:
            raise DeveloperAlreadyExistsError(
                f"Ya existe un desarrollador con el email '{developer.email}'."
            )

        existing_by_azure = await self._developer_repository.get_by_azure_id(
            developer.azure_devops_id
        )
        if existing_by_azure is not None:
            raise DeveloperAlreadyExistsError(
                "Ya existe un desarrollador con el azure_devops_id "
                f"'{developer.azure_devops_id}'."
            )

        return await self._developer_repository.create(developer)

