import re
from typing import Optional

from app.domain.models.developer import Developer

_EMAIL_REGEX = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


class DeveloperService:
    """Pure domain rules for Developer entities."""

    def normalize(self, developer: Developer) -> Developer:
        developer.name = developer.name.strip()
        developer.email = developer.email.strip().lower()
        developer.azure_devops_id = developer.azure_devops_id.strip()
        developer.role = developer.role.strip()
        return developer

    def validate(self, developer: Developer) -> None:
        if not developer.name.strip():
            raise ValueError("El nombre del desarrollador no puede estar vacío.")
        if not _EMAIL_REGEX.match(developer.email.strip()):
            raise ValueError("El correo electrónico del desarrollador no es válido.")
        if not developer.azure_devops_id.strip():
            raise ValueError("El azure_devops_id no puede estar vacío.")
        if not developer.role.strip():
            raise ValueError("El rol del desarrollador no puede estar vacío.")

    def apply_updates(
        self,
        developer: Developer,
        *,
        name: Optional[str] = None,
        email: Optional[str] = None,
        azure_devops_id: Optional[str] = None,
        role: Optional[str] = None,
        active: Optional[bool] = None,
    ) -> Developer:
        updated = Developer(
            id=developer.id,
            name=developer.name if name is None else name,
            email=developer.email if email is None else email,
            azure_devops_id=(
                developer.azure_devops_id if azure_devops_id is None else azure_devops_id
            ),
            role=developer.role if role is None else role,
            project_ids=list(developer.project_ids),
            created_at=developer.created_at,
            active=developer.active if active is None else active,
        )
        self.normalize(updated)
        self.validate(updated)
        return updated

