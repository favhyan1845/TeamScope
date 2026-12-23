import pytest

from app.application.use_cases.get_developer_progress import (
    GetDashboardSummaryUseCase,
    GetDeveloperProgressUseCase,
    GetProjectProgressUseCase,
)
from app.application.use_cases.sync_azure_metrics import SyncAzureMetricsUseCase
from app.domain.exceptions import DeveloperNotFoundError, ProjectNotFoundError
from app.domain.models.developer import Developer
from app.domain.models.project import Project
from app.domain.services.kpi_service import KpiService
from app.infrastructure.azure_devops.kpi_extractor import KpiExtractor
from tests.conftest import (
    FakeAzureDevOpsGateway,
    InMemoryDeveloperRepository,
    InMemoryKpiRepository,
    InMemoryProjectRepository,
)


async def _seed_team(
    developer_repo: InMemoryDeveloperRepository,
    project_repo: InMemoryProjectRepository,
):
    dev_active = await developer_repo.create(
        Developer("Juan", "juan@empresa.com", "guid-juan", "Backend", active=True)
    )
    dev_inactive = await developer_repo.create(
        Developer("Inactivo", "old@empresa.com", "guid-old", "QA", active=False)
    )
    assert dev_active.id and dev_inactive.id

    proj_with_devs = await project_repo.create(
        Project(
            "Ventas",
            "VentasAzure",
            "mi-org",
            developer_ids=[dev_active.id, dev_inactive.id],
        )
    )
    proj_empty = await project_repo.create(
        Project("Vacio", "VacioAzure", "mi-org", developer_ids=[])
    )
    return dev_active, dev_inactive, proj_with_devs, proj_empty


async def test_sync_azure_metrics_skips_inactive_devs_and_empty_projects(
    developer_repo: InMemoryDeveloperRepository,
    project_repo: InMemoryProjectRepository,
    kpi_repo: InMemoryKpiRepository,
) -> None:
    dev_active, _, proj_with_devs, _ = await _seed_team(developer_repo, project_repo)
    gateway = FakeAzureDevOpsGateway(
        commits=[{"author": {"email": "juan@empresa.com"}, "changeCounts": {"Add": 10}}],
        pull_requests=[{"createdBy": {"id": "guid-juan"}, "status": "completed"}],
        work_items=[
            {
                "fields": {
                    "System.WorkItemType": "Bug",
                    "System.State": "Closed",
                    "System.AssignedTo": {"id": "guid-juan"},
                }
            }
        ],
    )
    sync_uc = SyncAzureMetricsUseCase(
        gateway, project_repo, developer_repo, kpi_repo, KpiExtractor()
    )

    result = await sync_uc.execute()
    assert result == {"projects_synced": 1, "snapshots_created": 1}
    assert gateway.calls == [("mi-org", "VentasAzure")]

    saved = await kpi_repo.get_by_developer(dev_active.id or "")
    assert len(saved) == 1
    assert saved[0].project_id == proj_with_devs.id
    assert saved[0].commits == 1
    assert saved[0].prs_merged == 1
    assert saved[0].bugs_closed == 1


async def test_sync_missing_project_raises_not_found(
    developer_repo: InMemoryDeveloperRepository,
    project_repo: InMemoryProjectRepository,
    kpi_repo: InMemoryKpiRepository,
) -> None:
    sync_uc = SyncAzureMetricsUseCase(
        FakeAzureDevOpsGateway(), project_repo, developer_repo, kpi_repo, KpiExtractor()
    )
    with pytest.raises(ProjectNotFoundError):
        await sync_uc.execute(project_id="missing")


async def test_progress_and_dashboard_use_cases(
    developer_repo: InMemoryDeveloperRepository,
    project_repo: InMemoryProjectRepository,
    kpi_repo: InMemoryKpiRepository,
) -> None:
    dev_active, _, proj, _ = await _seed_team(developer_repo, project_repo)
    assert dev_active.id and proj.id

    gateway = FakeAzureDevOpsGateway(
        commits=[{"author": {"email": "juan@empresa.com"}, "changeCounts": {"Add": 5}}],
        pull_requests=[{"createdBy": {"id": "guid-juan"}, "status": "completed"}],
    )
    sync_uc = SyncAzureMetricsUseCase(
        gateway, project_repo, developer_repo, kpi_repo, KpiExtractor()
    )
    await sync_uc.execute(project_id=proj.id)
    await sync_uc.execute(project_id=proj.id)  # second sync must not double-count

    service = KpiService()
    dev_progress = await GetDeveloperProgressUseCase(
        developer_repo, kpi_repo, service
    ).execute(dev_active.id)
    assert len(dev_progress["snapshots"]) == 2
    assert dev_progress["summary"].commits == 1

    proj_progress = await GetProjectProgressUseCase(
        project_repo, kpi_repo, service
    ).execute(proj.id)
    assert proj_progress["summary"].prs_merged == 1

    dashboard = await GetDashboardSummaryUseCase(
        developer_repo, project_repo, kpi_repo, service
    ).execute()
    assert dashboard["total_developers"] == 2
    assert dashboard["active_developers"] == 1
    assert dashboard["total_projects"] == 2
    assert dashboard["summary"].commits == 1
    assert dashboard["last_synced_at"] is not None

    with pytest.raises(DeveloperNotFoundError):
        await GetDeveloperProgressUseCase(developer_repo, kpi_repo, service).execute("missing")
    with pytest.raises(ProjectNotFoundError):
        await GetProjectProgressUseCase(project_repo, kpi_repo, service).execute("missing")
