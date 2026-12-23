from unittest.mock import AsyncMock

import pytest
from httpx import ASGITransport, AsyncClient

from app.core.config import Settings
from app.interfaces.scheduler.sync_scheduler import JOB_ID, SyncScheduler
from app.main import create_app


def test_scheduler_rejects_non_positive_interval() -> None:
    with pytest.raises(ValueError):
        SyncScheduler(enabled=True, interval_hours=0)


def test_disabled_scheduler_does_not_start() -> None:
    scheduler = SyncScheduler(enabled=False, interval_hours=6)
    scheduler.start()
    assert scheduler.is_running is False
    assert scheduler.status()["enabled"] is False
    assert scheduler.status()["running"] is False
    scheduler.shutdown()


async def test_enabled_scheduler_registers_job_and_shuts_down() -> None:
    callback = AsyncMock(return_value={"projects_synced": 1, "snapshots_created": 2})
    scheduler = SyncScheduler(enabled=True, interval_hours=4, sync_callback=callback)

    scheduler.start()
    try:
        assert scheduler.is_running is True
        status = scheduler.status()
        assert status["running"] is True
        assert status["interval_hours"] == 4
        assert status["next_run_at"] is not None
        assert scheduler._scheduler is not None
        assert scheduler._scheduler.get_job(JOB_ID) is not None
    finally:
        scheduler.shutdown()

    assert scheduler.is_running is False


async def test_run_once_tracks_success_and_recovers_from_errors() -> None:
    callback = AsyncMock(side_effect=RuntimeError("Azure timeout"))
    scheduler = SyncScheduler(enabled=False, interval_hours=6, sync_callback=callback)

    assert await scheduler.run_once() is None
    assert scheduler.last_run_at is not None
    assert scheduler.last_error == "Azure timeout"

    callback.side_effect = None
    callback.return_value = {"projects_synced": 2, "snapshots_created": 5}
    result = await scheduler.run_once()
    assert result == {"projects_synced": 2, "snapshots_created": 5}
    assert scheduler.last_error is None
    assert scheduler.last_result == {"projects_synced": 2, "snapshots_created": 5}


async def test_run_once_without_callback_is_safe_noop() -> None:
    scheduler = SyncScheduler(enabled=False, interval_hours=6)
    assert await scheduler.run_once() is None


async def test_health_endpoint_exposes_scheduler_metadata() -> None:
    app = create_app(
        Settings(
            mongo_uri="mongodb://localhost:27017",
            sync_enabled=True,
            sync_interval_hours=12,
        )
    )
    app.state.container.mongo.ping = AsyncMock(return_value=True)

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await client.get("/api/health")

    assert resp.status_code == 200
    data = resp.json()
    assert data["scheduler_enabled"] is True
    assert data["sync_interval_hours"] == 12
    assert data["scheduler_running"] is False
