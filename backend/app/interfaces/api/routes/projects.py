from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status

from app.core.container import Container
from app.domain.exceptions import (
    DeveloperNotFoundError,
    ProjectAlreadyExistsError,
    ProjectNotFoundError,
)
from app.domain.models.project import Project
from app.interfaces.api.dependencies import get_container
from app.interfaces.api.schemas.project import (
    ProjectCreateRequest,
    ProjectResponse,
    ProjectUpdateRequest,
)

router = APIRouter(prefix="/projects", tags=["Projects"])


@router.post(
    "",
    response_model=ProjectResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Crear proyecto vinculado a Azure DevOps",
)
async def create_project(
    payload: ProjectCreateRequest,
    container: Container = Depends(get_container),
) -> ProjectResponse:
    project = Project(
        name=payload.name,
        azure_project=payload.azure_project,
        azure_organization=payload.azure_organization,
        description=payload.description,
    )
    try:
        created = await container.create_project_use_case.execute(project)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
    except ProjectAlreadyExistsError as exc:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(exc)) from exc
    return ProjectResponse.from_entity(created)


@router.get(
    "",
    response_model=list[ProjectResponse],
    summary="Listar proyectos",
)
async def list_projects(
    search: Optional[str] = Query(
        default=None,
        description="Buscar por nombre, proyecto Azure, organización o descripción.",
    ),
    container: Container = Depends(get_container),
) -> list[ProjectResponse]:
    projects = await container.list_projects_use_case.execute(search=search)
    return [ProjectResponse.from_entity(proj) for proj in projects]


@router.get(
    "/{project_id}",
    response_model=ProjectResponse,
    summary="Obtener proyecto por ID",
)
async def get_project(
    project_id: str,
    container: Container = Depends(get_container),
) -> ProjectResponse:
    try:
        project = await container.get_project_use_case.execute(project_id)
    except ProjectNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
    return ProjectResponse.from_entity(project)


@router.put(
    "/{project_id}",
    response_model=ProjectResponse,
    summary="Actualizar proyecto",
)
async def update_project(
    project_id: str,
    payload: ProjectUpdateRequest,
    container: Container = Depends(get_container),
) -> ProjectResponse:
    try:
        updated = await container.update_project_use_case.execute(
            project_id,
            name=payload.name,
            azure_project=payload.azure_project,
            azure_organization=payload.azure_organization,
            description=payload.description,
        )
    except ProjectNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
    except ProjectAlreadyExistsError as exc:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(exc)) from exc
    return ProjectResponse.from_entity(updated)


@router.delete(
    "/{project_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Eliminar proyecto",
)
async def delete_project(
    project_id: str,
    container: Container = Depends(get_container),
) -> Response:
    try:
        await container.delete_project_use_case.execute(project_id)
    except ProjectNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post(
    "/{project_id}/developers/{dev_id}",
    response_model=ProjectResponse,
    summary="Asignar desarrollador a un proyecto",
)
async def assign_developer(
    project_id: str,
    dev_id: str,
    container: Container = Depends(get_container),
) -> ProjectResponse:
    try:
        updated = await container.assign_developer_to_project_use_case.execute(
            project_id,
            dev_id,
        )
    except (ProjectNotFoundError, DeveloperNotFoundError) as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
    return ProjectResponse.from_entity(updated)


@router.delete(
    "/{project_id}/developers/{dev_id}",
    response_model=ProjectResponse,
    summary="Desasignar desarrollador de un proyecto",
)
async def unassign_developer(
    project_id: str,
    dev_id: str,
    container: Container = Depends(get_container),
) -> ProjectResponse:
    try:
        updated = await container.unassign_developer_from_project_use_case.execute(
            project_id,
            dev_id,
        )
    except (ProjectNotFoundError, DeveloperNotFoundError) as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
    return ProjectResponse.from_entity(updated)

