from app.domain.models.developer import Developer
from app.domain.models.project import Project


class ProjectService:
    """Pure domain rules for Project entities and assignments (expanded in Phase 3)."""

    def assign_developer(self, project: Project, developer: Developer) -> None:
        if project.id is None or developer.id is None:
            raise ValueError("Project and developer must have IDs before assignment.")
        if developer.id not in project.developer_ids:
            project.developer_ids.append(developer.id)
        if project.id not in developer.project_ids:
            developer.project_ids.append(project.id)

    def unassign_developer(self, project: Project, developer: Developer) -> None:
        if developer.id in project.developer_ids:
            project.developer_ids.remove(developer.id)
        if project.id in developer.project_ids:
            developer.project_ids.remove(project.id)
