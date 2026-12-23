import { useCallback, useEffect, useState, type FormEvent } from "react";
import {
  assignDeveloperToProject,
  createProject,
  deleteProject,
  listDevelopers,
  listProjects,
  unassignDeveloperFromProject,
  updateProject,
  type Developer,
  type Project,
} from "../../services/api";
import {
  EMPTY_PROJECT_FORM,
  ProjectForm,
  type ProjectFormState,
} from "./ProjectForm";
import { ProjectsTable } from "./ProjectsTable";
import { ProjectTeamPanel } from "./ProjectTeamPanel";

export function ProjectsPage() {
  const [projects, setProjects] = useState<Project[]>([]);
  const [developers, setDevelopers] = useState<Developer[]>([]);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [teamBusy, setTeamBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [feedback, setFeedback] = useState<string | null>(null);
  const [search, setSearch] = useState("");
  const [editingId, setEditingId] = useState<string | null>(null);
  const [selectedProjectId, setSelectedProjectId] = useState<string | null>(null);
  const [form, setForm] = useState<ProjectFormState>(EMPTY_PROJECT_FORM);

  const loadData = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const [projectsData, developersData] = await Promise.all([
        listProjects(search || undefined),
        listDevelopers({ active_only: false }),
      ]);
      setProjects(projectsData);
      setDevelopers(developersData);
    } catch (err) {
      setError(err instanceof Error ? err.message : "No se pudieron cargar los proyectos.");
    } finally {
      setLoading(false);
    }
  }, [search]);

  useEffect(() => {
    void loadData();
  }, [loadData]);

  const resetForm = () => {
    setEditingId(null);
    setForm(EMPTY_PROJECT_FORM);
  };

  const handleEdit = (project: Project) => {
    setFeedback(null);
    setError(null);
    setEditingId(project.id);
    setForm({
      name: project.name,
      azure_organization: project.azure_organization,
      azure_project: project.azure_project,
      description: project.description,
    });
  };

  const handleSubmit = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    setSaving(true);
    setError(null);
    setFeedback(null);
    try {
      if (editingId) {
        await updateProject(editingId, form);
        setFeedback("Proyecto actualizado correctamente.");
      } else {
        await createProject(form);
        setFeedback("Proyecto creado correctamente.");
      }
      resetForm();
      await loadData();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Error al guardar el proyecto.");
    } finally {
      setSaving(false);
    }
  };

  const handleDelete = async (project: Project) => {
    if (!window.confirm(`¿Eliminar el proyecto "${project.name}"?`)) {
      return;
    }
    setError(null);
    setFeedback(null);
    try {
      await deleteProject(project.id);
      setFeedback(`Proyecto "${project.name}" eliminado.`);
      if (editingId === project.id) resetForm();
      if (selectedProjectId === project.id) setSelectedProjectId(null);
      await loadData();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Error al eliminar el proyecto.");
    }
  };

  const handleTeamChange = async (
    action: "assign" | "unassign",
    projectId: string,
    developerId: string,
  ) => {
    setTeamBusy(true);
    setError(null);
    setFeedback(null);
    try {
      if (action === "assign") {
        await assignDeveloperToProject(projectId, developerId);
        setFeedback("Desarrollador asignado al proyecto.");
      } else {
        await unassignDeveloperFromProject(projectId, developerId);
        setFeedback("Desarrollador desasignado del proyecto.");
      }
      await loadData();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Error al actualizar el equipo.");
    } finally {
      setTeamBusy(false);
    }
  };

  const selectedProject = projects.find((p) => p.id === selectedProjectId) ?? null;

  return (
    <section className="page">
      <div className="page-header">
        <div>
          <h1>Proyectos</h1>
          <p className="subtitle">Gestión de proyectos y asignación de equipo (Fase 3).</p>
        </div>
        <button className="btn btn-secondary" type="button" onClick={() => void loadData()} disabled={loading}>
          {loading ? "Cargando..." : "Actualizar lista"}
        </button>
      </div>

      {error && <div className="alert alert-error"><strong>Error:</strong> {error}</div>}
      {feedback && <div className="alert alert-success">{feedback}</div>}

      <ProjectForm
        form={form}
        editing={editingId !== null}
        saving={saving}
        onChange={setForm}
        onSubmit={(e) => void handleSubmit(e)}
        onCancel={resetForm}
      />

      {selectedProject && (
        <ProjectTeamPanel
          project={selectedProject}
          developers={developers}
          busy={teamBusy}
          onAssign={(pId, dId) => void handleTeamChange("assign", pId, dId)}
          onUnassign={(pId, dId) => void handleTeamChange("unassign", pId, dId)}
          onClose={() => setSelectedProjectId(null)}
        />
      )}

      <div className="panel">
        <div className="toolbar">
          <h2>Proyectos ({projects.length})</h2>
          <div className="toolbar-controls">
            <input
              type="search"
              placeholder="Buscar proyecto u organización..."
              value={search}
              onChange={(e) => setSearch(e.target.value)}
            />
          </div>
        </div>

        <ProjectsTable
          projects={projects}
          loading={loading}
          onManageTeam={(project) => setSelectedProjectId(project.id)}
          onEdit={handleEdit}
          onDelete={(project) => void handleDelete(project)}
        />
      </div>
    </section>
  );
}

