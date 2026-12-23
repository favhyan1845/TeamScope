from datetime import datetime, timezone

from fastapi import APIRouter, Request, status
from fastapi.responses import JSONResponse

from app.core.container import Container
from app.interfaces.api.schemas.common import HealthResponse

router = APIRouter(tags=["Health"])


@router.get(
    "/health",
    response_model=HealthResponse,
    summary="Verificar estado del API y MongoDB",
)
async def health_check(request: Request) -> JSONResponse:
    container: Container = request.app.state.container
    scheduler = getattr(request.app.state, "scheduler", None)
    db_ok = await container.mongo.ping()

    payload = HealthResponse(
        status="ok" if db_ok else "degraded",
        service=container.settings.app_name,
        environment=container.settings.app_env,
        database="connected" if db_ok else "disconnected",
        database_name=container.settings.mongo_db_name,
        azure_devops_configured=container.azure_client.is_configured,
        scheduler_enabled=container.settings.sync_enabled,
        scheduler_running=bool(scheduler and scheduler.is_running),
        sync_interval_hours=container.settings.sync_interval_hours,
        timestamp=datetime.now(timezone.utc),
    )

    http_status = status.HTTP_200_OK if db_ok else status.HTTP_503_SERVICE_UNAVAILABLE
    return JSONResponse(status_code=http_status, content=payload.model_dump(mode="json"))
