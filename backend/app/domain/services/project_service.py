from typing import Optional

from app.domain.models.developer import Developer
from app.domain.models.project import Project


class ProjectService:
    """Pure domain rules for Project entities and developer assignments."""

    def normalize(self, project: Project) -> Project:
        project.name = project.name.strip()
        project.azure_project = project.azure_project.strip()
        project.azure_organization = project.azure_organization.strip()
        project.description = project.description.strip()
        return project

    def validate(self, project: Project) -> None:
        if not project.name.strip():
            raise ValueError("El nombre del proyecto no puede estar vacío.")
        if not project.azure_project.strip():
            raise ValueError("El campo azure_project no puede estar vacío.")
        if not project.azure_organization.strip():
            raise ValueError("El campo azure_organization no puede estar vacío.")

    def apply_updates(
        self,
        project: Project,
        *,
        name: Optional[str] = None,
        azure_project: Optional[str] = None,
        azure_organization: Optional[str] = None,
        description: Optional[str] = None,
    ) -> Project:
        updated = Project(
            id=project.id,
            name=project.name if name is None else name,
            azure_project=project.azure_project if azure_project is None else azure_project,
            azure_organization=(
                project.azure_organization if azure_organization is None else azure_organization
            ),
            description=project.description if description is None else description,
            developer_ids=list(project.developer_ids),
            created_at=project.created_at,
        )
        self.normalize(updated)
        self.validate(updated)
        return updated

    def assign_developer(self, project: Project, developer: Developer) -> None:
        if project.id is None or developer.id is None:
            raise ValueError("Project and developer must have IDs before assignment.")
        if not developer.active:
            raise ValueError("No se puede asignar un desarrollador inactivo a un proyecto.")
        if developer.id not in project.developer_ids:
            project.developer_ids.append(developer.id)
        if project.id not in developer.project_ids:
            developer.project_ids.append(project.id)

    def unassign_developer(self, project: Project, developer: Developer) -> None:
        if developer.id in project.developer_ids:
            project.developer_ids.remove(developer.id)
        if project.id in developer.project_ids:
            developer.project_ids.remove(project.id)

