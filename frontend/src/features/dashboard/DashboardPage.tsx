import { useCallback, useEffect, useState } from "react";
import {
  fetchDashboard,
  fetchDeveloperKpis,
  fetchHealth,
  fetchProjectKpis,
  triggerKpiSync,
  type DashboardData,
  type DeveloperKpisData,
  type HealthStatus,
  type ProjectKpisData,
} from "../../services/api";
import { KpiDetailPanel } from "./KpiDetailPanel";
import { KpiSummaryCards } from "./KpiSummaryCards";
import { MetricBarChart } from "./MetricBarChart";
import { RoadmapBar } from "./RoadmapBar";
import { formatTimestamp, METRIC_OPTIONS, type MetricKey } from "./kpiHelpers";

const EMPTY_SUMMARY = {
  commits: 0, pull_requests: 0, prs_merged: 0, work_items_completed: 0,
  bugs_closed: 0, code_churn: 0, pr_merge_rate: 0,
};

type DetailSelection =
  | { kind: "developer"; data: DeveloperKpisData }
  | { kind: "project"; data: ProjectKpisData }
  | null;

export function DashboardPage() {
  const [health, setHealth] = useState<HealthStatus | null>(null);
  const [dashboard, setDashboard] = useState<DashboardData | null>(null);
  const [loading, setLoading] = useState(true);
  const [syncing, setSyncing] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [feedback, setFeedback] = useState<string | null>(null);
  const [metricKey, setMetricKey] = useState<MetricKey>("work_items_completed");
  const [detail, setDetail] = useState<DetailSelection>(null);
  const [detailLoading, setDetailLoading] = useState(false);
  const activeMetric = METRIC_OPTIONS.find((m) => m.key === metricKey) ?? METRIC_OPTIONS[0];

  const loadAll = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const [h, d] = await Promise.all([fetchHealth(), fetchDashboard()]);
      setHealth(h);
      setDashboard(d);
    } catch (err) {
      setError(err instanceof Error ? err.message : "No se pudo conectar con el backend.");
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => { void loadAll(); }, [loadAll]);

  const handleSync = async () => {
    setSyncing(true);
    setError(null);
    setFeedback(null);
    try {
      const r = await triggerKpiSync();
      setFeedback(`Sincronización completada: ${r.projects_synced} proyecto(s), ${r.snapshots_created} snapshot(s).`);
      await loadAll();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Error al sincronizar con Azure DevOps.");
    } finally {
      setSyncing(false);
    }
  };

  const openDetail = async (kind: "developer" | "project", id: string) => {
    setDetailLoading(true);
    setError(null);
    try {
      setDetail(kind === "developer"
        ? { kind, data: await fetchDeveloperKpis(id) }
        : { kind, data: await fetchProjectKpis(id) });
    } catch (err) {
      setError(err instanceof Error ? err.message : "Error al cargar el detalle de KPIs.");
    } finally {
      setDetailLoading(false);
    }
  };

  return (
    <section className="page">
      <div className="page-header">
        <div>
          <h1>Dashboard de KPIs</h1>
          <p className="subtitle">
            Última sincronización: <strong>{formatTimestamp(dashboard?.last_synced_at ?? null)}</strong>
          </p>
        </div>
        <div className="form-actions">
          <button className="btn btn-secondary" type="button" onClick={() => void loadAll()} disabled={loading}>
            {loading ? "Actualizando..." : "Actualizar"}
          </button>
          <button className="btn" type="button" onClick={() => void handleSync()} disabled={syncing}>
            {syncing ? "Sincronizando..." : "Sincronizar con Azure"}
          </button>
        </div>
      </div>

      <div className="status-strip">
        <span className={`badge ${health ? "badge-ok" : "badge-error"}`}>API: {health ? "Activa" : "Sin conexión"}</span>
        <span className={`badge ${health?.database === "connected" ? "badge-ok" : "badge-error"}`}>
          MongoDB: {health?.database === "connected" ? "Conectada" : "Desconectada"}
        </span>
        <span className={`badge ${health?.azure_devops_configured ? "badge-ok" : "badge-warn"}`}>
          Azure DevOps: {health?.azure_devops_configured ? "Configurado" : "Sin PAT"}
        </span>
        <span className={`badge ${health?.scheduler_running ? "badge-ok" : "badge-muted"}`}>
          Scheduler:{" "}
          {health?.scheduler_running
            ? `Activo (c/${health.sync_interval_hours ?? 6}h)`
            : health?.scheduler_enabled
              ? "Detenido"
              : "Desactivado"}
        </span>
      </div>

      {error && <div className="alert alert-error"><strong>Error:</strong> {error}</div>}
      {feedback && <div className="alert alert-success">{feedback}</div>}

      <KpiSummaryCards dashboard={dashboard} />

      <div className="metric-tabs" role="tablist" aria-label="Seleccionar métrica">
        {METRIC_OPTIONS.map((opt) => (
          <button
            key={opt.key}
            type="button"
            role="tab"
            aria-selected={opt.key === metricKey}
            className={`metric-tab ${opt.key === metricKey ? "active" : ""}`}
            onClick={() => setMetricKey(opt.key)}
          >
            {opt.label}
          </button>
        ))}
      </div>

      <div className="chart-grid">
        <MetricBarChart
          title="Avance por Desarrollador"
          metricLabel={activeMetric.label}
          color={activeMetric.color}
          emptyMessage="Registra desarrolladores y sincroniza para ver métricas."
          onSelect={(id) => void openDetail("developer", id)}
          rows={(dashboard?.developers ?? []).map((dev) => ({
            id: dev.developer_id,
            label: dev.name,
            subtitle: `${dev.role}${dev.active ? "" : " · Inactivo"}`,
            value: dev.summary[metricKey],
          }))}
        />
        <MetricBarChart
          title="Avance por Proyecto"
          metricLabel={activeMetric.label}
          color={activeMetric.color}
          emptyMessage="Crea proyectos con equipo asignado para ver métricas."
          onSelect={(id) => void openDetail("project", id)}
          rows={(dashboard?.projects ?? []).map((proj) => ({
            id: proj.project_id,
            label: proj.name,
            subtitle: `${proj.azure_ref} · ${proj.developers_count} dev(s)`,
            value: proj.summary[metricKey],
          }))}
        />
      </div>

      {(detail || detailLoading) && (
        <KpiDetailPanel
          title={detail?.data.name ?? "Cargando..."}
          subtitle={detail?.kind === "developer" ? detail.data.role : detail?.kind === "project" ? detail.data.azure_ref : ""}
          summary={detail?.data.summary ?? EMPTY_SUMMARY}
          snapshots={detail?.data.snapshots ?? []}
          metricKey={metricKey}
          metricLabel={activeMetric.label}
          color={activeMetric.color}
          loading={detailLoading}
          onClose={() => setDetail(null)}
        />
      )}

      <RoadmapBar />
    </section>
  );
}
