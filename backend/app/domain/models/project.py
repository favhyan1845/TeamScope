from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Optional


@dataclass
class Project:
    name: str
    azure_project: str
    azure_organization: str
    description: str = ""
    id: Optional[str] = None
    developer_ids: list[str] = field(default_factory=list)
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
