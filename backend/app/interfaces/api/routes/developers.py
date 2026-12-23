from fastapi import APIRouter, HTTPException, status

router = APIRouter(prefix="/developers", tags=["Developers"])

_PHASE_MESSAGE = "Endpoint reservado para Fase 2 (CRUD Developers)."


@router.post("", status_code=status.HTTP_501_NOT_IMPLEMENTED)
async def create_developer() -> None:
    raise HTTPException(status_code=status.HTTP_501_NOT_IMPLEMENTED, detail=_PHASE_MESSAGE)


@router.get("")
async def list_developers() -> None:
    raise HTTPException(status_code=status.HTTP_501_NOT_IMPLEMENTED, detail=_PHASE_MESSAGE)


@router.get("/{developer_id}")
async def get_developer(developer_id: str) -> None:
    raise HTTPException(status_code=status.HTTP_501_NOT_IMPLEMENTED, detail=_PHASE_MESSAGE)


@router.put("/{developer_id}")
async def update_developer(developer_id: str) -> None:
    raise HTTPException(status_code=status.HTTP_501_NOT_IMPLEMENTED, detail=_PHASE_MESSAGE)


@router.delete("/{developer_id}")
async def delete_developer(developer_id: str) -> None:
    raise HTTPException(status_code=status.HTTP_501_NOT_IMPLEMENTED, detail=_PHASE_MESSAGE)
