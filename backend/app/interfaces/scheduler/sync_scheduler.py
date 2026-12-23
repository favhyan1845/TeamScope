import logging
from datetime import datetime, timezone
from typing import Any, Awaitable, Callable, Optional

from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.interval import IntervalTrigger

logger = logging.getLogger(__name__)

SyncCallback = Callable[[], Awaitable[dict[str, int]]]
JOB_ID = "azure_devops_sync"


class SyncScheduler:
    """Periodic Azure DevOps sync scheduler powered by APScheduler."""

    def __init__(
        self,
        enabled: bool = False,
        interval_hours: int = 6,
        sync_callback: Optional[SyncCallback] = None,
    ) -> None:
        if interval_hours < 1:
            raise ValueError("SYNC_INTERVAL_HOURS debe ser mayor o igual a 1.")
        self._enabled = enabled
        self._interval_hours = interval_hours
        self._sync_callback = sync_callback
        self._scheduler: Optional[AsyncIOScheduler] = None
        self._last_run_at: Optional[datetime] = None
        self._last_result: Optional[dict[str, int]] = None
        self._last_error: Optional[str] = None

    @property
    def is_running(self) -> bool:
        return bool(self._scheduler is not None and self._scheduler.running)

    @property
    def last_run_at(self) -> Optional[datetime]:
        return self._last_run_at

    @property
    def last_result(self) -> Optional[dict[str, int]]:
        return self._last_result

    @property
    def last_error(self) -> Optional[str]:
        return self._last_error

    async def run_once(self) -> Optional[dict[str, int]]:
        if self._sync_callback is None:
            logger.warning("Sync scheduler has no sync callback configured.")
            return None

        self._last_run_at = datetime.now(timezone.utc)
        try:
            result = await self._sync_callback()
            self._last_result = result
            self._last_error = None
            logger.info("Scheduled Azure DevOps sync completed: %s", result)
            return result
        except Exception as exc:
            self._last_error = str(exc)
            logger.exception("Scheduled Azure DevOps sync failed: %s", exc)
            return None

    def start(self) -> None:
        if not self._enabled:
            logger.info("Sync scheduler disabled (SYNC_ENABLED=false).")
            return
        if self.is_running:
            return

        scheduler = AsyncIOScheduler(timezone=timezone.utc)
        scheduler.add_job(
            self.run_once,
            trigger=IntervalTrigger(hours=self._interval_hours),
            id=JOB_ID,
            replace_existing=True,
            max_instances=1,
            coalesce=True,
        )
        scheduler.start()
        self._scheduler = scheduler
        logger.info(
            "Sync scheduler started (interval: %s hour(s)).",
            self._interval_hours,
        )

    def shutdown(self) -> None:
        if self._scheduler is not None:
            if self._scheduler.running:
                self._scheduler.shutdown(wait=False)
            self._scheduler = None
            logger.info("Sync scheduler stopped.")

    def status(self) -> dict[str, Any]:
        next_run_at: Optional[datetime] = None
        if self._scheduler is not None:
            job = self._scheduler.get_job(JOB_ID)
            if job is not None:
                next_run_at = job.next_run_time
        return {
            "enabled": self._enabled,
            "running": self.is_running,
            "interval_hours": self._interval_hours,
            "next_run_at": next_run_at,
            "last_run_at": self._last_run_at,
            "last_error": self._last_error,
        }

