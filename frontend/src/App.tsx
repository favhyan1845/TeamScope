import { useState } from "react";
import { DashboardPage } from "./features/dashboard/DashboardPage";
import { DevelopersPage } from "./features/developers/DevelopersPage";
import { ProjectsPage } from "./features/projects/ProjectsPage";

type ViewKey = "dashboard" | "developers" | "projects";

const NAV_ITEMS: { key: ViewKey; label: string }[] = [
  { key: "dashboard", label: "Dashboard" },
  { key: "developers", label: "Desarrolladores" },
  { key: "projects", label: "Proyectos" },
];

export default function App() {
  const [activeView, setActiveView] = useState<ViewKey>("dashboard");

  return (
    <div className="app-shell">
      <aside className="sidebar">
        <div className="brand">
          <div className="brand-title">DevPulse</div>
          <div className="brand-sub">TeamScope · Fase 1</div>
        </div>
        <nav className="nav">
          {NAV_ITEMS.map((item) => (
            <button
              key={item.key}
              type="button"
              className={`nav-item ${activeView === item.key ? "active" : ""}`}
              onClick={() => setActiveView(item.key)}
            >
              {item.label}
            </button>
          ))}
        </nav>
      </aside>

      <main className="content">
        {activeView === "dashboard" && <DashboardPage />}
        {activeView === "developers" && <DevelopersPage />}
        {activeView === "projects" && <ProjectsPage />}
      </main>
    </div>
  );
}
