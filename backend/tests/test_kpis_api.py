from unittest.mock import AsyncMock, PropertyMock, patch

from httpx import ASGITransport, AsyncClient

from app.core.config import Settings
from app.core.container import Container
from app.domain.exceptions import AzureDevOpsError
from app.main import create_app
from tests.conftest import (
    FakeAzureDevOpsGateway,
    InMemoryDeveloperRepository,
    InMemoryKpiRepository,
    InMemoryProjectRepository,
)


def _create_test_app(gateway: FakeAzureDevOpsGateway | None = None):
    app = create_app(Settings(mongo_uri="mongodb://localhost:27017", mongo_db_name="test_db"))
    if gateway is not None:
        app.state.container.azure_client = gateway
    return app


async def test_kpis_sync_and_query_endpoints(
    developer_repo: InMemoryDeveloperRepository,
    project_repo: InMemoryProjectRepository,
    kpi_repo: InMemoryKpiRepository,
) -> None:
    gateway = FakeAzureDevOpsGateway(
        commits=[{"author": {"email": "ana@empresa.com"}, "changeCounts": {"Add": 12, "Edit": 3}}],
        pull_requests=[
            {"createdBy": {"id": "guid-ana"}, "status": "completed"},
            {"createdBy": {"id": "guid-ana"}, "status": "active"},
        ],
        work_items=[
            {
                "fields": {
                    "System.WorkItemType": "Bug",
                    "System.State": "Closed",
                    "System.AssignedTo": {"id": "guid-ana"},
                }
            }
        ],
    )
    app = _create_test_app(gateway)
    transport = ASGITransport(app=app)

    with (
        patch.object(Container, "developer_repository", new_callable=PropertyMock, return_value=developer_repo),
        patch.object(Container, "project_repository", new_callable=PropertyMock, return_value=project_repo),
        patch.object(Container, "kpi_repository", new_callable=PropertyMock, return_value=kpi_repo),
    ):
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            dev = (
                await client.post(
                    "/api/developers",
                    json={
                        "name": "Ana López",
                        "email": "ana@empresa.com",
                        "azure_devops_id": "guid-ana",
                        "role": "Backend",
                    },
                )
            ).json()
            proj = (
                await client.post(
                    "/api/projects",
                    json={
                        "name": "Sistema Ventas",
                        "azure_project": "Ventas",
                        "azure_organization": "mi-org",
                    },
                )
            ).json()
            await client.post(f"/api/projects/{proj['id']}/developers/{dev['id']}")

            sync_resp = await client.post("/api/kpis/sync", json={"project_id": proj["id"]})
            assert sync_resp.status_code == 200
            assert sync_resp.json() == {"projects_synced": 1, "snapshots_created": 1}

            dev_kpis = await client.get(f"/api/kpis/developers/{dev['id']}")
            assert dev_kpis.status_code == 200
            assert dev_kpis.json()["summary"]["code_churn"] == 15
            assert dev_kpis.json()["summary"]["pr_merge_rate"] == 0.5

            proj_kpis = await client.get(f"/api/kpis/projects/{proj['id']}")
            assert proj_kpis.status_code == 200
            assert proj_kpis.json()["summary"]["bugs_closed"] == 1

            dash = await client.get("/api/kpis/dashboard")
            assert dash.status_code == 200
            assert dash.json()["total_developers"] == 1
            assert dash.json()["total_projects"] == 1
            assert dash.json()["summary"]["commits"] == 1

            assert (await client.get("/api/kpis/developers/missing")).status_code == 404
            assert (await client.get("/api/kpis/projects/missing")).status_code == 404
            assert (await client.post("/api/kpis/sync", json={"project_id": "missing"})).status_code == 404


async def test_sync_azure_error_returns_502(
    developer_repo: InMemoryDeveloperRepository,
    project_repo: InMemoryProjectRepository,
    kpi_repo: InMemoryKpiRepository,
) -> None:
    gateway = FakeAzureDevOpsGateway()
    gateway.fetch_commits = AsyncMock(side_effect=AzureDevOpsError("HTTP 401"))
    app = _create_test_app(gateway)
    transport = ASGITransport(app=app)

    with (
        patch.object(Container, "developer_repository", new_callable=PropertyMock, return_value=developer_repo),
        patch.object(Container, "project_repository", new_callable=PropertyMock, return_value=project_repo),
        patch.object(Container, "kpi_repository", new_callable=PropertyMock, return_value=kpi_repo),
    ):
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            dev = (
                await client.post(
                    "/api/developers",
                    json={"name": "Ana", "email": "ana@e.com", "azure_devops_id": "g1", "role": "Dev"},
                )
            ).json()
            proj = (
                await client.post(
                    "/api/projects",
                    json={"name": "P", "azure_project": "AP", "azure_organization": "AO"},
                )
            ).json()
            await client.post(f"/api/projects/{proj['id']}/developers/{dev['id']}")

            resp = await client.post("/api/kpis/sync")
            assert resp.status_code == 502
