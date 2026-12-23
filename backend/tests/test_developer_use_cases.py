import pytest

from app.application.use_cases.create_developer import CreateDeveloperUseCase
from app.application.use_cases.developer_use_cases import (
    DeleteDeveloperUseCase,
    GetDeveloperUseCase,
    ListDevelopersUseCase,
    UpdateDeveloperUseCase,
)
from app.domain.exceptions import DeveloperAlreadyExistsError, DeveloperNotFoundError
from app.domain.models.developer import Developer
from app.domain.services.developer_service import DeveloperService
from tests.conftest import InMemoryDeveloperRepository


def _build_dev(
    name: str = "Juan Pérez",
    email: str = "juan@empresa.com",
    azure_id: str = "guid-1",
    role: str = "Backend Developer",
) -> Developer:
    return Developer(name=name, email=email, azure_devops_id=azure_id, role=role)


async def test_create_developer_normalizes_and_persists(
    developer_repo: InMemoryDeveloperRepository,
) -> None:
    use_case = CreateDeveloperUseCase(developer_repo, DeveloperService())
    created = await use_case.execute(
        _build_dev(name="  Juan Pérez ", email=" JUAN@Empresa.com ", azure_id=" guid-1 ")
    )

    assert created.id is not None
    assert created.name == "Juan Pérez"
    assert created.email == "juan@empresa.com"
    assert created.azure_devops_id == "guid-1"
    assert created.active is True


async def test_create_developer_rejects_duplicate_email(
    developer_repo: InMemoryDeveloperRepository,
) -> None:
    use_case = CreateDeveloperUseCase(developer_repo, DeveloperService())
    await use_case.execute(_build_dev(email="juan@empresa.com", azure_id="guid-1"))

    with pytest.raises(DeveloperAlreadyExistsError):
        await use_case.execute(_build_dev(email="JUAN@empresa.com", azure_id="guid-2"))


async def test_create_developer_rejects_duplicate_azure_id(
    developer_repo: InMemoryDeveloperRepository,
) -> None:
    use_case = CreateDeveloperUseCase(developer_repo, DeveloperService())
    await use_case.execute(_build_dev(email="uno@empresa.com", azure_id="guid-same"))

    with pytest.raises(DeveloperAlreadyExistsError):
        await use_case.execute(_build_dev(email="dos@empresa.com", azure_id="guid-same"))


async def test_list_developers_filters_by_active_role_and_search(
    developer_repo: InMemoryDeveloperRepository,
) -> None:
    create_uc = CreateDeveloperUseCase(developer_repo, DeveloperService())
    list_uc = ListDevelopersUseCase(developer_repo)
    delete_uc = DeleteDeveloperUseCase(developer_repo)

    dev_a = await create_uc.execute(
        _build_dev("Ana López", "ana@empresa.com", "guid-a", "Frontend Developer")
    )
    await create_uc.execute(
        _build_dev("Luis Mora", "luis@empresa.com", "guid-l", "Backend Developer")
    )
    dev_c = await create_uc.execute(
        _build_dev("Carla Ruiz", "carla@empresa.com", "guid-c", "Backend Developer")
    )
    assert dev_c.id is not None
    await delete_uc.execute(dev_c.id)

    active_list = await list_uc.execute()
    assert len(active_list) == 2

    all_list = await list_uc.execute(active_only=False)
    assert len(all_list) == 3

    backend_only = await list_uc.execute(active_only=False, role="Backend Developer")
    assert len(backend_only) == 2

    search_result = await list_uc.execute(search="guid-a")
    assert [d.id for d in search_result] == [dev_a.id]


async def test_get_developer_not_found_raises(
    developer_repo: InMemoryDeveloperRepository,
) -> None:
    get_uc = GetDeveloperUseCase(developer_repo)
    with pytest.raises(DeveloperNotFoundError):
        await get_uc.execute("missing-id")


async def test_update_developer_handles_partial_and_conflicts(
    developer_repo: InMemoryDeveloperRepository,
) -> None:
    service = DeveloperService()
    create_uc = CreateDeveloperUseCase(developer_repo, service)
    update_uc = UpdateDeveloperUseCase(developer_repo, service)

    dev_1 = await create_uc.execute(_build_dev("Dev One", "one@empresa.com", "guid-1", "Backend"))
    dev_2 = await create_uc.execute(_build_dev("Dev Two", "two@empresa.com", "guid-2", "Frontend"))
    assert dev_1.id and dev_2.id

    # Keeping own email/azure_id is allowed
    updated = await update_uc.execute(dev_1.id, email="one@empresa.com", role="Senior Backend")
    assert updated.role == "Senior Backend"

    # Taking another developer's email raises conflict
    with pytest.raises(DeveloperAlreadyExistsError):
        await update_uc.execute(dev_1.id, email="two@empresa.com")

    # Taking another developer's azure_devops_id raises conflict
    with pytest.raises(DeveloperAlreadyExistsError):
        await update_uc.execute(dev_1.id, azure_devops_id="guid-2")

    # Updating missing developer raises not found
    with pytest.raises(DeveloperNotFoundError):
        await update_uc.execute("nonexistent", role="QA")


async def test_delete_developer_soft_deletes_and_rejects_second_delete(
    developer_repo: InMemoryDeveloperRepository,
) -> None:
    create_uc = CreateDeveloperUseCase(developer_repo, DeveloperService())
    get_uc = GetDeveloperUseCase(developer_repo)
    delete_uc = DeleteDeveloperUseCase(developer_repo)

    created = await create_uc.execute(_build_dev())
    assert created.id is not None

    await delete_uc.execute(created.id)
    stored = await get_uc.execute(created.id)
    assert stored.active is False

    with pytest.raises(DeveloperNotFoundError):
        await delete_uc.execute(created.id)
