export type MetricKey =
  | "commits"
  | "prs_merged"
  | "work_items_completed"
  | "bugs_closed"
  | "code_churn";

export interface MetricOption {
  key: MetricKey;
  label: string;
  color: string;
}

export const METRIC_OPTIONS: MetricOption[] = [
  { key: "work_items_completed", label: "Work Items", color: "#2563eb" },
  { key: "commits", label: "Commits", color: "#0f766e" },
  { key: "prs_merged", label: "PRs Mergeados", color: "#7c3aed" },
  { key: "bugs_closed", label: "Bugs Cerrados", color: "#dc2626" },
  { key: "code_churn", label: "Code Churn", color: "#d97706" },
];

export function formatPercent(rate: number): string {
  const clamped = Math.max(0, Math.min(1, Number.isFinite(rate) ? rate : 0));
  return `${Math.round(clamped * 100)}%`;
}

export function computeBarWidth(value: number, maxValue: number): number {
  if (maxValue <= 0 || value <= 0) {
    return 0;
  }
  return Math.min(100, Math.round((value / maxValue) * 100));
}

export function getMaxValue(values: number[]): number {
  if (values.length === 0) {
    return 0;
  }
  return Math.max(0, ...values);
}

export function formatTimestamp(iso: string | null): string {
  if (!iso) {
    return "Sin sincronizar";
  }
  const date = new Date(iso);
  if (Number.isNaN(date.getTime())) {
    return "Fecha inválida";
  }
  return date.toLocaleString("es-ES", {
    dateStyle: "medium",
    timeStyle: "short",
  });
}
