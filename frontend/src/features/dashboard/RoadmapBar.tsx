const PHASES = [
  { name: "1. Setup", status: "done" },
  { name: "2. Developers", status: "done" },
  { name: "3. Projects", status: "done" },
  { name: "4. Azure DevOps", status: "done" },
  { name: "5. KPIs API", status: "done" },
  { name: "6. Dashboard", status: "done" },
  { name: "7. Scheduler", status: "next" },
  { name: "8. Testing E2E", status: "pending" },
] as const;

export function RoadmapBar() {
  return (
    <div className="panel">
      <h2>Hoja de ruta</h2>
      <div className="phase-chips">
        {PHASES.map((phase) => (
          <span
            key={phase.name}
            className={`badge ${
              phase.status === "done"
                ? "badge-ok"
                : phase.status === "next"
                  ? "badge-info"
                  : "badge-muted"
            }`}
          >
            {phase.name}
          </span>
        ))}
      </div>
    </div>
  );
}
