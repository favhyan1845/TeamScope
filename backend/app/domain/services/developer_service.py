from app.domain.models.developer import Developer


class DeveloperService:
    """Pure domain rules for Developer entities (expanded in Phase 2)."""

    def validate(self, developer: Developer) -> None:
        if not developer.name.strip():
            raise ValueError("Developer name cannot be empty.")
        if "@" not in developer.email:
            raise ValueError("Developer email must be valid.")
        if not developer.azure_devops_id.strip():
            raise ValueError("Developer azure_devops_id cannot be empty.")
