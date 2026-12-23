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
    timestamp: datetime


class PhasePlaceholderResponse(BaseModel):
    detail: str
    phase: str
