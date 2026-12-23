export function DevelopersPage() {
  return (
    <section className="page">
      <div className="page-header">
        <div>
          <h1>Desarrolladores</h1>
          <p className="subtitle">Módulo reservado para la Fase 2 (CRUD Developers).</p>
        </div>
        <span className="badge badge-info">Próximamente</span>
      </div>
      <div className="panel">
        <h2>Endpoints preparados en el backend</h2>
        <ul className="endpoint-list">
          <li><code>POST /api/developers</code> — Crear desarrollador</li>
          <li><code>GET /api/developers</code> — Listar desarrolladores</li>
          <li><code>GET /api/developers/{"{id}"}</code> — Obtener detalle</li>
          <li><code>PUT /api/developers/{"{id}"}</code> — Actualizar desarrollador</li>
          <li><code>DELETE /api/developers/{"{id}"}</code> — Soft delete</li>
        </ul>
      </div>
    </section>
  );
}
