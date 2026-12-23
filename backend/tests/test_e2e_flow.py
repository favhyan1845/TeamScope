from unittest.mock import AsyncMock, PropertyMock, patch

import httpx
from httpx import ASGITransport, AsyncClient

from app.core.config import Settings
from app.core.container import Container
from app.infrastructure.azure_devops.azure_client import AzureDevOpsClient
from app.main import create_app
from tests.conftest import (
    InMemoryDeveloperRepository,
    InMemoryKpiRepository,
    InMemoryProjectRepository,
)


def _azure_transport(state: dict[str, int]) -> httpx.MockTransport:
    def handler(request: httpx.Request) -> httpx.Response:
        path = request.url.path
        if path.endswith("/_apis/git/repositories"):
            return httpx.Response(200, json={"value": [{"id": "r1", "name": "core-api"}]})
        if path.endswith("/r1/commits"):
            commits = [
                {"commitId": f"j-{i}", "author": {"email": "juan@empresa.com"}, "changeCounts": {"Add": 10, "Edit": 2}}
                for i in range(state["juan"])
            ] + [{"commitId": "a-1", "author": {"email": "ana@empresa.com"}, "changeCounts": {"Add": 5}}]
            return httpx.Response(200, json={"value": commits})
        if path.endswith("/_apis/git/pullrequests"):
            return httpx.Response(
                200,
                json={"value": [
                    {"pullRequestId": 1, "createdBy": {"id": "guid-juan"}, "status": "completed"},
                    {"pullRequestId": 2, "createdBy": {"id": "guid-juan"}, "status": "active"},
                    {"pullRequestId": 3, "createdBy": {"id": "guid-ana"}, "status": "completed"},
                ]},
            )
        if path.endswith("/_apis/wit/wiql"):
            return httpx.Response(200, json={"workItems": [{"id": 10}, {"id": 11}]})
        if path.endswith("/_apis/wit/workitems"):
            return httpx.Response(
                200,
                json={"value": [
                    {"id": 10, "fields": {"System.WorkItemType": "Bug", "System.State": "Closed", "System.AssignedTo": {"id": "guid-juan"}}},
                    {"id": 11, "fields": {"System.WorkItemType": "User Story", "System.State": "Done", "System.AssignedTo": {"id": "guid-ana"}}},
                ]},
            )
        return httpx.Response(404)

    return httpx.MockTransport(handler)


async def test_full_end_to_end_journey(
    developer_repo: InMemoryDeveloperRepository,
    project_repo: InMemoryProjectRepository,
    kpi_repo: InMemoryKpiRepository,
) -> None:
    state = {"juan": 2}
    app = create_app(
        Settings(
            mongo_uri="mongodb://localhost:27017",
            mongo_db_name="e2e_db",
            azure_devops_org="mi-org",
            azure_devops_pat="fake-pat",
            sync_enabled=True,
            sync_interval_hours=6,
        )
    )
    app.state.container.mongo.ping = AsyncMock(return_value=True)
    app.state.container.azure_client = AzureDevOpsClient("mi-org", "fake-pat", transport=_azure_transport(state))

    transport = ASGITransport(app=app)
    with (
        patch.object(Container, "developer_repository", new_callable=PropertyMock, return_value=developer_repo),
        patch.object(Container, "project_repository", new_callable=PropertyMock, return_value=project_repo),
        patch.object(Container, "kpi_repository", new_callable=PropertyMock, return_value=kpi_repo),
    ):
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            health = await client.get("/api/health")
            assert health.status_code == 200
            assert health.json()["azure_devops_configured"] is True

            juan = (await client.post("/api/developers", json={"name": "Juan Pérez", "email": "juan@empresa.com", "azure_devops_id": "guid-juan", "role": "Backend"})).json()
            ana = (await client.post("/api/developers", json={"name": "Ana Gómez", "email": "ana@empresa.com", "azure_devops_id": "guid-ana", "role": "Frontend"})).json()
            proj = (await client.post("/api/projects", json={"name": "Sistema Ventas", "azure_project": "Ventas", "azure_organization": "mi-org"})).json()
            assert (await client.post(f"/api/projects/{proj['id']}/developers/{juan['id']}")).status_code == 200
            assert (await client.post(f"/api/projects/{proj['id']}/developers/{ana['id']}")).status_code == 200

            sync_1 = await client.post("/api/kpis/sync")
            assert sync_1.status_code == 200 and sync_1.json() == {"projects_synced": 1, "snapshots_created": 2}

            dash = (await client.get("/api/kpis/dashboard")).json()
            assert dash["summary"]["commits"] == 3
            assert dash["summary"]["bugs_closed"] == 1
            assert dash["summary"]["work_items_completed"] == 2
            assert dash["summary"]["pr_merge_rate"] == round(2 / 3, 4)

            state["juan"] = 4
            assert await app.state.scheduler.run_once() == {"projects_synced": 1, "snapshots_created": 2}
            juan_kpis = (await client.get(f"/api/kpis/developers/{juan['id']}")).json()
            assert len(juan_kpis["snapshots"]) == 2
            assert juan_kpis["summary"]["commits"] == 4
            assert juan_kpis["summary"]["code_churn"] == 48

            assert (await client.delete(f"/api/developers/{ana['id']}")).status_code == 204
            assert (await client.post("/api/kpis/sync")).json() == {"projects_synced": 1, "snapshots_created": 1}

            assert (await client.delete(f"/api/projects/{proj['id']}")).status_code == 204
            assert (await client.get(f"/api/developers/{juan['id']}")).json()["project_ids"] == []
