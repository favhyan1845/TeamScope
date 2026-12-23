from unittest.mock import PropertyMock, patch

from httpx import ASGITransport, AsyncClient

from app.core.config import Settings
from app.core.container import Container
from app.main import create_app
from tests.conftest import InMemoryDeveloperRepository, InMemoryProjectRepository


def _create_test_app():
    return create_app(Settings(mongo_uri="mongodb://localhost:27017", mongo_db_name="test_db"))


async def test_projects_crud_and_team_assignment_lifecycle(
    project_repo: InMemoryProjectRepository,
    developer_repo: InMemoryDeveloperRepository,
) -> None:
    app = _create_test_app()
    transport = ASGITransport(app=app)

    with (
        patch.object(
            Container,
            "project_repository",
            new_callable=PropertyMock,
            return_value=project_repo,
        ),
        patch.object(
            Container,
            "developer_repository",
            new_callable=PropertyMock,
            return_value=developer_repo,
        ),
    ):
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            # Create developer to assign
            dev_resp = await client.post(
                "/api/developers",
                json={
                    "name": "Ana García",
                    "email": "ana@empresa.com",
                    "azure_devops_id": "guid-ana",
                    "role": "Fullstack Developer",
                },
            )
            assert dev_resp.status_code == 201
            dev_id = dev_resp.json()["id"]

            # Create project
            create_resp = await client.post(
                "/api/projects",
                json={
                    "name": "  Sistema de Ventas  ",
                    "azure_project": "MiProyectoAzure",
                    "azure_organization": "mi-org",
                    "description": "Plataforma comercial",
                },
            )
            assert create_resp.status_code == 201
            project = create_resp.json()
            project_id = project["id"]
            assert project["name"] == "Sistema de Ventas"
            assert project["developer_ids"] == []

            # Duplicate Azure reference -> 409
            dup_resp = await client.post(
                "/api/projects",
                json={
                    "name": "Duplicado",
                    "azure_project": "MiProyectoAzure",
                    "azure_organization": "mi-org",
                },
            )
            assert dup_resp.status_code == 409

            # List with search
            list_resp = await client.get("/api/projects", params={"search": "ventas"})
            assert list_resp.status_code == 200
            assert len(list_resp.json()) == 1

            # Get & Update
            get_resp = await client.get(f"/api/projects/{project_id}")
            assert get_resp.status_code == 200
            put_resp = await client.put(
                f"/api/projects/{project_id}",
                json={"description": "Descripción actualizada"},
            )
            assert put_resp.status_code == 200
            assert put_resp.json()["description"] == "Descripción actualizada"

            # Assign developer
            assign_resp = await client.post(
                f"/api/projects/{project_id}/developers/{dev_id}"
            )
            assert assign_resp.status_code == 200
            assert assign_resp.json()["developer_ids"] == [dev_id]

            dev_check = await client.get(f"/api/developers/{dev_id}")
            assert dev_check.json()["project_ids"] == [project_id]

            # Unassign developer
            unassign_resp = await client.delete(
                f"/api/projects/{project_id}/developers/{dev_id}"
            )
            assert unassign_resp.status_code == 200
            assert unassign_resp.json()["developer_ids"] == []

            # Re-assign and delete project -> cascades developer cleanup
            await client.post(f"/api/projects/{project_id}/developers/{dev_id}")
            del_resp = await client.delete(f"/api/projects/{project_id}")
            assert del_resp.status_code == 204
            assert (await client.get(f"/api/developers/{dev_id}")).json()["project_ids"] == []

            # Missing -> 404
            assert (await client.get(f"/api/projects/{project_id}")).status_code == 404
            assert (
                await client.post(f"/api/projects/{project_id}/developers/{dev_id}")
            ).status_code == 404
