from datetime import datetime
from typing import Optional

from pydantic import BaseModel

from app.domain.models.kpi import KpiSnapshot, KpiSummary


class SyncRequest(BaseModel):
    project_id: Optional[str] = None


class SyncResponse(BaseModel):
    projects_synced: int
    snapshots_created: int


class KpiSummaryResponse(BaseModel):
    commits: int
    pull_requests: int
    prs_merged: int
    work_items_completed: int
    bugs_closed: int
    code_churn: int
    pr_merge_rate: float

    @classmethod
    def from_entity(cls, summary: KpiSummary) -> "KpiSummaryResponse":
        return cls(
            commits=summary.commits,
            pull_requests=summary.pull_requests,
            prs_merged=summary.prs_merged,
            work_items_completed=summary.work_items_completed,
            bugs_closed=summary.bugs_closed,
            code_churn=summary.code_churn,
            pr_merge_rate=summary.pr_merge_rate,
        )


class KpiSnapshotResponse(BaseModel):
    id: str
    developer_id: str
    project_id: str
    commits: int
    pull_requests: int
    prs_merged: int
    work_items_completed: int
    bugs_closed: int
    code_churn: int
    captured_at: datetime

    @classmethod
    def from_entity(cls, snapshot: KpiSnapshot) -> "KpiSnapshotResponse":
        return cls(
            id=snapshot.id or "",
            developer_id=snapshot.developer_id,
            project_id=snapshot.project_id,
            commits=snapshot.commits,
            pull_requests=snapshot.pull_requests,
            prs_merged=snapshot.prs_merged,
            work_items_completed=snapshot.work_items_completed,
            bugs_closed=snapshot.bugs_closed,
            code_churn=snapshot.code_churn,
            captured_at=snapshot.captured_at,
        )


class DeveloperKpisResponse(BaseModel):
    developer_id: str
    name: str
    role: str
    summary: KpiSummaryResponse
    snapshots: list[KpiSnapshotResponse]


class ProjectKpisResponse(BaseModel):
    project_id: str
    name: str
    azure_ref: str
    summary: KpiSummaryResponse
    snapshots: list[KpiSnapshotResponse]


class DashboardDeveloperItem(BaseModel):
    developer_id: str
    name: str
    role: str
    active: bool
    summary: KpiSummaryResponse


class DashboardProjectItem(BaseModel):
    project_id: str
    name: str
    azure_ref: str
    developers_count: int
    summary: KpiSummaryResponse


class DashboardResponse(BaseModel):
    total_developers: int
    active_developers: int
    total_projects: int
    summary: KpiSummaryResponse
    developers: list[DashboardDeveloperItem]
    projects: list[DashboardProjectItem]
    last_synced_at: Optional[datetime] = None
