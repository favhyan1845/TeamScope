import pytest

from app.application.use_cases.assign_developer_to_project import (
    AssignDeveloperToProjectUseCase,
    UnassignDeveloperFromProjectUseCase,
)
from app.application.use_cases.create_developer import CreateDeveloperUseCase
from app.application.use_cases.developer_use_cases import DeleteDeveloperUseCase
from app.application.use_cases.project_use_cases import (
    CreateProjectUseCase,
    DeleteProjectUseCase,
    GetProjectUseCase,
    ListProjectsUseCase,
    UpdateProjectUseCase,
)
from app.domain.exceptions import (
    DeveloperNotFoundError,
    ProjectAlreadyExistsError,
    ProjectNotFoundError,
)
from app.domain.models.developer import Developer
from app.domain.models.project import Project
from app.domain.services.developer_service import DeveloperService
from app.domain.services.project_service import ProjectService
from tests.conftest import InMemoryDeveloperRepository, InMemoryProjectRepository


def _build_project(
    name: str = "Sistema Ventas",
    azure_project: str = "VentasAzure",
    azure_org: str = "mi-org",
    description: str = "Core API",
) -> Project:
    return Project(
        name=name,
        azure_project=azure_project,
        azure_organization=azure_org,
        description=description,
    )


async def test_create_project_normalizes_and_rejects_duplicate_azure_ref(
    project_repo: InMemoryProjectRepository,
) -> None:
    use_case = CreateProjectUseCase(project_repo, ProjectService())
    created = await use_case.execute(
        _build_project(name="  Ventas  ", azure_project=" VentasAzure ", azure_org=" mi-org ")
    )

    assert created.id is not None
    assert created.name == "Ventas"
    assert created.azure_project == "VentasAzure"

    with pytest.raises(ProjectAlreadyExistsError):
        await use_case.execute(_build_project(name="Duplicado"))


async def test_list_get_and_update_project(
    project_repo: InMemoryProjectRepository,
) -> None:
    service = ProjectService()
    create_uc = CreateProjectUseCase(project_repo, service)
    list_uc = ListProjectsUseCase(project_repo)
    get_uc = GetProjectUseCase(project_repo)
    update_uc = UpdateProjectUseCase(project_repo, service)

    p1 = await create_uc.execute(_build_project("Ventas", "Ventas", "org-a"))
    p2 = await create_uc.execute(_build_project("Compras", "Compras", "org-b"))
    assert p1.id and p2.id

    assert len(await list_uc.execute()) == 2
    assert [p.id for p in await list_uc.execute(search="compras")] == [p2.id]

    assert (await get_uc.execute(p1.id)).name == "Ventas"
    with pytest.raises(ProjectNotFoundError):
        await get_uc.execute("missing")

    # Self reference unchanged works
    updated = await update_uc.execute(p1.id, description="Actualizado")
    assert updated.description == "Actualizado"

    # Conflict with another project's Azure reference
    with pytest.raises(ProjectAlreadyExistsError):
        await update_uc.execute(p1.id, azure_organization="org-b", azure_project="Compras")


async def test_assign_unassign_and_cascade_delete(
    project_repo: InMemoryProjectRepository,
    developer_repo: InMemoryDeveloperRepository,
) -> None:
    proj_service = ProjectService()
    create_proj = CreateProjectUseCase(project_repo, proj_service)
    delete_proj = DeleteProjectUseCase(project_repo, developer_repo, proj_service)
    assign_uc = AssignDeveloperToProjectUseCase(project_repo, developer_repo, proj_service)
    unassign_uc = UnassignDeveloperFromProjectUseCase(project_repo, developer_repo, proj_service)
    create_dev = CreateDeveloperUseCase(developer_repo, DeveloperService())
    delete_dev = DeleteDeveloperUseCase(developer_repo)

    project = await create_proj.execute(_build_project())
    dev_active = await create_dev.execute(
        Developer("Ana", "ana@empresa.com", "guid-ana", "Backend")
    )
    dev_inactive = await create_dev.execute(
        Developer("Luis", "luis@empresa.com", "guid-luis", "QA")
    )
    assert project.id and dev_active.id and dev_inactive.id

    await delete_dev.execute(dev_inactive.id)

    # Inactive dev rejected
    with pytest.raises(ValueError):
        await assign_uc.execute(project.id, dev_inactive.id)

    # Missing IDs rejected
    with pytest.raises(ProjectNotFoundError):
        await assign_uc.execute("missing", dev_active.id)
    with pytest.raises(DeveloperNotFoundError):
        await assign_uc.execute(project.id, "missing")

    # Assign updates both sides
    assigned = await assign_uc.execute(project.id, dev_active.id)
    assert assigned.developer_ids == [dev_active.id]
    stored_dev = await developer_repo.get_by_id(dev_active.id)
    assert stored_dev is not None and stored_dev.project_ids == [project.id]

    # Unassign cleans both sides
    unassigned = await unassign_uc.execute(project.id, dev_active.id)
    assert unassigned.developer_ids == []
    stored_dev = await developer_repo.get_by_id(dev_active.id)
    assert stored_dev is not None and stored_dev.project_ids == []

    # Re-assign and delete project cascades removal from developer.project_ids
    await assign_uc.execute(project.id, dev_active.id)
    await delete_proj.execute(project.id)
    stored_dev = await developer_repo.get_by_id(dev_active.id)
    assert stored_dev is not None and stored_dev.project_ids == []
    assert await project_repo.get_by_id(project.id) is None
