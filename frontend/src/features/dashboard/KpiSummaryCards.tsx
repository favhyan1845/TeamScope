import { type DashboardData } from "../../services/api";
import { formatPercent } from "./kpiHelpers";

interface KpiSummaryCardsProps {
  dashboard: DashboardData | null;
}

export function KpiSummaryCards({ dashboard }: KpiSummaryCardsProps) {
  const summary = dashboard?.summary;

  return (
    <div className="card-grid">
      <article className="card">
        <span className="card-label">Desarrolladores</span>
        <div className="kpi-number">{dashboard?.active_developers ?? 0}</div>
        <p className="card-meta">{dashboard?.total_developers ?? 0} registrados</p>
      </article>
      <article className="card">
        <span className="card-label">Proyectos</span>
        <div className="kpi-number">{dashboard?.total_projects ?? 0}</div>
        <p className="card-meta">Vinculados a Azure DevOps</p>
      </article>
      <article className="card">
        <span className="card-label">Commits</span>
        <div className="kpi-number">{summary?.commits ?? 0}</div>
        <p className="card-meta">Churn: {summary?.code_churn ?? 0}</p>
      </article>
      <article className="card">
        <span className="card-label">PRs Mergeados</span>
        <div className="kpi-number">{summary?.prs_merged ?? 0}</div>
        <p className="card-meta">
          de {summary?.pull_requests ?? 0} ({formatPercent(summary?.pr_merge_rate ?? 0)})
        </p>
      </article>
      <article className="card">
        <span className="card-label">Work Items</span>
        <div className="kpi-number">{summary?.work_items_completed ?? 0}</div>
        <p className="card-meta">Bugs cerrados: {summary?.bugs_closed ?? 0}</p>
      </article>
    </div>
  );
}
