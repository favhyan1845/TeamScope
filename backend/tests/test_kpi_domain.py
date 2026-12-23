from datetime import datetime, timedelta, timezone

from app.domain.models.kpi import KpiSnapshot
from app.domain.services.kpi_service import KpiService


def test_latest_per_pair_prevents_double_counting() -> None:
    service = KpiService()
    now = datetime.now(timezone.utc)
    older = now - timedelta(hours=6)

    snapshots = [
        KpiSnapshot("dev-1", "proj-1", commits=10, pull_requests=2, prs_merged=1, captured_at=older),
        KpiSnapshot("dev-1", "proj-1", commits=15, pull_requests=4, prs_merged=3, captured_at=now),
        KpiSnapshot("dev-1", "proj-2", commits=5, pull_requests=2, prs_merged=2, captured_at=older),
    ]

    latest = service.latest_per_pair(snapshots)
    assert len(latest) == 2

    summary = service.summarize(snapshots)
    assert summary.commits == 20  # 15 + 5 (not 10 + 15 + 5)
    assert summary.pull_requests == 6  # 4 + 2
    assert summary.prs_merged == 5  # 3 + 2
    assert summary.pr_merge_rate == round(5 / 6, 4)


def test_summarize_empty_list_returns_zeros() -> None:
    summary = KpiService().summarize([])
    assert summary.commits == 0
    assert summary.pull_requests == 0
    assert summary.pr_merge_rate == 0.0


def test_sort_by_date_desc_orders_newest_first() -> None:
    service = KpiService()
    t1 = datetime(2026, 1, 1, tzinfo=timezone.utc)
    t2 = datetime(2026, 1, 2, tzinfo=timezone.utc)
    t3 = datetime(2026, 1, 3, tzinfo=timezone.utc)

    ordered = service.sort_by_date_desc(
        [
            KpiSnapshot("d", "p", captured_at=t1),
            KpiSnapshot("d", "p", captured_at=t3),
            KpiSnapshot("d", "p", captured_at=t2),
        ]
    )
    assert [s.captured_at for s in ordered] == [t3, t2, t1]
