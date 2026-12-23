from fastapi import APIRouter, HTTPException, status

router = APIRouter(prefix="/projects", tags=["Projects"])

_PHASE_MESSAGE = "Endpoint reservado para Fase 3 (CRUD Projects)."


@router.post("", status_code=status.HTTP_501_NOT_IMPLEMENTED)
async def create_project() -> None:
    raise HTTPException(status_code=status.HTTP_501_NOT_IMPLEMENTED, detail=_PHASE_MESSAGE)


@router.get("")
async def list_projects() -> None:
    raise HTTPException(status_code=status.HTTP_501_NOT_IMPLEMENTED, detail=_PHASE_MESSAGE)


@router.get("/{project_id}")
async def get_project(project_id: str) -> None:
    raise HTTPException(status_code=status.HTTP_501_NOT_IMPLEMENTED, detail=_PHASE_MESSAGE)


@router.put("/{project_id}")
async def update_project(project_id: str) -> None:
    raise HTTPException(status_code=status.HTTP_501_NOT_IMPLEMENTED, detail=_PHASE_MESSAGE)


@router.delete("/{project_id}")
async def delete_project(project_id: str) -> None:
    raise HTTPException(status_code=status.HTTP_501_NOT_IMPLEMENTED, detail=_PHASE_MESSAGE)


@router.post("/{project_id}/developers/{dev_id}")
async def assign_developer(project_id: str, dev_id: str) -> None:
    raise HTTPException(status_code=status.HTTP_501_NOT_IMPLEMENTED, detail=_PHASE_MESSAGE)


@router.delete("/{project_id}/developers/{dev_id}")
async def unassign_developer(project_id: str, dev_id: str) -> None:
    raise HTTPException(status_code=status.HTTP_501_NOT_IMPLEMENTED, detail=_PHASE_MESSAGE)
