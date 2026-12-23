from typing import Any

from app.domain.models.kpi import KpiSnapshot


class KpiExtractor:
    """Maps raw Azure DevOps payloads into domain KpiSnapshot objects (Phase 4)."""

    def extract_snapshot(
        self,
        developer_id: str,
        project_id: str,
        commits: list[dict[str, Any]],
        pull_requests: list[dict[str, Any]],
        work_items: list[dict[str, Any]],
    ) -> KpiSnapshot:
        raise NotImplementedError("Scheduled for Phase 4: Azure DevOps integration.")
