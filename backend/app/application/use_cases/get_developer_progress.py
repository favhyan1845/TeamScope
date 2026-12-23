from app.domain.models.kpi import KpiSnapshot
from app.domain.ports.repositories import KpiRepository


class GetDeveloperProgressUseCase:
    def __init__(self, kpi_repository: KpiRepository) -> None:
        self._kpi_repository = kpi_repository

    async def execute(self, developer_id: str) -> list[KpiSnapshot]:
        raise NotImplementedError("Scheduled for Phase 5: KPIs.")
