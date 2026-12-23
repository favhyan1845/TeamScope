from app.domain.models.kpi import KpiSnapshot, KpiSummary


class KpiService:
    """Pure domain calculations for KPI snapshots and aggregations."""

    def calculate_pr_merge_rate(self, snapshot: KpiSnapshot) -> float:
        if snapshot.pull_requests <= 0:
            return 0.0
        return round(snapshot.prs_merged / snapshot.pull_requests, 4)

    def sort_by_date_desc(self, snapshots: list[KpiSnapshot]) -> list[KpiSnapshot]:
        return sorted(snapshots, key=lambda snap: snap.captured_at, reverse=True)

    def latest_per_pair(self, snapshots: list[KpiSnapshot]) -> list[KpiSnapshot]:
        """Keep only the newest snapshot for each (developer_id, project_id) pair."""
        latest: dict[tuple[str, str], KpiSnapshot] = {}
        for snap in snapshots:
            key = (snap.developer_id, snap.project_id)
            current = latest.get(key)
            if current is None or snap.captured_at >= current.captured_at:
                latest[key] = snap
        return self.sort_by_date_desc(list(latest.values()))

    def summarize(self, snapshots: list[KpiSnapshot]) -> KpiSummary:
        """Aggregate metrics across the latest snapshot per (developer, project) pair."""
        effective = self.latest_per_pair(snapshots)
        commits = sum(s.commits for s in effective)
        pull_requests = sum(s.pull_requests for s in effective)
        prs_merged = sum(s.prs_merged for s in effective)
        work_items_completed = sum(s.work_items_completed for s in effective)
        bugs_closed = sum(s.bugs_closed for s in effective)
        code_churn = sum(s.code_churn for s in effective)
        merge_rate = round(prs_merged / pull_requests, 4) if pull_requests > 0 else 0.0

        return KpiSummary(
            commits=commits,
            pull_requests=pull_requests,
            prs_merged=prs_merged,
            work_items_completed=work_items_completed,
            bugs_closed=bugs_closed,
            code_churn=code_churn,
            pr_merge_rate=merge_rate,
        )

