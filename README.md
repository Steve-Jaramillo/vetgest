# VetGest 🐾 — Sistema de Gestión Veterinaria Municipal

**Colbún, Región del Maule — Chile**

Sistema web para la gestión integral de la veterinaria municipal, diseñado bajo principios de Clean Architecture, SOLID y buenas prácticas de desarrollo profesional.

---

## Stack Tecnológico

| Capa | Tecnología |
|------|-----------|
| Backend | Python 3.12 + FastAPI + SQLAlchemy 2.0 |
| Frontend | React 18 + TypeScript + Vite + Tailwind CSS |
| Base de Datos | PostgreSQL 16 |
| Autenticación | JWT (access + refresh tokens) |
| PDF | WeasyPrint + Jinja2 |
| Contenedor | Docker + Docker Compose |
| Proxy | Nginx (TLS, rate limiting) |

## Requisitos

- Python 3.12+
- Node.js 20+
- PostgreSQL 16
- Docker + Docker Compose (opcional)

## Inicio Rápido (Desarrollo)

### 1. Clonar y configurar

```bash
git clone <repo-url> vetgest
cd vetgest
cp .env .env.local   # editar con datos locales
```

### 2. Backend

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate     # Windows
# source .venv/bin/activate  # Linux/Mac
pip install -r requirements.txt
alembic upgrade head
python -m backend.seed
uvicorn app.main:app --reload
```

### 3. Frontend

```bash
cd frontend
npm install
npm run dev
```

### 4. Abrir

- Frontend: http://localhost:5173
- API Docs: http://localhost:8000/docs
- Admin: admin@vetgest.cl / Admin123!

## Despliegue (Producción)

### Docker Compose (recomendado)

```bash
# 1. Configurar variables de producción
cp .env .env.production
# Editar SECRET_KEY, DB_PASSWORD, etc.

# 2. Construir y levantar
docker compose build
docker compose up -d

# 3. Ejecutar migraciones
docker compose exec backend alembic upgrade head

# 4. Seed (solo primera vez)
docker compose exec backend python -m backend.seed

# 5. Verificar
curl http://localhost:8000/api/health
```

### Manual (VPS sin Docker)

```bash
# Backend
cd backend
.venv/bin/uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 4

# Frontend
cd frontend
npm run build
# Servir dist/ con Nginx (ver deployment/nginx/vetgest.conf)

# Servicio systemd
sudo cp deployment/systemd/vetgest-api.service /etc/systemd/system/
sudo systemctl enable --now vetgest-api
```

## Estructura del Proyecto

```
vetgest/
├── backend/
│   ├── app/
│   │   ├── api/           # Rutas FastAPI
│   │   ├── crud/          # Operaciones de base de datos
│   │   ├── models/        # Modelos SQLAlchemy
│   │   ├── schemas/       # Schemas Pydantic (validación)
│   │   ├── utils/         # Seguridad, PDF, validadores
│   │   ├── dependencies/  # Auth, DB session
│   │   ├── config.py      # Configuración centralizada
│   │   ├── database.py    # Conexión PostgreSQL async
│   │   └── main.py        # Entry point FastAPI
│   ├── alembic/           # Migraciones
│   ├── seed.py            # Datos de prueba
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── components/    # Componentes React
│   │   ├── pages/         # Páginas por módulo
│   │   ├── services/      # API clients (Axios)
│   │   ├── stores/        # Estado global (Zustand)
│   │   ├── types/         # TypeScript interfaces
│   │   ├── App.tsx        # Router principal
│   │   └── main.tsx       # Entry point
│   ├── package.json
│   └── vite.config.ts
├── deployment/
│   ├── nginx/             # Configuración Nginx
│   ├── systemd/           # Servicio systemd
│   └── backup/            # Script de backup
├── docker-compose.yml
└── README.md
```

## API Endpoints Principales

| Método | Ruta | Descripción |
|--------|------|-------------|
| POST | `/api/auth/login` | Iniciar sesión |
| GET | `/api/auth/me` | Usuario actual |
| GET/POST | `/api/propietarios` | CRUD propietarios |
| GET/POST | `/api/mascotas` | CRUD mascotas |
| GET/POST | `/api/atenciones` | CRUD atenciones |
| GET/POST | `/api/inventario` | CRUD inventario |
| GET | `/api/reportes/dashboard` | Dashboard KPIs |

Documentación completa: http://localhost:8000/docs (Swagger UI)

## Usuarios de Prueba (Seed)

| Email | Contraseña | Rol |
|-------|-----------|-----|
| admin@vetgest.cl | Admin123! | Administrador |
| vet@vetgest.cl | Vet123! | Veterinario |
| asistente@vetgest.cl | Asistente123! | Asistente |

## Licencia

Uso exclusivo para la Municipalidad de Colbún.
