from typing import Any

from app.domain.ports.repositories import AzureDevOpsGateway


class AzureDevOpsClient(AzureDevOpsGateway):
    """Outbound adapter for Azure DevOps REST API (implemented in Phase 4)."""

    def __init__(self, organization: str, pat: str) -> None:
        self._organization = organization
        self._pat = pat

    @property
    def is_configured(self) -> bool:
        return bool(self._organization and self._pat)

    async def fetch_commits(self, organization: str, project: str) -> list[dict[str, Any]]:
        raise NotImplementedError("Scheduled for Phase 4: Azure DevOps integration.")

    async def fetch_pull_requests(self, organization: str, project: str) -> list[dict[str, Any]]:
        raise NotImplementedError("Scheduled for Phase 4: Azure DevOps integration.")

    async def fetch_work_items(self, organization: str, project: str) -> list[dict[str, Any]]:
        raise NotImplementedError("Scheduled for Phase 4: Azure DevOps integration.")
