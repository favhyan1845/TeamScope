import logging

logger = logging.getLogger(__name__)


class SyncScheduler:
    """Periodic Azure DevOps sync scheduler skeleton (implemented in Phase 7)."""

    def __init__(self, enabled: bool = False, interval_hours: int = 6) -> None:
        self._enabled = enabled
        self._interval_hours = interval_hours

    def start(self) -> None:
        if not self._enabled:
            logger.info("Sync scheduler disabled (Phase 7).")
            return
        logger.info(
            "Sync scheduler placeholder active (interval: %s hours).",
            self._interval_hours,
        )

    def shutdown(self) -> None:
        if self._enabled:
            logger.info("Sync scheduler stopped.")
