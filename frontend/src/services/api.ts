export interface HealthStatus {
  status: "ok" | "degraded";
  service: string;
  environment: string;
  database: "connected" | "disconnected";
  database_name: string;
  azure_devops_configured: boolean;
  scheduler_enabled?: boolean;
  scheduler_running?: boolean;
  sync_interval_hours?: number;
  timestamp: string;
}

export interface Developer {
  id: string;
  name: string;
  email: string;
  azure_devops_id: string;
  role: string;
  project_ids: string[];
  created_at: string;
  active: boolean;
}

export interface DeveloperCreatePayload {
  name: string;
  email: string;
  azure_devops_id: string;
  role: string;
}

export interface DeveloperUpdatePayload {
  name?: string;
  email?: string;
  azure_devops_id?: string;
  role?: string;
  active?: boolean;
}

export interface DeveloperFilters {
  active_only?: boolean;
  role?: string;
  search?: string;
}

const API_BASE_URL = (
  import.meta.env.VITE_API_BASE_URL || "http://localhost:8000/api"
).replace(/\/+$/, "");

export function getApiBaseUrl(): string {
  return API_BASE_URL;
}

async function readErrorMessage(response: Response): Promise<string> {
  try {
    const body = (await response.json()) as { detail?: string };
    if (body && typeof body.detail === "string") {
      return body.detail;
    }
  } catch {
    // Fallback to HTTP status message below
  }
  return `Error HTTP ${response.status}`;
}

export async function fetchHealth(): Promise<HealthStatus> {
  const response = await fetch(`${API_BASE_URL}/health`, {
    headers: { Accept: "application/json" },
  });

  const data = (await response.json()) as HealthStatus;
  if (!response.ok && response.status !== 503) {
    throw new Error(`Error HTTP ${response.status} al consultar /api/health`);
  }
  return data;
}

export async function listDevelopers(
  filters: DeveloperFilters = {},
): Promise<Developer[]> {
  const params = new URLSearchParams();
  if (filters.active_only !== undefined) {
    params.set("active_only", String(filters.active_only));
  }
  if (filters.role?.trim()) {
    params.set("role", filters.role.trim());
  }
  if (filters.search?.trim()) {
    params.set("search", filters.search.trim());
  }
  const query = params.toString();
  const response = await fetch(
    `${API_BASE_URL}/developers${query ? `?${query}` : ""}`,
    { headers: { Accept: "application/json" } },
  );
  if (!response.ok) {
    throw new Error(await readErrorMessage(response));
  }
  return (await response.json()) as Developer[];
}

export async function createDeveloper(
  payload: DeveloperCreatePayload,
): Promise<Developer> {
  const response = await fetch(`${API_BASE_URL}/developers`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      Accept: "application/json",
    },
    body: JSON.stringify(payload),
  });
  if (!response.ok) {
    throw new Error(await readErrorMessage(response));
  }
  return (await response.json()) as Developer;
}

export async function updateDeveloper(
  developerId: string,
  payload: DeveloperUpdatePayload,
): Promise<Developer> {
  const response = await fetch(`${API_BASE_URL}/developers/${developerId}`, {
    method: "PUT",
    headers: {
      "Content-Type": "application/json",
      Accept: "application/json",
    },
    body: JSON.stringify(payload),
  });
  if (!response.ok) {
    throw new Error(await readErrorMessage(response));
  }
  return (await response.json()) as Developer;
}

export async function deleteDeveloper(developerId: string): Promise<void> {
  const response = await fetch(`${API_BASE_URL}/developers/${developerId}`, {
    method: "DELETE",
  });
  if (!response.ok) {
    throw new Error(await readErrorMessage(response));
  }
}

export interface Project {
  id: string;
  name: string;
  azure_project: string;
  azure_organization: string;
  description: string;
  developer_ids: string[];
  created_at: string;
}

export interface ProjectCreatePayload {
  name: string;
  azure_project: string;
  azure_organization: string;
  description: string;
}

export interface ProjectUpdatePayload {
  name?: string;
  azure_project?: string;
  azure_organization?: string;
  description?: string;
}

export async function listProjects(search?: string): Promise<Project[]> {
  const params = new URLSearchParams();
  if (search?.trim()) {
    params.set("search", search.trim());
  }
  const query = params.toString();
  const response = await fetch(
    `${API_BASE_URL}/projects${query ? `?${query}` : ""}`,
    { headers: { Accept: "application/json" } },
  );
  if (!response.ok) {
    throw new Error(await readErrorMessage(response));
  }
  return (await response.json()) as Project[];
}

export async function createProject(
  payload: ProjectCreatePayload,
): Promise<Project> {
  const response = await fetch(`${API_BASE_URL}/projects`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      Accept: "application/json",
    },
    body: JSON.stringify(payload),
  });
  if (!response.ok) {
    throw new Error(await readErrorMessage(response));
  }
  return (await response.json()) as Project;
}

export async function updateProject(
  projectId: string,
  payload: ProjectUpdatePayload,
): Promise<Project> {
  const response = await fetch(`${API_BASE_URL}/projects/${projectId}`, {
    method: "PUT",
    headers: {
      "Content-Type": "application/json",
      Accept: "application/json",
    },
    body: JSON.stringify(payload),
  });
  if (!response.ok) {
    throw new Error(await readErrorMessage(response));
  }
  return (await response.json()) as Project;
}

export async function deleteProject(projectId: string): Promise<void> {
  const response = await fetch(`${API_BASE_URL}/projects/${projectId}`, {
    method: "DELETE",
  });
  if (!response.ok) {
    throw new Error(await readErrorMessage(response));
  }
}

export async function assignDeveloperToProject(
  projectId: string,
  developerId: string,
): Promise<Project> {
  const response = await fetch(
    `${API_BASE_URL}/projects/${projectId}/developers/${developerId}`,
    { method: "POST", headers: { Accept: "application/json" } },
  );
  if (!response.ok) {
    throw new Error(await readErrorMessage(response));
  }
  return (await response.json()) as Project;
}

export async function unassignDeveloperFromProject(
  projectId: string,
  developerId: string,
): Promise<Project> {
  const response = await fetch(
    `${API_BASE_URL}/projects/${projectId}/developers/${developerId}`,
    { method: "DELETE", headers: { Accept: "application/json" } },
  );
  if (!response.ok) {
    throw new Error(await readErrorMessage(response));
  }
  return (await response.json()) as Project;
}

export interface KpiSummary {
  commits: number;
  pull_requests: number;
  prs_merged: number;
  work_items_completed: number;
  bugs_closed: number;
  code_churn: number;
  pr_merge_rate: number;
}

export interface KpiSnapshot {
  id: string;
  developer_id: string;
  project_id: string;
  commits: number;
  pull_requests: number;
  prs_merged: number;
  work_items_completed: number;
  bugs_closed: number;
  code_churn: number;
  captured_at: string;
}

export interface DashboardDeveloperItem {
  developer_id: string;
  name: string;
  role: string;
  active: boolean;
  summary: KpiSummary;
}

export interface DashboardProjectItem {
  project_id: string;
  name: string;
  azure_ref: string;
  developers_count: number;
  summary: KpiSummary;
}

export interface DashboardData {
  total_developers: number;
  active_developers: number;
  total_projects: number;
  summary: KpiSummary;
  developers: DashboardDeveloperItem[];
  projects: DashboardProjectItem[];
  last_synced_at: string | null;
}

export interface DeveloperKpisData {
  developer_id: string;
  name: string;
  role: string;
  summary: KpiSummary;
  snapshots: KpiSnapshot[];
}

export interface ProjectKpisData {
  project_id: string;
  name: string;
  azure_ref: string;
  summary: KpiSummary;
  snapshots: KpiSnapshot[];
}

export interface SyncResult {
  projects_synced: number;
  snapshots_created: number;
}

export async function fetchDashboard(): Promise<DashboardData> {
  const response = await fetch(`${API_BASE_URL}/kpis/dashboard`, {
    headers: { Accept: "application/json" },
  });
  if (!response.ok) {
    throw new Error(await readErrorMessage(response));
  }
  return (await response.json()) as DashboardData;
}

export async function triggerKpiSync(projectId?: string): Promise<SyncResult> {
  const response = await fetch(`${API_BASE_URL}/kpis/sync`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      Accept: "application/json",
    },
    body: JSON.stringify(projectId ? { project_id: projectId } : {}),
  });
  if (!response.ok) {
    throw new Error(await readErrorMessage(response));
  }
  return (await response.json()) as SyncResult;
}

export async function fetchDeveloperKpis(
  developerId: string,
): Promise<DeveloperKpisData> {
  const response = await fetch(`${API_BASE_URL}/kpis/developers/${developerId}`, {
    headers: { Accept: "application/json" },
  });
  if (!response.ok) {
    throw new Error(await readErrorMessage(response));
  }
  return (await response.json()) as DeveloperKpisData;
}

export async function fetchProjectKpis(
  projectId: string,
): Promise<ProjectKpisData> {
  const response = await fetch(`${API_BASE_URL}/kpis/projects/${projectId}`, {
    headers: { Accept: "application/json" },
  });
  if (!response.ok) {
    throw new Error(await readErrorMessage(response));
  }
  return (await response.json()) as ProjectKpisData;
}

