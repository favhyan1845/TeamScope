from datetime import datetime, timezone
from typing import Any, Optional

from app.domain.models.developer import Developer
from app.domain.models.kpi import KpiSnapshot
from app.domain.ports.repositories import KpiMetricsExtractor

_COMPLETED_STATES = {"done", "closed", "resolved", "completed"}


def _matches_identity(
    identity: Any,
    azure_devops_id: Optional[str],
    developer_email: Optional[str],
) -> bool:
    """Matches an Azure DevOps identity object against a developer's GUID or email."""
    if not azure_devops_id and not developer_email:
        return True
    if not isinstance(identity, dict):
        return False

    target_id = azure_devops_id.strip().lower() if azure_devops_id else ""
    target_email = developer_email.strip().lower() if developer_email else ""

    identity_id = str(identity.get("id") or "").strip().lower()
    if target_id and identity_id and identity_id == target_id:
        return True

    for key in ("uniqueName", "email"):
        value = str(identity.get(key) or "").strip().lower()
        if not value:
            continue
        if target_email and value == target_email:
            return True
        if target_id and value == target_id:
            return True

    return False


def _calculate_commit_churn(commit: dict[str, Any]) -> int:
    counts = commit.get("changeCounts")
    if not isinstance(counts, dict):
        return 0
    total = 0
    for key in ("Add", "Edit", "Delete"):
        value = counts.get(key, 0)
        if isinstance(value, (int, float)):
            total += int(value)
    return total


class KpiExtractor(KpiMetricsExtractor):
    """Maps raw Azure DevOps payloads into domain KpiSnapshot objects."""

    def extract_snapshot(
        self,
        developer_id: str,
        project_id: str,
        commits: list[dict[str, Any]],
        pull_requests: list[dict[str, Any]],
        work_items: list[dict[str, Any]],
        *,
        azure_devops_id: Optional[str] = None,
        developer_email: Optional[str] = None,
        captured_at: Optional[datetime] = None,
    ) -> KpiSnapshot:
        matched_commits = [
            commit
            for commit in commits
            if _matches_identity(commit.get("author"), azure_devops_id, developer_email)
        ]
        code_churn = sum(_calculate_commit_churn(commit) for commit in matched_commits)

        matched_prs = [
            pr
            for pr in pull_requests
            if _matches_identity(pr.get("createdBy"), azure_devops_id, developer_email)
        ]
        prs_merged = sum(
            1
            for pr in matched_prs
            if str(pr.get("status") or "").strip().lower() == "completed"
        )

        matched_work_items = [
            item
            for item in work_items
            if _matches_identity(
                (item.get("fields") or {}).get("System.AssignedTo"),
                azure_devops_id,
                developer_email,
            )
        ]
        work_items_completed = 0
        bugs_closed = 0
        for item in matched_work_items:
            fields = item.get("fields") or {}
            state = str(fields.get("System.State") or "").strip().lower()
            item_type = str(fields.get("System.WorkItemType") or "").strip().lower()
            if state in _COMPLETED_STATES:
                work_items_completed += 1
                if item_type == "bug":
                    bugs_closed += 1

        return KpiSnapshot(
            developer_id=developer_id,
            project_id=project_id,
            commits=len(matched_commits),
            pull_requests=len(matched_prs),
            prs_merged=prs_merged,
            work_items_completed=work_items_completed,
            bugs_closed=bugs_closed,
            code_churn=code_churn,
            captured_at=captured_at or datetime.now(timezone.utc),
        )

    def extract_project_snapshots(
        self,
        project_id: str,
        developers: list[Developer],
        commits: list[dict[str, Any]],
        pull_requests: list[dict[str, Any]],
        work_items: list[dict[str, Any]],
        *,
        captured_at: Optional[datetime] = None,
    ) -> list[KpiSnapshot]:
        timestamp = captured_at or datetime.now(timezone.utc)
        snapshots: list[KpiSnapshot] = []
        for dev in developers:
            if not dev.id:
                continue
            snapshots.append(
                self.extract_snapshot(
                    developer_id=dev.id,
                    project_id=project_id,
                    commits=commits,
                    pull_requests=pull_requests,
                    work_items=work_items,
                    azure_devops_id=dev.azure_devops_id,
                    developer_email=dev.email,
                    captured_at=timestamp,
                )
            )
        return snapshots

