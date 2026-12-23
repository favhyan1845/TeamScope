import { type Developer } from "../../services/api";

interface DevelopersTableProps {
  developers: Developer[];
  loading: boolean;
  onEdit: (dev: Developer) => void;
  onDelete: (dev: Developer) => void;
}

export function DevelopersTable({
  developers,
  loading,
  onEdit,
  onDelete,
}: DevelopersTableProps) {
  if (loading) {
    return <p className="card-meta">Cargando desarrolladores...</p>;
  }
  if (developers.length === 0) {
    return <p className="card-meta">No hay desarrolladores para mostrar.</p>;
  }

  return (
    <div className="table-wrap">
      <table className="data-table">
        <thead>
          <tr>
            <th>Nombre</th>
            <th>Email</th>
            <th>Azure DevOps ID</th>
            <th>Rol</th>
            <th>Estado</th>
            <th>Acciones</th>
          </tr>
        </thead>
        <tbody>
          {developers.map((dev) => (
            <tr key={dev.id}>
              <td>{dev.name}</td>
              <td>{dev.email}</td>
              <td>
                <code>{dev.azure_devops_id}</code>
              </td>
              <td>{dev.role}</td>
              <td>
                <span
                  className={`badge ${dev.active ? "badge-ok" : "badge-muted"}`}
                >
                  {dev.active ? "Activo" : "Inactivo"}
                </span>
              </td>
              <td>
                <div className="row-actions">
                  <button
                    type="button"
                    className="btn-link"
                    onClick={() => onEdit(dev)}
                  >
                    Editar
                  </button>
                  {dev.active && (
                    <button
                      type="button"
                      className="btn-link btn-link-danger"
                      onClick={() => onDelete(dev)}
                    >
                      Desactivar
                    </button>
                  )}
                </div>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
