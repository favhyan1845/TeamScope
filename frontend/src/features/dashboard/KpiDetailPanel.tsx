import { type KpiSnapshot, type KpiSummary } from "../../services/api";
import { formatPercent, formatTimestamp, getMaxValue, type MetricKey } from "./kpiHelpers";

interface KpiDetailPanelProps {
  title: string;
  subtitle: string;
  summary: KpiSummary;
  snapshots: KpiSnapshot[];
  metricKey: MetricKey;
  metricLabel: string;
  color: string;
  loading: boolean;
  onClose: () => void;
}

export function KpiDetailPanel({
  title,
  subtitle,
  summary,
  snapshots,
  metricKey,
  metricLabel,
  color,
  loading,
  onClose,
}: KpiDetailPanelProps) {
  const ordered = [...snapshots].reverse(); // oldest -> newest for trend line
  const values = ordered.map((s) => s[metricKey]);
  const maxVal = Math.max(1, getMaxValue(values));

  const svgWidth = 560;
  const svgHeight = 140;
  const padding = 20;
  const stepX =
    ordered.length > 1 ? (svgWidth - padding * 2) / (ordered.length - 1) : 0;

  const points = ordered
    .map((snap, idx) => {
      const x =
        ordered.length > 1 ? padding + idx * stepX : svgWidth / 2;
      const ratio = snap[metricKey] / maxVal;
      const y = svgHeight - padding - ratio * (svgHeight - padding * 2);
      return `${x},${y}`;
    })
    .join(" ");

  return (
    <div className="panel">
      <div className="toolbar">
        <div>
          <h2>Detalle: {title}</h2>
          <p className="card-meta">{subtitle}</p>
        </div>
        <button className="btn btn-secondary" type="button" onClick={onClose}>
          Cerrar
        </button>
      </div>

      {loading ? (
        <p className="card-meta">Cargando historial de snapshots...</p>
      ) : (
        <>
          <div className="mini-kpi-grid">
            <div className="mini-kpi">
              <span>Commits</span>
              <strong>{summary.commits}</strong>
            </div>
            <div className="mini-kpi">
              <span>PRs Merge / Total</span>
              <strong>
                {summary.prs_merged} / {summary.pull_requests} ({formatPercent(summary.pr_merge_rate)})
              </strong>
            </div>
            <div className="mini-kpi">
              <span>Work Items</span>
              <strong>{summary.work_items_completed}</strong>
            </div>
            <div className="mini-kpi">
              <span>Bugs Cerrados</span>
              <strong>{summary.bugs_closed}</strong>
            </div>
            <div className="mini-kpi">
              <span>Code Churn</span>
              <strong>{summary.code_churn}</strong>
            </div>
          </div>

          {ordered.length > 0 ? (
            <>
              <h3 className="section-subtitle">Evolución histórica · {metricLabel}</h3>
              <div className="chart-svg-wrap">
                <svg
                  viewBox={`0 0 ${svgWidth} ${svgHeight}`}
                  className="trend-svg"
                  role="img"
                  aria-label={`Tendencia de ${metricLabel} para ${title}`}
                >
                  <line
                    x1={padding}
                    y1={svgHeight - padding}
                    x2={svgWidth - padding}
                    y2={svgHeight - padding}
                    stroke="#e5e7eb"
                    strokeWidth="1"
                  />
                  {ordered.length > 1 && (
                    <polyline
                      fill="none"
                      stroke={color}
                      strokeWidth="3"
                      strokeLinecap="round"
                      strokeLinejoin="round"
                      points={points}
                    />
                  )}
                  {ordered.map((snap, idx) => {
                    const x =
                      ordered.length > 1 ? padding + idx * stepX : svgWidth / 2;
                    const ratio = snap[metricKey] / maxVal;
                    const y =
                      svgHeight - padding - ratio * (svgHeight - padding * 2);
                    return (
                      <circle key={snap.id} cx={x} cy={y} r="4.5" fill={color}>
                        <title>
                          {formatTimestamp(snap.captured_at)}: {snap[metricKey]}
                        </title>
                      </circle>
                    );
                  })}
                </svg>
              </div>

              <div className="table-wrap">
                <table className="data-table">
                  <thead>
                    <tr>
                      <th>Fecha</th>
                      <th>Commits</th>
                      <th>PRs</th>
                      <th>Mergeados</th>
                      <th>Work Items</th>
                      <th>Bugs</th>
                      <th>Churn</th>
                    </tr>
                  </thead>
                  <tbody>
                    {snapshots.slice(0, 8).map((snap) => (
                      <tr key={snap.id}>
                        <td>{formatTimestamp(snap.captured_at)}</td>
                        <td>{snap.commits}</td>
                        <td>{snap.pull_requests}</td>
                        <td>{snap.prs_merged}</td>
                        <td>{snap.work_items_completed}</td>
                        <td>{snap.bugs_closed}</td>
                        <td>{snap.code_churn}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </>
          ) : (
            <p className="card-meta">
              Aún no hay snapshots capturados. Ejecuta una sincronización con Azure DevOps.
            </p>
          )}
        </>
      )}
    </div>
  );
}
