export function ProjectsPage() {
  return (
    <section className="page">
      <div className="page-header">
        <div>
          <h1>Proyectos</h1>
          <p className="subtitle">Módulo reservado para la Fase 3 (CRUD Projects).</p>
        </div>
        <span className="badge badge-info">Próximamente</span>
      </div>
      <div className="panel">
        <h2>Endpoints preparados en el backend</h2>
        <ul className="endpoint-list">
          <li><code>POST /api/projects</code> — Crear proyecto vinculado a Azure DevOps</li>
          <li><code>GET /api/projects</code> — Listar proyectos</li>
          <li><code>GET /api/projects/{"{id}"}</code> — Obtener detalle</li>
          <li><code>PUT /api/projects/{"{id}"}</code> — Actualizar proyecto</li>
          <li><code>DELETE /api/projects/{"{id}"}</code> — Eliminar proyecto</li>
          <li><code>POST /api/projects/{"{id}"}/developers/{"{dev_id}"}</code> — Asignar dev</li>
          <li><code>DELETE /api/projects/{"{id}"}/developers/{"{dev_id}"}</code> — Desasignar dev</li>
        </ul>
      </div>
    </section>
  );
}
