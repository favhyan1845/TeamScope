import pytest

from app.domain.models.developer import Developer
from app.domain.services.developer_service import DeveloperService


def test_normalize_trims_and_lowercases_email() -> None:
    service = DeveloperService()
    dev = Developer(
        name="  Juan Pérez  ",
        email="  JUAN@Empresa.COM  ",
        azure_devops_id="  guid-123  ",
        role="  Backend Developer  ",
    )

    service.normalize(dev)

    assert dev.name == "Juan Pérez"
    assert dev.email == "juan@empresa.com"
    assert dev.azure_devops_id == "guid-123"
    assert dev.role == "Backend Developer"


@pytest.mark.parametrize(
    ("name", "email", "azure_id", "role"),
    [
        ("   ", "juan@empresa.com", "guid-1", "Backend"),
        ("Juan", "sin-arroba", "guid-1", "Backend"),
        ("Juan", "juan@dominio", "guid-1", "Backend"),
        ("Juan", "juan@empresa.com", "   ", "Backend"),
        ("Juan", "juan@empresa.com", "guid-1", "   "),
    ],
)
def test_validate_rejects_invalid_fields(
    name: str,
    email: str,
    azure_id: str,
    role: str,
) -> None:
    service = DeveloperService()
    dev = Developer(name=name, email=email, azure_devops_id=azure_id, role=role)

    with pytest.raises(ValueError):
        service.validate(dev)


def test_apply_updates_partial_and_preserves_identity() -> None:
    service = DeveloperService()
    original = Developer(
        id="dev-1",
        name="Juan Pérez",
        email="juan@empresa.com",
        azure_devops_id="guid-1",
        role="Backend Developer",
        project_ids=["proj-1"],
        active=True,
    )

    updated = service.apply_updates(
        original,
        email="  JUAN.NEW@EMPRESA.COM ",
        role=" Tech Lead ",
        active=False,
    )

    assert updated.id == "dev-1"
    assert updated.name == "Juan Pérez"
    assert updated.email == "juan.new@empresa.com"
    assert updated.azure_devops_id == "guid-1"
    assert updated.role == "Tech Lead"
    assert updated.project_ids == ["proj-1"]
    assert updated.active is False
    # Original entity remains unchanged
    assert original.active is True
    assert original.email == "juan@empresa.com"


def test_apply_updates_validates_updated_fields() -> None:
    service = DeveloperService()
    original = Developer(
        id="dev-1",
        name="Juan Pérez",
        email="juan@empresa.com",
        azure_devops_id="guid-1",
        role="Backend Developer",
    )

    with pytest.raises(ValueError):
        service.apply_updates(original, email="invalido")
