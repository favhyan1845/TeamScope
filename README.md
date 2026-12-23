# TeamScope / DevPulse

Visibilidad completa del equipo: sistema de gestión de equipos de desarrollo con medición de KPIs conectado a Azure DevOps.

## Estado actual: Fase 1 (Setup)

- Arquitectura hexagonal en el backend (`domain`, `application`, `infrastructure`, `interfaces`, `core`).
- Backend FastAPI con conexión a MongoDB (Motor async) y endpoint de salud `GET /api/health`.
- Contratos de rutas listos para las próximas fases (`/api/developers`, `/api/projects`, `/api/kpis`).
- Frontend base con Vite + React + TypeScript conectado al estado del backend y MongoDB.
- Orquestación completa con Docker Compose (`mongo`, `backend`, `frontend`).

## Estructura del proyecto

```text
.
├── backend/
│   └── app/
│       ├── core/             # Configuración y contenedor de dependencias (DI)
│       ├── domain/           # Entidades, puertos (interfaces) y servicios puros
│       ├── application/      # Casos de uso
│       ├── infrastructure/   # MongoDB (adaptadores) y cliente Azure DevOps
│       ├── interfaces/       # Rutas FastAPI, DTOs Pydantic y scheduler
│       └── main.py
├── frontend/
│   └── src/
│       ├── features/         # developers, projects, dashboard
│       ├── services/api.ts   # Cliente HTTP al backend
│       └── App.tsx
├── docker-compose.yml
└── .env.example
```

## Inicio rápido con Docker Compose

1. Copiar variables de entorno (opcional para Fase 1, ya existen valores por defecto):

```bash
cp .env.example .env
```

2. Levantar los servicios:

```bash
docker compose up --build
```

3. Accesos:
   - Frontend: http://localhost:5173
   - Backend API / Docs: http://localhost:8000/docs
   - Health check (incluye ping a MongoDB): http://localhost:8000/api/health
   - MongoDB: `mongodb://localhost:27017`

## Variables de entorno

| Variable | Descripción | Valor por defecto |
| --- | --- | --- |
| `MONGO_URI` | Cadena de conexión a MongoDB | `mongodb://mongo:27017` |
| `MONGO_DB_NAME` | Nombre de la base de datos | `devpulse` |
| `CORS_ORIGINS` | Orígenes permitidos (separados por coma) | `http://localhost:5173,http://127.0.0.1:5173` |
| `AZURE_DEVOPS_ORG` | Organización de Azure DevOps (Fase 4) | `mi-organizacion` |
| `AZURE_DEVOPS_PAT` | Personal Access Token de Azure DevOps (Fase 4) | _(vacío)_ |
| `SYNC_ENABLED` | Activar sincronización periódica (Fase 7) | `false` |
| `SYNC_INTERVAL_HOURS` | Intervalo de sincronización en horas (Fase 7) | `6` |
| `VITE_API_BASE_URL` | URL base del API consumida por el frontend | `http://localhost:8000/api` |

## Pruebas locales del backend

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
pytest
```

## Compilación local del frontend

```bash
cd frontend
npm install
npm run build
```

