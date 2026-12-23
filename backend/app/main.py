import logging
from contextlib import asynccontextmanager
from typing import AsyncIterator

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import Settings, get_settings
from app.core.container import Container
from app.interfaces.api.routes import developers, health, kpis, projects
from app.interfaces.scheduler.sync_scheduler import SyncScheduler

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s [%(name)s] %(message)s",
)


def create_app(settings: Settings | None = None) -> FastAPI:
    app_settings = settings or get_settings()
    container = Container(app_settings)
    scheduler = SyncScheduler(
        enabled=app_settings.sync_enabled,
        interval_hours=app_settings.sync_interval_hours,
        sync_callback=lambda: container.sync_azure_metrics_use_case.execute(),
    )

    @asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncIterator[None]:
        app.state.container = container
        app.state.scheduler = scheduler
        await container.mongo.connect()
        await container.developer_repository.ensure_indexes()
        await container.project_repository.ensure_indexes()
        await container.kpi_repository.ensure_indexes()
        scheduler.start()
        try:
            yield
        finally:
            scheduler.shutdown()
            await container.mongo.close()

    app = FastAPI(
        title=f"{app_settings.app_name} API",
        description="Gestión de equipos de desarrollo y KPIs conectados a Azure DevOps.",
        version="1.0.0",
        lifespan=lifespan,
    )
    app.state.container = container
    app.state.scheduler = scheduler

    app.add_middleware(
        CORSMiddleware,
        allow_origins=app_settings.cors_origins_list,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    api_prefix = "/api"
    app.include_router(health.router, prefix=api_prefix)
    app.include_router(developers.router, prefix=api_prefix)
    app.include_router(projects.router, prefix=api_prefix)
    app.include_router(kpis.router, prefix=api_prefix)

    @app.get("/", tags=["Root"])
    async def root() -> dict[str, str]:
        return {
            "service": app_settings.app_name,
            "version": "1.0.0",
            "phase": "8 - Testing + Pulido (Completado)",
            "docs": "/docs",
            "health": "/api/health",
        }

    return app


app = create_app()
