from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status

from app.core.container import Container
from app.domain.exceptions import DeveloperAlreadyExistsError, DeveloperNotFoundError
from app.domain.models.developer import Developer
from app.interfaces.api.dependencies import get_container
from app.interfaces.api.schemas.developer import (
    DeveloperCreateRequest,
    DeveloperResponse,
    DeveloperUpdateRequest,
)

router = APIRouter(prefix="/developers", tags=["Developers"])


@router.post(
    "",
    response_model=DeveloperResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Crear desarrollador",
)
async def create_developer(
    payload: DeveloperCreateRequest,
    container: Container = Depends(get_container),
) -> DeveloperResponse:
    developer = Developer(
        name=payload.name,
        email=payload.email,
        azure_devops_id=payload.azure_devops_id,
        role=payload.role,
    )
    try:
        created = await container.create_developer_use_case.execute(developer)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
    except DeveloperAlreadyExistsError as exc:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(exc)) from exc
    return DeveloperResponse.from_entity(created)


@router.get(
    "",
    response_model=list[DeveloperResponse],
    summary="Listar desarrolladores con filtros opcionales",
)
async def list_developers(
    active_only: bool = Query(default=True, description="Si es true, solo muestra activos."),
    role: Optional[str] = Query(default=None, description="Filtrar por rol exacto."),
    search: Optional[str] = Query(
        default=None,
        description="Buscar por nombre, email o azure_devops_id.",
    ),
    container: Container = Depends(get_container),
) -> list[DeveloperResponse]:
    developers = await container.list_developers_use_case.execute(
        active_only=active_only,
        role=role,
        search=search,
    )
    return [DeveloperResponse.from_entity(dev) for dev in developers]


@router.get(
    "/{developer_id}",
    response_model=DeveloperResponse,
    summary="Obtener un desarrollador por ID",
)
async def get_developer(
    developer_id: str,
    container: Container = Depends(get_container),
) -> DeveloperResponse:
    try:
        developer = await container.get_developer_use_case.execute(developer_id)
    except DeveloperNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
    return DeveloperResponse.from_entity(developer)


@router.put(
    "/{developer_id}",
    response_model=DeveloperResponse,
    summary="Actualizar un desarrollador",
)
async def update_developer(
    developer_id: str,
    payload: DeveloperUpdateRequest,
    container: Container = Depends(get_container),
) -> DeveloperResponse:
    try:
        updated = await container.update_developer_use_case.execute(
            developer_id,
            name=payload.name,
            email=payload.email,
            azure_devops_id=payload.azure_devops_id,
            role=payload.role,
            active=payload.active,
        )
    except DeveloperNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
    except DeveloperAlreadyExistsError as exc:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(exc)) from exc
    return DeveloperResponse.from_entity(updated)


@router.delete(
    "/{developer_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Eliminar desarrollador (soft delete)",
)
async def delete_developer(
    developer_id: str,
    container: Container = Depends(get_container),
) -> Response:
    try:
        await container.delete_developer_use_case.execute(developer_id)
    except DeveloperNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
    return Response(status_code=status.HTTP_204_NO_CONTENT)

