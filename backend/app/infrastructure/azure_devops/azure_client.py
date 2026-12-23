import base64
from typing import Any, Optional
from urllib.parse import quote

import httpx

from app.domain.exceptions import AzureDevOpsError
from app.domain.ports.repositories import AzureDevOpsGateway

_DEFAULT_BASE_URL = "https://dev.azure.com"
_API_VERSION = "7.1"
_WORK_ITEM_BATCH_SIZE = 200


class AzureDevOpsClient(AzureDevOpsGateway):
    """Outbound adapter for Azure DevOps REST API using Personal Access Token (PAT)."""

    def __init__(
        self,
        organization: str,
        pat: str,
        *,
        base_url: str = _DEFAULT_BASE_URL,
        timeout: float = 30.0,
        transport: Optional[httpx.AsyncBaseTransport] = None,
    ) -> None:
        self._organization = organization.strip()
        self._pat = pat.strip()
        self._base_url = base_url.rstrip("/")
        self._timeout = timeout
        self._transport = transport

    @property
    def is_configured(self) -> bool:
        return bool(self._organization and self._pat)

    def _build_headers(self) -> dict[str, str]:
        if not self._pat:
            raise AzureDevOpsError("AZURE_DEVOPS_PAT no está configurado.")
        token = base64.b64encode(f":{self._pat}".encode("utf-8")).decode("ascii")
        return {
            "Authorization": f"Basic {token}",
            "Accept": "application/json",
            "Content-Type": "application/json",
        }

    def _project_url(self, organization: str, project: str, path: str) -> str:
        org = organization.strip() or self._organization
        if not org:
            raise AzureDevOpsError("La organización de Azure DevOps no está configurada.")
        proj = project.strip()
        if not proj:
            raise AzureDevOpsError("El proyecto de Azure DevOps no puede estar vacío.")
        return f"{self._base_url}/{quote(org, safe='')}/{quote(proj, safe='')}/{path.lstrip('/')}"

    async def _request_json(
        self,
        method: str,
        url: str,
        *,
        params: Optional[dict[str, Any]] = None,
        json_body: Optional[dict[str, Any]] = None,
    ) -> dict[str, Any]:
        query = {"api-version": _API_VERSION, **(params or {})}
        try:
            async with httpx.AsyncClient(timeout=self._timeout, transport=self._transport) as client:
                response = await client.request(
                    method, url, headers=self._build_headers(), params=query, json=json_body
                )
        except httpx.HTTPError as exc:
            raise AzureDevOpsError(f"Error de red al consultar Azure DevOps: {exc}") from exc

        if response.status_code >= 400:
            raise AzureDevOpsError(
                f"Azure DevOps respondió HTTP {response.status_code} en {url}."
            )
        try:
            return dict(response.json())
        except ValueError as exc:
            raise AzureDevOpsError("Respuesta JSON inválida de Azure DevOps.") from exc

    async def fetch_repositories(self, organization: str, project: str) -> list[dict[str, Any]]:
        url = self._project_url(organization, project, "_apis/git/repositories")
        return list((await self._request_json("GET", url)).get("value", []))

    async def fetch_commits(self, organization: str, project: str) -> list[dict[str, Any]]:
        repos = await self.fetch_repositories(organization, project)
        commits: list[dict[str, Any]] = []
        for repo in repos:
            repo_id = repo.get("id")
            if not repo_id:
                continue
            path = f"_apis/git/repositories/{quote(str(repo_id), safe='')}/commits"
            data = await self._request_json("GET", self._project_url(organization, project, path))
            for commit in data.get("value", []):
                enriched = dict(commit)
                enriched.setdefault("repositoryId", repo_id)
                enriched.setdefault("repositoryName", repo.get("name", ""))
                commits.append(enriched)
        return commits

    async def fetch_pull_requests(self, organization: str, project: str) -> list[dict[str, Any]]:
        url = self._project_url(organization, project, "_apis/git/pullrequests")
        data = await self._request_json("GET", url, params={"searchCriteria.status": "all"})
        return list(data.get("value", []))

    async def fetch_work_items(self, organization: str, project: str) -> list[dict[str, Any]]:
        wiql_url = self._project_url(organization, project, "_apis/wit/wiql")
        query = {"query": "SELECT [System.Id] FROM WorkItems WHERE [System.TeamProject] = @project"}
        wiql_data = await self._request_json("POST", wiql_url, json_body=query)

        ids: list[int] = []
        for item in wiql_data.get("workItems", []):
            item_id = item.get("id")
            if isinstance(item_id, int) and item_id not in ids:
                ids.append(item_id)
        if not ids:
            return []

        items_url = self._project_url(organization, project, "_apis/wit/workitems")
        result: list[dict[str, Any]] = []
        for start in range(0, len(ids), _WORK_ITEM_BATCH_SIZE):
            chunk = ",".join(str(i) for i in ids[start : start + _WORK_ITEM_BATCH_SIZE])
            batch = await self._request_json("GET", items_url, params={"ids": chunk})
            result.extend(batch.get("value", []))
        return result

