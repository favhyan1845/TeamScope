import pytest

from app.domain.models.developer import Developer
from app.domain.models.project import Project
from app.domain.services.project_service import ProjectService


def test_normalize_trims_fields() -> None:
    service = ProjectService()
    project = Project(
        name="  Sistema Ventas  ",
        azure_project="  VentasAzure  ",
        azure_organization="  mi-org  ",
        description="  API principal  ",
    )

    service.normalize(project)

    assert project.name == "Sistema Ventas"
    assert project.azure_project == "VentasAzure"
    assert project.azure_organization == "mi-org"
    assert project.description == "API principal"


@pytest.mark.parametrize(
    ("name", "azure_project", "azure_org"),
    [
        ("   ", "Ventas", "mi-org"),
        ("Sistema", "   ", "mi-org"),
        ("Sistema", "Ventas", "   "),
    ],
)
def test_validate_rejects_empty_required_fields(
    name: str,
    azure_project: str,
    azure_org: str,
) -> None:
    service = ProjectService()
    project = Project(name=name, azure_project=azure_project, azure_organization=azure_org)

    with pytest.raises(ValueError):
        service.validate(project)


def test_apply_updates_preserves_identity_and_assignments() -> None:
    service = ProjectService()
    original = Project(
        id="proj-1",
        name="Sistema Ventas",
        azure_project="VentasAzure",
        azure_organization="mi-org",
        description="Old",
        developer_ids=["dev-1"],
    )

    updated = service.apply_updates(original, name="  Ventas v2  ", description="  New  ")

    assert updated.id == "proj-1"
    assert updated.name == "Ventas v2"
    assert updated.description == "New"
    assert updated.developer_ids == ["dev-1"]
    assert original.name == "Sistema Ventas"


def test_assign_and_unassign_developer_rules() -> None:
    service = ProjectService()
    project = Project(
        id="proj-1",
        name="Ventas",
        azure_project="Ventas",
        azure_organization="mi-org",
    )
    active_dev = Developer(
        id="dev-1",
        name="Ana",
        email="ana@empresa.com",
        azure_devops_id="guid-1",
        role="Backend",
        active=True,
    )
    inactive_dev = Developer(
        id="dev-2",
        name="Luis",
        email="luis@empresa.com",
        azure_devops_id="guid-2",
        role="QA",
        active=False,
    )

    # Idempotent assignment
    service.assign_developer(project, active_dev)
    service.assign_developer(project, active_dev)
    assert project.developer_ids == ["dev-1"]
    assert active_dev.project_ids == ["proj-1"]

    # Inactive developer rejected
    with pytest.raises(ValueError):
        service.assign_developer(project, inactive_dev)

    # Unassign cleans both sides
    service.unassign_developer(project, active_dev)
    assert project.developer_ids == []
    assert active_dev.project_ids == []

    # Missing IDs rejected
    with pytest.raises(ValueError):
        service.assign_developer(Project("P", "AP", "AO"), active_dev)
