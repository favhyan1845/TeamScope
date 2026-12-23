from app.domain.models.developer import Developer
from app.infrastructure.azure_devops.kpi_extractor import KpiExtractor


def _sample_payloads():
    commits = [
        {
            "commitId": "c1",
            "author": {"name": "Juan", "email": "JUAN@empresa.com"},
            "changeCounts": {"Add": 10, "Edit": 5, "Delete": 2},
        },
        {
            "commitId": "c2",
            "author": {"id": "guid-juan", "email": "alias@empresa.com"},
            "changeCounts": {"Add": 3},
        },
        {
            "commitId": "c3",
            "author": {"email": "otro@empresa.com"},
            "changeCounts": {"Add": 99},
        },
    ]
    pull_requests = [
        {"pullRequestId": 1, "createdBy": {"id": "GUID-JUAN"}, "status": "completed"},
        {"pullRequestId": 2, "createdBy": {"id": "guid-juan"}, "status": "active"},
        {"pullRequestId": 3, "createdBy": {"id": "guid-otro"}, "status": "completed"},
    ]
    work_items = [
        {
            "id": 100,
            "fields": {
                "System.WorkItemType": "Bug",
                "System.State": "Closed",
                "System.AssignedTo": {"id": "guid-juan", "uniqueName": "juan@empresa.com"},
            },
        },
        {
            "id": 101,
            "fields": {
                "System.WorkItemType": "User Story",
                "System.State": "Done",
                "System.AssignedTo": {"id": "guid-juan"},
            },
        },
        {
            "id": 102,
            "fields": {
                "System.WorkItemType": "Task",
                "System.State": "Active",
                "System.AssignedTo": {"id": "guid-juan"},
            },
        },
        {
            "id": 103,
            "fields": {
                "System.WorkItemType": "Bug",
                "System.State": "Resolved",
                "System.AssignedTo": {"id": "guid-otro"},
            },
        },
    ]
    return commits, pull_requests, work_items


def test_extract_snapshot_filters_by_guid_and_email_fallback() -> None:
    extractor = KpiExtractor()
    commits, prs, work_items = _sample_payloads()

    snapshot = extractor.extract_snapshot(
        developer_id="dev-1",
        project_id="proj-1",
        commits=commits,
        pull_requests=prs,
        work_items=work_items,
        azure_devops_id="guid-juan",
        developer_email="juan@empresa.com",
    )

    assert snapshot.commits == 2
    assert snapshot.code_churn == 20  # (10+5+2) + 3
    assert snapshot.pull_requests == 2
    assert snapshot.prs_merged == 1
    assert snapshot.work_items_completed == 2  # Bug Closed + User Story Done
    assert snapshot.bugs_closed == 1


def test_extract_snapshot_without_filter_aggregates_all() -> None:
    extractor = KpiExtractor()
    commits, prs, work_items = _sample_payloads()

    snapshot = extractor.extract_snapshot(
        developer_id="all",
        project_id="proj-1",
        commits=commits,
        pull_requests=prs,
        work_items=work_items,
    )

    assert snapshot.commits == 3
    assert snapshot.code_churn == 119
    assert snapshot.pull_requests == 3
    assert snapshot.prs_merged == 2
    assert snapshot.work_items_completed == 3
    assert snapshot.bugs_closed == 2


def test_extract_project_snapshots_maps_each_developer() -> None:
    extractor = KpiExtractor()
    commits, prs, work_items = _sample_payloads()
    developers = [
        Developer(
            id="dev-juan",
            name="Juan",
            email="juan@empresa.com",
            azure_devops_id="guid-juan",
            role="Backend",
        ),
        Developer(
            id="dev-otro",
            name="Otro",
            email="otro@empresa.com",
            azure_devops_id="guid-otro",
            role="Frontend",
        ),
        Developer(
            id=None,
            name="Sin ID",
            email="none@empresa.com",
            azure_devops_id="guid-none",
            role="QA",
        ),
    ]

    snapshots = extractor.extract_project_snapshots(
        project_id="proj-1",
        developers=developers,
        commits=commits,
        pull_requests=prs,
        work_items=work_items,
    )

    assert len(snapshots) == 2
    by_dev = {s.developer_id: s for s in snapshots}
    assert by_dev["dev-juan"].commits == 2
    assert by_dev["dev-otro"].bugs_closed == 1
    assert by_dev["dev-otro"].prs_merged == 1
