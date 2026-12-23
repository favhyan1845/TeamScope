from app.domain.models.kpi import KpiSnapshot


class KpiService:
    """Pure domain calculations for KPI snapshots (expanded in Phase 5)."""

    def calculate_pr_merge_rate(self, snapshot: KpiSnapshot) -> float:
        if snapshot.pull_requests <= 0:
            return 0.0
        return round(snapshot.prs_merged / snapshot.pull_requests, 4)
