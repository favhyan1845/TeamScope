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
        self._developer_service.validate(developer)
        return await self._developer_repository.create(developer)
