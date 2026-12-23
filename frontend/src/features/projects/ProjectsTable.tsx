import { type Project } from "../../services/api";

interface ProjectsTableProps {
  projects: Project[];
  loading: boolean;
  onManageTeam: (project: Project) => void;
  onEdit: (project: Project) => void;
  onDelete: (project: Project) => void;
}

export function ProjectsTable({
  projects,
  loading,
  onManageTeam,
  onEdit,
  onDelete,
}: ProjectsTableProps) {
  if (loading) {
    return <p className="card-meta">Cargando proyectos...</p>;
  }
  if (projects.length === 0) {
    return <p className="card-meta">No hay proyectos registrados.</p>;
  }

  return (
    <div className="table-wrap">
      <table className="data-table">
        <thead>
          <tr>
            <th>Nombre</th>
            <th>Azure DevOps</th>
            <th>Equipo</th>
            <th>Descripción</th>
            <th>Acciones</th>
          </tr>
        </thead>
        <tbody>
          {projects.map((project) => (
            <tr key={project.id}>
              <td>{project.name}</td>
              <td>
                <code>
                  {project.azure_organization}/{project.azure_project}
                </code>
              </td>
              <td>{project.developer_ids.length} dev(s)</td>
              <td>{project.description || "—"}</td>
              <td>
                <div className="row-actions">
                  <button
                    type="button"
                    className="btn-link"
                    onClick={() => onManageTeam(project)}
                  >
                    Equipo
                  </button>
                  <button
                    type="button"
                    className="btn-link"
                    onClick={() => onEdit(project)}
                  >
                    Editar
                  </button>
                  <button
                    type="button"
                    className="btn-link btn-link-danger"
                    onClick={() => onDelete(project)}
                  >
                    Eliminar
                  </button>
                </div>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
