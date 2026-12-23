from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field

from app.domain.models.project import Project


class ProjectCreateRequest(BaseModel):
    name: str = Field(..., min_length=1, examples=["Sistema de Ventas"])
    azure_project: str = Field(..., min_length=1, examples=["MiProyectoAzure"])
    azure_organization: str = Field(..., min_length=1, examples=["mi-org"])
    description: str = Field(default="", examples=["Backend y frontend de ventas"])


class ProjectUpdateRequest(BaseModel):
    name: Optional[str] = Field(default=None, min_length=1)
    azure_project: Optional[str] = Field(default=None, min_length=1)
    azure_organization: Optional[str] = Field(default=None, min_length=1)
    description: Optional[str] = None


class ProjectResponse(BaseModel):
    id: str
    name: str
    azure_project: str
    azure_organization: str
    description: str
    developer_ids: list[str]
    created_at: datetime

    @classmethod
    def from_entity(cls, project: Project) -> "ProjectResponse":
        return cls(
            id=project.id or "",
            name=project.name,
            azure_project=project.azure_project,
            azure_organization=project.azure_organization,
            description=project.description,
            developer_ids=list(project.developer_ids),
            created_at=project.created_at,
        )
