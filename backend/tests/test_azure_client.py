import base64

import httpx
import pytest

from app.domain.exceptions import AzureDevOpsError
from app.infrastructure.azure_devops.azure_client import AzureDevOpsClient


def test_is_configured_flag() -> None:
    assert AzureDevOpsClient("mi-org", "secret-pat").is_configured is True
    assert AzureDevOpsClient("", "secret-pat").is_configured is False
    assert AzureDevOpsClient("mi-org", "").is_configured is False


async def test_missing_pat_or_org_raises_error() -> None:
    with pytest.raises(AzureDevOpsError):
        await AzureDevOpsClient("mi-org", "").fetch_pull_requests("mi-org", "Proj")
    with pytest.raises(AzureDevOpsError):
        await AzureDevOpsClient("", "pat").fetch_pull_requests("", "Proj")


async def test_fetch_commits_aggregates_across_repos_with_basic_auth() -> None:
    captured_requests: list[httpx.Request] = []

    def handler(request: httpx.Request) -> httpx.Response:
        captured_requests.append(request)
        if request.url.path.endswith("/_apis/git/repositories"):
            return httpx.Response(
                200,
                json={"value": [{"id": "repo-1", "name": "api"}, {"id": "repo-2", "name": "web"}]},
            )
        if "/repo-1/commits" in request.url.path:
            return httpx.Response(200, json={"value": [{"commitId": "c1"}]})
        if "/repo-2/commits" in request.url.path:
            return httpx.Response(200, json={"value": [{"commitId": "c2"}, {"commitId": "c3"}]})
        return httpx.Response(404)

    client = AzureDevOpsClient(
        "mi-org",
        "my-pat",
        transport=httpx.MockTransport(handler),
    )
    commits = await client.fetch_commits("mi-org", "Mi Proyecto")

    assert len(commits) == 3
    assert commits[0]["repositoryId"] == "repo-1"
    assert commits[1]["repositoryName"] == "web"

    expected_token = base64.b64encode(b":my-pat").decode("ascii")
    assert captured_requests[0].headers["Authorization"] == f"Basic {expected_token}"
    assert "/mi-org/Mi%20Proyecto/_apis/git/repositories" in str(captured_requests[0].url)
    assert captured_requests[0].url.params["api-version"] == "7.1"


async def test_fetch_pull_requests_requests_all_statuses() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        assert request.url.params["searchCriteria.status"] == "all"
        return httpx.Response(200, json={"value": [{"pullRequestId": 10, "status": "completed"}]})

    client = AzureDevOpsClient("mi-org", "pat", transport=httpx.MockTransport(handler))
    prs = await client.fetch_pull_requests("mi-org", "Ventas")
    assert prs == [{"pullRequestId": 10, "status": "completed"}]


async def test_fetch_work_items_batches_ids_over_200() -> None:
    requested_batches: list[int] = []

    def handler(request: httpx.Request) -> httpx.Response:
        if request.url.path.endswith("/_apis/wit/wiql"):
            return httpx.Response(
                200,
                json={"workItems": [{"id": i} for i in range(1, 206)]},
            )
        if request.url.path.endswith("/_apis/wit/workitems"):
            ids = request.url.params["ids"].split(",")
            requested_batches.append(len(ids))
            return httpx.Response(
                200,
                json={"value": [{"id": int(i)} for i in ids]},
            )
        return httpx.Response(404)

    client = AzureDevOpsClient("mi-org", "pat", transport=httpx.MockTransport(handler))
    items = await client.fetch_work_items("mi-org", "Ventas")

    assert len(items) == 205
    assert requested_batches == [200, 5]


async def test_fetch_work_items_empty_returns_empty_list() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, json={"workItems": []})

    client = AzureDevOpsClient("mi-org", "pat", transport=httpx.MockTransport(handler))
    assert await client.fetch_work_items("mi-org", "Ventas") == []


async def test_http_error_raises_azure_devops_error() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(401, json={"message": "Unauthorized"})

    client = AzureDevOpsClient("mi-org", "bad-pat", transport=httpx.MockTransport(handler))
    with pytest.raises(AzureDevOpsError, match="HTTP 401"):
        await client.fetch_pull_requests("mi-org", "Ventas")
