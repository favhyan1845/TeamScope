import { computeBarWidth, getMaxValue } from "./kpiHelpers";

export interface BarChartRow {
  id: string;
  label: string;
  subtitle: string;
  value: number;
}

interface MetricBarChartProps {
  title: string;
  rows: BarChartRow[];
  metricLabel: string;
  color: string;
  emptyMessage: string;
  onSelect?: (id: string) => void;
}

export function MetricBarChart({
  title,
  rows,
  metricLabel,
  color,
  emptyMessage,
  onSelect,
}: MetricBarChartProps) {
  const maxValue = getMaxValue(rows.map((r) => r.value));

  return (
    <div className="panel">
      <div className="toolbar">
        <h2>{title}</h2>
        <span className="badge badge-muted">{metricLabel}</span>
      </div>

      {rows.length === 0 ? (
        <p className="card-meta">{emptyMessage}</p>
      ) : (
        <ul className="chart-list">
          {rows.map((row) => {
            const width = computeBarWidth(row.value, maxValue);
            return (
              <li key={row.id} className="chart-row">
                <button
                  type="button"
                  className="chart-row-btn"
                  onClick={() => onSelect?.(row.id)}
                  disabled={!onSelect}
                >
                  <div className="chart-row-meta">
                    <div>
                      <strong>{row.label}</strong>
                      <span className="chart-sub">{row.subtitle}</span>
                    </div>
                    <span className="chart-value">{row.value}</span>
                  </div>
                  <div className="bar-track" aria-hidden="true">
                    <div
                      className="bar-fill"
                      style={{ width: `${width}%`, backgroundColor: color }}
                    />
                  </div>
                </button>
              </li>
            );
          })}
        </ul>
      )}
    </div>
  );
}
