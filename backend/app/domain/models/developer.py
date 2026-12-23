from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Optional


@dataclass
class Developer:
    name: str
    email: str
    azure_devops_id: str
    role: str
    id: Optional[str] = None
    project_ids: list[str] = field(default_factory=list)
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    active: bool = True
