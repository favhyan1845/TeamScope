from unittest.mock import AsyncMock

import pytest
from httpx import ASGITransport, AsyncClient

from app.core.config import Settings
from app.domain.models.developer import Developer
from app.domain.models.kpi import KpiSnapshot
from app.domain.models.project import Project
from app.domain.services.developer_service import DeveloperService
from app.domain.services.kpi_service import KpiService
from app.domain.services.project_service import ProjectService
from app.main import create_app


def test_developer_service_validation() -> None:
    service = DeveloperService()
    dev = Developer(
        name="Juan Pérez",
        email="juan@empresa.com",
        azure_devops_id="user-guid-123",
        role="Backend Developer",
    )
    service.validate(dev)

    invalid_dev = Developer(
        name="",
        email="correo-invalido",
        azure_devops_id="",
        role="Backend Developer",
    )
    with pytest.raises(ValueError):
        service.validate(invalid_dev)


def test_project_service_assignment() -> None:
    service = ProjectService()
    project = Project(
        id="proj-1",
        name="Sistema de Ventas",
        azure_project="MiProyectoAzure",
        azure_organization="mi-org",
    )
    dev = Developer(
        id="dev-1",
        name="Ana García",
        email="ana@empresa.com",
        azure_devops_id="guid-456",
        role="Fullstack Developer",
    )

    service.assign_developer(project, dev)
    assert "dev-1" in project.developer_ids
    assert "proj-1" in dev.project_ids

    service.unassign_developer(project, dev)
    assert "dev-1" not in project.developer_ids
    assert "proj-1" not in dev.project_ids


def test_kpi_service_pr_merge_rate() -> None:
    service = KpiService()
    snapshot = KpiSnapshot(
        developer_id="dev-1",
        project_id="proj-1",
        pull_requests=10,
        prs_merged=8,
    )
    assert service.calculate_pr_merge_rate(snapshot) == 0.8

    empty = KpiSnapshot(developer_id="dev-1", project_id="proj-1")
    assert service.calculate_pr_merge_rate(empty) == 0.0


async def test_health_endpoint_connected() -> None:
    app = create_app(Settings(mongo_uri="mongodb://localhost:27017", mongo_db_name="test_db"))
    app.state.container.mongo.ping = AsyncMock(return_value=True)

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.get("/api/health")

    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"
    assert data["database"] == "connected"
    assert data["database_name"] == "test_db"


async def test_health_endpoint_disconnected() -> None:
    app = create_app(Settings(mongo_uri="mongodb://localhost:27017", mongo_db_name="test_db"))
    app.state.container.mongo.ping = AsyncMock(return_value=False)

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.get("/api/health")

    assert response.status_code == 503
    data = response.json()
    assert data["status"] == "degraded"
    assert data["database"] == "disconnected"


async def test_phase_placeholder_routes_return_501() -> None:
    app = create_app(Settings(mongo_uri="mongodb://localhost:27017"))
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        assert (await client.get("/api/developers")).status_code == 501
        assert (await client.get("/api/projects")).status_code == 501
        assert (await client.get("/api/kpis/dashboard")).status_code == 501
