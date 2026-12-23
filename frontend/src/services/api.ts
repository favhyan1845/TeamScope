export interface HealthStatus {
  status: "ok" | "degraded";
  service: string;
  environment: string;
  database: "connected" | "disconnected";
  database_name: string;
  azure_devops_configured: boolean;
  timestamp: string;
}

const API_BASE_URL = (
  import.meta.env.VITE_API_BASE_URL || "http://localhost:8000/api"
).replace(/\/+$/, "");

export function getApiBaseUrl(): string {
  return API_BASE_URL;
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
