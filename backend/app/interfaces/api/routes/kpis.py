from fastapi import APIRouter, HTTPException, status

router = APIRouter(prefix="/kpis", tags=["KPIs"])

_PHASE_MESSAGE = "Endpoint reservado para Fase 5 (KPIs y sincronización con Azure DevOps)."


@router.post("/sync")
async def sync_kpis() -> None:
    raise HTTPException(status_code=status.HTTP_501_NOT_IMPLEMENTED, detail=_PHASE_MESSAGE)


@router.get("/developers/{developer_id}")
async def get_developer_kpis(developer_id: str) -> None:
    raise HTTPException(status_code=status.HTTP_501_NOT_IMPLEMENTED, detail=_PHASE_MESSAGE)


@router.get("/projects/{project_id}")
async def get_project_kpis(project_id: str) -> None:
    raise HTTPException(status_code=status.HTTP_501_NOT_IMPLEMENTED, detail=_PHASE_MESSAGE)


@router.get("/dashboard")
async def get_dashboard() -> None:
    raise HTTPException(status_code=status.HTTP_501_NOT_IMPLEMENTED, detail=_PHASE_MESSAGE)
