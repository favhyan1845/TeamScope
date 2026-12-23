from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field

from app.domain.models.developer import Developer


class DeveloperCreateRequest(BaseModel):
    name: str = Field(..., min_length=1, examples=["Juan Pérez"])
    email: str = Field(..., min_length=3, examples=["juan@empresa.com"])
    azure_devops_id: str = Field(..., min_length=1, examples=["user-guid-de-azure"])
    role: str = Field(..., min_length=1, examples=["Backend Developer"])


class DeveloperUpdateRequest(BaseModel):
    name: Optional[str] = Field(default=None, min_length=1)
    email: Optional[str] = Field(default=None, min_length=3)
    azure_devops_id: Optional[str] = Field(default=None, min_length=1)
    role: Optional[str] = Field(default=None, min_length=1)
    active: Optional[bool] = None


class DeveloperResponse(BaseModel):
    id: str
    name: str
    email: str
    azure_devops_id: str
    role: str
    project_ids: list[str]
    created_at: datetime
    active: bool

    @classmethod
    def from_entity(cls, developer: Developer) -> "DeveloperResponse":
        return cls(
            id=developer.id or "",
            name=developer.name,
            email=developer.email,
            azure_devops_id=developer.azure_devops_id,
            role=developer.role,
            project_ids=list(developer.project_ids),
            created_at=developer.created_at,
            active=developer.active,
        )
