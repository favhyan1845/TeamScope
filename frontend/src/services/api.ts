export interface HealthStatus {
  status: "ok" | "degraded";
  service: string;
  environment: string;
  database: "connected" | "disconnected";
  database_name: string;
  azure_devops_configured: boolean;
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

