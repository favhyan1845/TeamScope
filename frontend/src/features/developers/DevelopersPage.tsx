import { useCallback, useEffect, useState, type FormEvent } from "react";
import {
  createDeveloper,
  deleteDeveloper,
  listDevelopers,
  updateDeveloper,
  type Developer,
} from "../../services/api";
import {
  DeveloperForm,
  EMPTY_DEVELOPER_FORM,
  type DeveloperFormState,
} from "./DeveloperForm";
import { DevelopersTable } from "./DevelopersTable";

export function DevelopersPage() {
  const [developers, setDevelopers] = useState<Developer[]>([]);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [feedback, setFeedback] = useState<string | null>(null);
  const [search, setSearch] = useState("");
  const [roleFilter, setRoleFilter] = useState("");
  const [showInactive, setShowInactive] = useState(false);
  const [editingId, setEditingId] = useState<string | null>(null);
  const [form, setForm] = useState<DeveloperFormState>(EMPTY_DEVELOPER_FORM);

  const loadDevelopers = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const data = await listDevelopers({
        active_only: !showInactive,
        role: roleFilter || undefined,
        search: search || undefined,
      });
      setDevelopers(data);
    } catch (err) {
      setError(
        err instanceof Error ? err.message : "No se pudieron cargar los desarrolladores.",
      );
    } finally {
      setLoading(false);
    }
  }, [roleFilter, search, showInactive]);

  useEffect(() => {
    void loadDevelopers();
  }, [loadDevelopers]);

  const resetForm = () => {
    setEditingId(null);
    setForm(EMPTY_DEVELOPER_FORM);
  };

  const handleEdit = (dev: Developer) => {
    setFeedback(null);
    setError(null);
    setEditingId(dev.id);
    setForm({
      name: dev.name,
      email: dev.email,
      azure_devops_id: dev.azure_devops_id,
      role: dev.role,
      active: dev.active,
    });
  };

  const handleSubmit = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    setSaving(true);
    setError(null);
    setFeedback(null);
    try {
      if (editingId) {
        await updateDeveloper(editingId, {
          name: form.name,
          email: form.email,
          azure_devops_id: form.azure_devops_id,
          role: form.role,
          active: form.active,
        });
        setFeedback("Desarrollador actualizado correctamente.");
      } else {
        await createDeveloper({
          name: form.name,
          email: form.email,
          azure_devops_id: form.azure_devops_id,
          role: form.role,
        });
        setFeedback("Desarrollador creado correctamente.");
      }
      resetForm();
      await loadDevelopers();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Error al guardar el desarrollador.");
    } finally {
      setSaving(false);
    }
  };

  const handleDelete = async (dev: Developer) => {
    if (!window.confirm(`¿Desactivar a ${dev.name}?`)) {
      return;
    }
    setError(null);
    setFeedback(null);
    try {
      await deleteDeveloper(dev.id);
      setFeedback(`Desarrollador "${dev.name}" desactivado.`);
      if (editingId === dev.id) {
        resetForm();
      }
      await loadDevelopers();
    } catch (err) {
      setError(
        err instanceof Error ? err.message : "Error al desactivar el desarrollador.",
      );
    }
  };

  return (
    <section className="page">
      <div className="page-header">
        <div>
          <h1>Desarrolladores</h1>
          <p className="subtitle">Gestión CRUD vinculada a Azure DevOps (Fase 2).</p>
        </div>
        <button
          className="btn btn-secondary"
          type="button"
          onClick={() => void loadDevelopers()}
          disabled={loading}
        >
          {loading ? "Cargando..." : "Actualizar lista"}
        </button>
      </div>

      {error && (
        <div className="alert alert-error">
          <strong>Error:</strong> {error}
        </div>
      )}
      {feedback && <div className="alert alert-success">{feedback}</div>}

      <DeveloperForm
        form={form}
        editing={editingId !== null}
        saving={saving}
        onChange={setForm}
        onSubmit={(e) => void handleSubmit(e)}
        onCancel={resetForm}
      />

      <div className="panel">
        <div className="toolbar">
          <h2>Equipo ({developers.length})</h2>
          <div className="toolbar-controls">
            <input
              type="search"
              placeholder="Buscar nombre, email o Azure ID..."
              value={search}
              onChange={(e) => setSearch(e.target.value)}
            />
            <input
              type="text"
              placeholder="Filtrar por rol..."
              value={roleFilter}
              onChange={(e) => setRoleFilter(e.target.value)}
            />
            <label className="checkbox-field">
              <input
                type="checkbox"
                checked={showInactive}
                onChange={(e) => setShowInactive(e.target.checked)}
              />
              <span>Incluir inactivos</span>
            </label>
          </div>
        </div>

        <DevelopersTable
          developers={developers}
          loading={loading}
          onEdit={handleEdit}
          onDelete={(dev) => void handleDelete(dev)}
        />
      </div>
    </section>
  );
}

