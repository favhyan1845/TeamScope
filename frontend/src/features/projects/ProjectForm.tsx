import { type FormEvent } from "react";

export interface ProjectFormState {
  name: string;
  azure_organization: string;
  azure_project: string;
  description: string;
}

export const EMPTY_PROJECT_FORM: ProjectFormState = {
  name: "",
  azure_organization: "",
  azure_project: "",
  description: "",
};

interface ProjectFormProps {
  form: ProjectFormState;
  editing: boolean;
  saving: boolean;
  onChange: (next: ProjectFormState) => void;
  onSubmit: (event: FormEvent<HTMLFormElement>) => void;
  onCancel: () => void;
}

export function ProjectForm({
  form,
  editing,
  saving,
  onChange,
  onSubmit,
  onCancel,
}: ProjectFormProps) {
  return (
    <div className="panel">
      <h2>{editing ? "Editar proyecto" : "Nuevo proyecto"}</h2>
      <form className="form-grid" onSubmit={onSubmit}>
        <label className="field">
          <span>Nombre del proyecto</span>
          <input
            type="text"
            required
            placeholder="Sistema de Ventas"
            value={form.name}
            onChange={(e) => onChange({ ...form, name: e.target.value })}
          />
        </label>

        <label className="field">
          <span>Organización Azure DevOps</span>
          <input
            type="text"
            required
            placeholder="mi-org"
            value={form.azure_organization}
            onChange={(e) =>
              onChange({ ...form, azure_organization: e.target.value })
            }
          />
        </label>

        <label className="field">
          <span>Proyecto en Azure DevOps</span>
          <input
            type="text"
            required
            placeholder="MiProyectoAzure"
            value={form.azure_project}
            onChange={(e) =>
              onChange({ ...form, azure_project: e.target.value })
            }
          />
        </label>

        <label className="field">
          <span>Descripción</span>
          <input
            type="text"
            placeholder="Descripción breve del proyecto"
            value={form.description}
            onChange={(e) => onChange({ ...form, description: e.target.value })}
          />
        </label>

        <div className="form-actions">
          <button className="btn" type="submit" disabled={saving}>
            {saving
              ? "Guardando..."
              : editing
                ? "Guardar cambios"
                : "Crear proyecto"}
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
