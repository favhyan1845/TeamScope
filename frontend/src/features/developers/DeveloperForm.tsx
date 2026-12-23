import { type FormEvent } from "react";

export interface DeveloperFormState {
  name: string;
  email: string;
  azure_devops_id: string;
  role: string;
  active: boolean;
}

export const EMPTY_DEVELOPER_FORM: DeveloperFormState = {
  name: "",
  email: "",
  azure_devops_id: "",
  role: "",
  active: true,
};

interface DeveloperFormProps {
  form: DeveloperFormState;
  editing: boolean;
  saving: boolean;
  onChange: (next: DeveloperFormState) => void;
  onSubmit: (event: FormEvent<HTMLFormElement>) => void;
  onCancel: () => void;
}

export function DeveloperForm({
  form,
  editing,
  saving,
  onChange,
  onSubmit,
  onCancel,
}: DeveloperFormProps) {
  return (
    <div className="panel">
      <h2>{editing ? "Editar desarrollador" : "Nuevo desarrollador"}</h2>
      <form className="form-grid" onSubmit={onSubmit}>
        <label className="field">
          <span>Nombre completo</span>
          <input
            type="text"
            required
            placeholder="Juan Pérez"
            value={form.name}
            onChange={(e) => onChange({ ...form, name: e.target.value })}
          />
        </label>

        <label className="field">
          <span>Correo electrónico</span>
          <input
            type="email"
            required
            placeholder="juan@empresa.com"
            value={form.email}
            onChange={(e) => onChange({ ...form, email: e.target.value })}
          />
        </label>

        <label className="field">
          <span>Azure DevOps ID</span>
          <input
            type="text"
            required
            placeholder="user-guid-de-azure"
            value={form.azure_devops_id}
            onChange={(e) =>
              onChange({ ...form, azure_devops_id: e.target.value })
            }
          />
        </label>

        <label className="field">
          <span>Rol</span>
          <input
            type="text"
            required
            placeholder="Backend Developer"
            value={form.role}
            onChange={(e) => onChange({ ...form, role: e.target.value })}
          />
        </label>

        {editing && (
          <label className="checkbox-field">
            <input
              type="checkbox"
              checked={form.active}
              onChange={(e) => onChange({ ...form, active: e.target.checked })}
            />
            <span>Activo</span>
          </label>
        )}

        <div className="form-actions">
          <button className="btn" type="submit" disabled={saving}>
            {saving
              ? "Guardando..."
              : editing
                ? "Guardar cambios"
                : "Crear desarrollador"}
          </button>
          {editing && (
            <button
              className="btn btn-secondary"
              type="button"
              onClick={onCancel}
            >
              Cancelar
            </button>
          )}
        </div>
      </form>
    </div>
  );
}
