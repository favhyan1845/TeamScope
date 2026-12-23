# TeamScope / DevPulse

Visibilidad completa del equipo: sistema de gestión de equipos de desarrollo con medición de KPIs conectado a Azure DevOps.

## Estado actual: v1.0.0 (Fases 1–8 completadas)

- Arquitectura hexagonal estricta en el backend (`domain`, `application`, `infrastructure`, `interfaces`, `core`), verificada con tests automáticos de dependencias.
- CRUD completo de desarrolladores (`/api/developers`) con validación, unicidad de `email` y `azure_devops_id`, filtros y soft delete.
- CRUD completo de proyectos (`/api/projects`) con vínculo único `azure_organization/azure_project`, asignación bidireccional de desarrolladores y limpieza en cascada al eliminar.
- Adaptador Azure DevOps REST API (`api-version=7.1`, Basic Auth con PAT, multi-repositorio y lotes WIQL de hasta 200 work items) + extractor de KPIs con fallback por email para commits.
- Snapshots KPI en MongoDB (`kpi_snapshots`), cálculo sin doble conteo (`latest_per_pair`), sincronización manual (`POST /api/kpis/sync`) y dashboard global.
- Frontend Vite + React + TypeScript con Dashboard interactivo (tarjetas KPI, gráficas de barras por desarrollador/proyecto, tendencia histórica en SVG y botón manual de sincronización) + CRUDs de desarrolladores y proyectos.
- Sincronización automática periódica con APScheduler (`AsyncIOScheduler`) configurable por variables de entorno.
- Suite de pruebas unitarias, de repositorio, de API, de arquitectura y flujo E2E.

## Endpoints principales

| Módulo | Método | Ruta | Descripción |
| --- | --- | --- | --- |
| Health | `GET` | `/api/health` | Estado de API, MongoDB, Azure DevOps y scheduler |
| Developers | `POST` | `/api/developers` | Crear desarrollador |
| Developers | `GET` | `/api/developers` | Listar (`active_only`, `role`, `search`) |
| Developers | `GET` | `/api/developers/{id}` | Obtener uno |
| Developers | `PUT` | `/api/developers/{id}` | Actualizar |
| Developers | `DELETE` | `/api/developers/{id}` | Soft delete |
| Projects | `POST` | `/api/projects` | Crear proyecto vinculado a Azure DevOps |
| Projects | `GET` | `/api/projects` | Listar (`search`) |
| Projects | `GET` | `/api/projects/{id}` | Obtener uno |
| Projects | `PUT` | `/api/projects/{id}` | Actualizar |
| Projects | `DELETE` | `/api/projects/{id}` | Eliminar (limpia `project_ids`) |
| Projects | `POST` | `/api/projects/{id}/developers/{dev_id}` | Asignar desarrollador |
| Projects | `DELETE` | `/api/projects/{id}/developers/{dev_id}` | Desasignar desarrollador |
| KPIs | `POST` | `/api/kpis/sync` | Sincronización manual (`project_id` opcional) |
| KPIs | `GET` | `/api/kpis/developers/{id}` | KPIs e historial de un desarrollador |
| KPIs | `GET` | `/api/kpis/projects/{id}` | KPIs e historial de un proyecto |
| KPIs | `GET` | `/api/kpis/dashboard` | Resumen global |

## Inicio rápido con Docker Compose

```bash
cp .env.example .env
# Configurar AZURE_DEVOPS_ORG y AZURE_DEVOPS_PAT si deseas sincronización real
docker compose up --build
```

Accesos:
- Frontend: http://localhost:5173
- Backend API / Docs: http://localhost:8000/docs
- Health check: http://localhost:8000/api/health
- MongoDB: `mongodb://localhost:27017`

## Pruebas y compilación

Backend (pytest):
```bash
cd backend
pytest -v
```

Frontend (Node test runner + TypeScript + Vite):
```bash
cd frontend
npm test
npm run build
```

## Variables de entorno

| Variable | Descripción | Valor por defecto |
| --- | --- | --- |
| `MONGO_URI` | Cadena de conexión a MongoDB | `mongodb://mongo:27017` |
| `MONGO_DB_NAME` | Nombre de la base de datos | `devpulse` |
| `CORS_ORIGINS` | Orígenes permitidos (separados por coma) | `http://localhost:5173,http://127.0.0.1:5173` |
| `AZURE_DEVOPS_ORG` | Organización de Azure DevOps | _(vacío)_ |
| `AZURE_DEVOPS_PAT` | Personal Access Token de Azure DevOps | _(vacío)_ |
| `SYNC_ENABLED` | Activar sincronización periódica | `false` |
| `SYNC_INTERVAL_HOURS` | Intervalo de sincronización en horas | `6` |
| `VITE_API_BASE_URL` | URL base del API consumida por el frontend | `http://localhost:8000/api` |

