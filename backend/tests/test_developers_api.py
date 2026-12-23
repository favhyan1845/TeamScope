from unittest.mock import PropertyMock, patch

from httpx import ASGITransport, AsyncClient

from app.core.config import Settings
from app.core.container import Container
from app.main import create_app
from tests.conftest import InMemoryDeveloperRepository


def _create_test_app():
    return create_app(Settings(mongo_uri="mongodb://localhost:27017", mongo_db_name="test_db"))


async def test_developers_crud_lifecycle(
    developer_repo: InMemoryDeveloperRepository,
) -> None:
    app = _create_test_app()
    transport = ASGITransport(app=app)

    with patch.object(
        Container,
        "developer_repository",
        new_callable=PropertyMock,
        return_value=developer_repo,
    ):
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            # Create
            create_resp = await client.post(
                "/api/developers",
                json={
                    "name": "  Juan Pérez  ",
                    "email": "JUAN@EMPRESA.COM",
                    "azure_devops_id": "user-guid-1",
                    "role": "Backend Developer",
                },
            )
            assert create_resp.status_code == 201
            created = create_resp.json()
            dev_id = created["id"]
            assert created["email"] == "juan@empresa.com"
            assert created["name"] == "Juan Pérez"
            assert created["active"] is True

            # Duplicate email -> 409
            dup_resp = await client.post(
                "/api/developers",
                json={
                    "name": "Otro Dev",
                    "email": "juan@empresa.com",
                    "azure_devops_id": "user-guid-2",
                    "role": "Frontend Developer",
                },
            )
            assert dup_resp.status_code == 409

            # List & filter
            list_resp = await client.get("/api/developers", params={"search": "juan"})
            assert list_resp.status_code == 200
            assert len(list_resp.json()) == 1

            # Get by id
            get_resp = await client.get(f"/api/developers/{dev_id}")
            assert get_resp.status_code == 200
            assert get_resp.json()["azure_devops_id"] == "user-guid-1"

            # Update
            put_resp = await client.put(
                f"/api/developers/{dev_id}",
                json={"role": "Tech Lead"},
            )
            assert put_resp.status_code == 200
            assert put_resp.json()["role"] == "Tech Lead"

            # Soft delete -> 204
            del_resp = await client.delete(f"/api/developers/{dev_id}")
            assert del_resp.status_code == 204

            # Default list excludes inactive
            active_resp = await client.get("/api/developers")
            assert active_resp.status_code == 200
            assert active_resp.json() == []

            # active_only=false includes inactive
            all_resp = await client.get("/api/developers", params={"active_only": "false"})
            assert all_resp.status_code == 200
            assert len(all_resp.json()) == 1
            assert all_resp.json()[0]["active"] is False

            # Missing developer -> 404
            assert (await client.get("/api/developers/missing")).status_code == 404
            assert (await client.delete(f"/api/developers/{dev_id}")).status_code == 404


async def test_create_developer_invalid_email_returns_400(
    developer_repo: InMemoryDeveloperRepository,
) -> None:
    app = _create_test_app()
    transport = ASGITransport(app=app)

    with patch.object(
        Container,
        "developer_repository",
        new_callable=PropertyMock,
        return_value=developer_repo,
    ):
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            resp = await client.post(
                "/api/developers",
                json={
                    "name": "Juan",
                    "email": "correo-invalido",
                    "azure_devops_id": "guid-1",
                    "role": "Backend",
                },
            )
            assert resp.status_code == 400
