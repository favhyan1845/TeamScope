from typing import Optional

from fastapi import APIRouter, Body, Depends, HTTPException, status

from app.core.container import Container
from app.domain.exceptions import (
    AzureDevOpsError,
    DeveloperNotFoundError,
    ProjectNotFoundError,
)
from app.interfaces.api.dependencies import get_container
from app.interfaces.api.schemas.kpi import (
    DashboardDeveloperItem,
    DashboardProjectItem,
    DashboardResponse,
    DeveloperKpisResponse,
    KpiSnapshotResponse,
    KpiSummaryResponse,
    ProjectKpisResponse,
    SyncRequest,
    SyncResponse,
)

router = APIRouter(prefix="/kpis", tags=["KPIs"])


@router.post(
    "/sync",
    response_model=SyncResponse,
    summary="Disparar sincronización de métricas desde Azure DevOps",
)
async def sync_kpis(
    payload: Optional[SyncRequest] = Body(default=None),
    container: Container = Depends(get_container),
) -> SyncResponse:
    project_id = payload.project_id if payload else None
    try:
        result = await container.sync_azure_metrics_use_case.execute(project_id=project_id)
    except ProjectNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
    except AzureDevOpsError as exc:
        raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail=str(exc)) from exc
    return SyncResponse(**result)


@router.get(
    "/developers/{developer_id}",
    response_model=DeveloperKpisResponse,
    summary="Obtener KPIs de un desarrollador",
)
async def get_developer_kpis(
    developer_id: str,
    container: Container = Depends(get_container),
) -> DeveloperKpisResponse:
    try:
        result = await container.get_developer_progress_use_case.execute(developer_id)
    except DeveloperNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
    dev = result["developer"]
    return DeveloperKpisResponse(
        developer_id=dev.id or developer_id,
        name=dev.name,
        role=dev.role,
        summary=KpiSummaryResponse.from_entity(result["summary"]),
        snapshots=[KpiSnapshotResponse.from_entity(s) for s in result["snapshots"]],
    )


@router.get(
    "/projects/{project_id}",
    response_model=ProjectKpisResponse,
    summary="Obtener avance KPI del equipo en un proyecto",
)
async def get_project_kpis(
    project_id: str,
    container: Container = Depends(get_container),
) -> ProjectKpisResponse:
    try:
        result = await container.get_project_progress_use_case.execute(project_id)
    except ProjectNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
    project = result["project"]
    return ProjectKpisResponse(
        project_id=project.id or project_id,
        name=project.name,
        azure_ref=f"{project.azure_organization}/{project.azure_project}",
        summary=KpiSummaryResponse.from_entity(result["summary"]),
        snapshots=[KpiSnapshotResponse.from_entity(s) for s in result["snapshots"]],
    )


@router.get(
    "/dashboard",
    response_model=DashboardResponse,
    summary="Resumen global de KPIs",
)
async def get_dashboard(
    container: Container = Depends(get_container),
) -> DashboardResponse:
    data = await container.get_dashboard_summary_use_case.execute()
    return DashboardResponse(
        total_developers=data["total_developers"],
        active_developers=data["active_developers"],
        total_projects=data["total_projects"],
        summary=KpiSummaryResponse.from_entity(data["summary"]),
        developers=[
            DashboardDeveloperItem(
                developer_id=item["developer_id"],
                name=item["name"],
                role=item["role"],
                active=item["active"],
                summary=KpiSummaryResponse.from_entity(item["summary"]),
            )
            for item in data["developers"]
        ],
        projects=[
            DashboardProjectItem(
                project_id=item["project_id"],
                name=item["name"],
                azure_ref=item["azure_ref"],
                developers_count=item["developers_count"],
                summary=KpiSummaryResponse.from_entity(item["summary"]),
            )
            for item in data["projects"]
        ],
        last_synced_at=data["last_synced_at"],
    )

