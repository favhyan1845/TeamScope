from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Optional


@dataclass
class KpiSnapshot:
    developer_id: str
    project_id: str
    commits: int = 0
    pull_requests: int = 0
    prs_merged: int = 0
    work_items_completed: int = 0
    bugs_closed: int = 0
    code_churn: int = 0
    id: Optional[str] = None
    captured_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))


@dataclass
class KpiSummary:
    commits: int = 0
    pull_requests: int = 0
    prs_merged: int = 0
    work_items_completed: int = 0
    bugs_closed: int = 0
    code_churn: int = 0
    pr_merge_rate: float = 0.0

