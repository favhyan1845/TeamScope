import { useCallback, useEffect, useState } from "react";
import { fetchHealth, getApiBaseUrl, type HealthStatus } from "../../services/api";

const PHASES = [
  { name: "1. Setup", detail: "Estructura hexagonal, Docker Compose, MongoDB conectado", status: "done" },
  { name: "2. CRUD Developers", detail: "Dominio, repos Mongo, endpoints, tests unitarios y UI", status: "done" },
  { name: "3. CRUD Projects", detail: "Entidad proyecto, vínculo dev-proyecto, tests y UI", status: "done" },
  { name: "4. Azure DevOps", detail: "Adaptador Azure REST API (commits, PRs, WITs) y extractor", status: "done" },
  { name: "5. KPIs", detail: "Snapshots, cálculo de métricas, sync y dashboard API", status: "done" },
  { name: "6. Frontend Dashboard", detail: "Gráficas de avance por dev y proyecto", status: "next" },
  { name: "7. Scheduler", detail: "Sincronización automática periódica", status: "pending" },
  { name: "8. Testing + Pulido", detail: "Tests unitarios y validación E2E", status: "pending" },
] as const;

export function DashboardPage() {
  const [health, setHealth] = useState<HealthStatus | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const loadHealth = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const result = await fetchHealth();
      setHealth(result);
    } catch (err) {
      setHealth(null);
      setError(err instanceof Error ? err.message : "No se pudo conectar con el backend.");
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    void loadHealth();
  }, [loadHealth]);

  return (
    <section className="page">
      <div className="page-header">
        <div>
          <h1>Estado del Sistema</h1>
          <p className="subtitle">
            Fase 5 completada · API base: <code>{getApiBaseUrl()}</code>
          </p>
        </div>
        <button className="btn" type="button" onClick={() => void loadHealth()} disabled={loading}>
          {loading ? "Verificando..." : "Reintentar conexión"}
        </button>
      </div>

      {error && (
        <div className="alert alert-error">
          <strong>Backend no disponible:</strong> {error}
        </div>
      )}

      <div className="card-grid">
        <article className="card">
          <span className="card-label">Backend API (FastAPI)</span>
          <div className="card-value">
            <span className={`badge ${health ? "badge-ok" : "badge-error"}`}>
              {loading ? "Verificando" : health ? "Activo" : "Sin conexión"}
            </span>
          </div>
          <p className="card-meta">
            {health ? `${health.service} · entorno ${health.environment}` : "Esperando respuesta de /api/health"}
          </p>
        </article>

        <article className="card">
          <span className="card-label">Base de Datos (MongoDB)</span>
          <div className="card-value">
            <span
              className={`badge ${
                health?.database === "connected" ? "badge-ok" : "badge-error"
              }`}
            >
              {loading
                ? "Verificando"
                : health?.database === "connected"
                  ? "Conectada"
                  : "Desconectada"}
            </span>
          </div>
          <p className="card-meta">
            {health ? `Base: ${health.database_name}` : "Sin información"}
          </p>
        </article>

        <article className="card">
          <span className="card-label">Azure DevOps</span>
          <div className="card-value">
            <span
              className={`badge ${
                health?.azure_devops_configured ? "badge-ok" : "badge-warn"
              }`}
            >
              {health?.azure_devops_configured ? "Configurado" : "Pendiente (Fase 4)"}
            </span>
          </div>
          <p className="card-meta">Variables AZURE_DEVOPS_ORG y AZURE_DEVOPS_PAT</p>
        </article>
      </div>

      <div className="panel">
        <h2>Hoja de ruta</h2>
        <ul className="roadmap-list">
          {PHASES.map((phase) => (
            <li key={phase.name} className="roadmap-item">
              <div>
                <strong>{phase.name}</strong>
                <p>{phase.detail}</p>
              </div>
              <span
                className={`badge ${
                  phase.status === "done"
                    ? "badge-ok"
                    : phase.status === "next"
                      ? "badge-info"
                      : "badge-muted"
                }`}
              >
                {phase.status === "done"
                  ? "Lista"
                  : phase.status === "next"
                    ? "Siguiente"
                    : "Planificada"}
              </span>
            </li>
          ))}
        </ul>
      </div>
    </section>
  );
}
