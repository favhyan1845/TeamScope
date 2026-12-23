from datetime import datetime
from typing import Literal

from pydantic import BaseModel


class HealthResponse(BaseModel):
    status: Literal["ok", "degraded"]
    service: str
    environment: str
    database: Literal["connected", "disconnected"]
    database_name: str
    azure_devops_configured: bool
    scheduler_enabled: bool = False
    scheduler_running: bool = False
    sync_interval_hours: int = 6
    timestamp: datetime


class PhasePlaceholderResponse(BaseModel):
    detail: str
    phase: str
