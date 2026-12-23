import { useState } from "react";
import { type Developer, type Project } from "../../services/api";

interface ProjectTeamPanelProps {
  project: Project;
  developers: Developer[];
  busy: boolean;
  onAssign: (projectId: string, developerId: string) => void;
  onUnassign: (projectId: string, developerId: string) => void;
  onClose: () => void;
}

export function ProjectTeamPanel({
  project,
  developers,
  busy,
  onAssign,
  onUnassign,
  onClose,
}: ProjectTeamPanelProps) {
  const [selectedDevId, setSelectedDevId] = useState("");

  const assigned = developers.filter((dev) =>
    project.developer_ids.includes(dev.id),
  );
  const available = developers.filter(
    (dev) => dev.active && !project.developer_ids.includes(dev.id),
  );

  const handleAssign = () => {
    if (!selectedDevId) {
      return;
    }
    onAssign(project.id, selectedDevId);
    setSelectedDevId("");
  };

  return (
    <div className="panel">
      <div className="toolbar">
        <div>
          <h2>Equipo de {project.name}</h2>
          <p className="card-meta">
            Azure: <code>{project.azure_organization}/{project.azure_project}</code>
          </p>
        </div>
        <button className="btn btn-secondary" type="button" onClick={onClose}>
          Cerrar
        </button>
      </div>

      <div className="toolbar-controls" style={{ marginBottom: "1rem" }}>
        <select
          className="select-input"
          value={selectedDevId}
          onChange={(e) => setSelectedDevId(e.target.value)}
          disabled={busy || available.length === 0}
        >
          <option value="">
            {available.length === 0
              ? "No hay desarrolladores disponibles"
              : "Seleccionar desarrollador..."}
          </option>
          {available.map((dev) => (
            <option key={dev.id} value={dev.id}>
              {dev.name} ({dev.role})
            </option>
          ))}
        </select>
        <button
          className="btn"
          type="button"
          onClick={handleAssign}
          disabled={busy || !selectedDevId}
        >
          Asignar
        </button>
      </div>

      {assigned.length === 0 ? (
        <p className="card-meta">Aún no hay desarrolladores asignados.</p>
      ) : (
        <ul className="roadmap-list">
          {assigned.map((dev) => (
            <li key={dev.id} className="roadmap-item">
              <div>
                <strong>{dev.name}</strong>
                <p>
                  {dev.role} · {dev.email}
                </p>
              </div>
              <button
                type="button"
                className="btn-link btn-link-danger"
                disabled={busy}
                onClick={() => onUnassign(project.id, dev.id)}
              >
                Desasignar
              </button>
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}
