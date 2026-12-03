# VetGest 🐾 — Sistema de Gestión Veterinaria Municipal

**Colbún, Región del Maule — Chile**

Sistema web para la gestión integral de la veterinaria municipal, diseñado bajo
principios de Clean Architecture, SOLID y buenas prácticas de desarrollo
profesional. MVP desplegado de forma **nativa** (sin Docker).

---

## Stack Tecnológico

| Capa | Tecnología |
|------|-----------|
| Backend | Python 3.12 + FastAPI + SQLAlchemy 2.0 (async) |
| Frontend | React 18 + TypeScript + Vite + Tailwind CSS |
| Base de Datos | PostgreSQL 16 |
| Autenticación | JWT (access + refresh tokens) |
| Migraciones | Alembic |
| Tests | pytest + pytest-asyncio |
| Validación RUT/Email/Teléfono | Validadores propios (Chile) |

## Requisitos

- **Python 3.12+**
- **Node.js 20+**
- **PostgreSQL 16** (servicio local o remoto)

> No se requiere Docker, Nginx ni WeasyPrint. El sistema corre de forma nativa.

## Inicio Rápido (Desarrollo)

### 1. Preparar la base de datos

Crear la base y el usuario en PostgreSQL:

```sql
CREATE DATABASE vetgest_db;
CREATE USER vetgest WITH PASSWORD 'vetgest_pass';
GRANT ALL PRIVILEGES ON DATABASE vetgest_db TO vetgest;
```

### 2. Configurar el backend

```powershell
cd backend

# 1. Variables de entorno
Copy-Item .env.example .env
# Editar .env con SECRET_KEY y credenciales reales de PostgreSQL

# 2. Entorno virtual e instalación de dependencias
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt

# 3. Migraciones
alembic upgrade head

# 4. Crear el primer administrador (idempotente)
python scripts/create_admin.py

# 5. Levantar API
uvicorn app.main:app --reload
```

### 3. Configurar el frontend

```powershell
# 6. Instalar dependencias
cd ..\frontend
npm install

# 7. Levantar frontend
npm run dev
```

### 4. Abrir

- Frontend: http://localhost:5173
- API Docs (Swagger): http://localhost:8000/docs
- Healthcheck: http://localhost:8000/api/health

## Scripts de Utilidad

Ubicados en `scripts/` (raíz del proyecto):

| Script | Descripción |
|--------|-------------|
| `configurar.ps1` | Genera `backend/.env` (setup inicial Windows) |
| `reset_pg_password.ps1` | Restablece la contraseña del usuario `vetgest` en PostgreSQL |
| `restaurar_pg_hba.ps1` | Restaura `pg_hba.conf` tras modificaciones |
| `scan_sql_injection.py` | Escanea el código en busca de posibles inyecciones SQL |

## Estructura del Proyecto

```
vetgest/
├── backend/
│   ├── app/
│   │   ├── api/           # Routers FastAPI
│   │   │   ├── auth.py        # login / refresh / me
│   │   │   ├── admin.py       # gestión de usuarios (admin)
│   │   │   ├── propietarios.py# propietarios + registro atómico
│   │   │   ├── mascotas.py
│   │   │   ├── atenciones.py
│   │   │   ├── inventario.py
│   │   │   └── reportes.py
│   │   ├── crud/          # Operaciones de base de datos (agnósticas)
│   │   ├── services/      # Lógica de negocio + transacciones atómicas
│   │   │   ├── propietario_service.py  # registro Propietario + Mascota
│   │   │   ├── atencion_service.py     # atención + descuento de stock
│   │   │   ├── usuario_service.py      # desactivación / actualización
│   │   │   ├── mascota_service.py
│   │   │   ├── producto_service.py
│   │   │   ├── reporte_service.py
│   │   │   └── pdf_service.py          # generación de recetas
│   │   ├── models/        # Modelos SQLAlchemy
│   │   │   ├── atencion.py
│   │   │   ├── mascota.py
│   │   │   ├── movimiento_stock.py
│   │   │   ├── producto.py
│   │   │   ├── propietario.py
│   │   │   └── usuario.py
│   │   ├── schemas/       # Schemas Pydantic (validación de payloads)
│   │   │   ├── atencion.py
│   │   │   ├── mascota.py
│   │   │   ├── movimiento_stock.py
│   │   │   ├── producto.py
│   │   │   ├── propietario.py
│   │   │   └── usuario.py
│   │   ├── utils/         # security (JWT/bcrypt), validators (RUT/phone)
│   │   ├── dependencies/  # auth (get_current_user, require_role)
│   │   ├── config.py      # Configuración centralizada (pydantic-settings)
│   │   ├── database.py    # Conexión PostgreSQL async
│   │   └── main.py        # Entry point FastAPI
│   ├── alembic/           # Migraciones versionadas
│   ├── tests/             # pytest (81 tests)
│   ├── scripts/
│   │   └── create_admin.py    # Bootstrap del primer administrador (idempotente)
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── components/    # Componentes React
│   │   ├── pages/         # Páginas por módulo (recepción/veterinaria/admin)
│   │   ├── services/      # API clients (Axios)
│   │   │   ├── adminService.ts
│   │   │   ├── api.ts
│   │   │   ├── atencionesService.ts
│   │   │   ├── authService.ts
│   │   │   ├── cacheService.ts
│   │   │   ├── inventarioService.ts
│   │   │   └── mascotasService.ts
│   │   ├── stores/        # Estado global (Zustand)
│   │   │   ├── authStore.ts
│   │   │   └── uiStore.ts
│   │   └── types/         # TypeScript interfaces
│   ├── package.json
│   └── vite.config.ts
├── scripts/               # Utilidades PowerShell/Python
└── README.md
```

## API Endpoints Principales

| Método | Ruta | Descripción |
|--------|------|-------------|
| POST | `/api/auth/login` | Iniciar sesión |
| POST | `/api/auth/refresh` | Refrescar token |
| GET | `/api/auth/me` | Usuario actual |
| GET/POST | `/api/propietarios` | Listar / crear propietario |
| POST | `/api/propietarios/con-mascota` | **Registro atómico Propietario + Mascota** |
| POST | `/api/propietarios/{id}/mascotas` | Crear mascota para propietario existente |
| GET | `/api/propietarios/{id}/mascotas` | Mascotas de un propietario |
| PATCH | `/api/propietarios/{id}` | Actualizar propietario |
| DELETE | `/api/propietarios/{id}` | Eliminar propietario |
| GET/POST | `/api/mascotas` | Listar / crear mascota |
| GET/POST | `/api/atenciones` | Listar / crear atención |
| GET/POST | `/api/inventario` | Productos y movimientos de stock |
| GET | `/api/reportes/dashboard` | KPIs del dashboard |
| GET | `/api/admin/usuarios` | Gestión de usuarios (solo admin) |

Documentación interactiva completa: http://localhost:8000/docs (Swagger UI)

## Seguridad

- **JWT** con access (30 min) y refresh (7 días) tokens firmados con HS256.
- **Roles**: `admin`, `veterinarian`, `assistant` — aplicados vía `require_role`.
- **Protección anti-auto-degradación**: un admin no puede bajarse su propio
  rol ni desactivarse a sí mismo vía `PATCH`/`DELETE /api/admin/usuarios/{id}`.
- **Validaciones atómicas**: el registro Propietario + Mascota verifica
  unicidad de RUT y microchip dentro de una sola transacción (rollback en error).

## Tests

```powershell
cd backend
.\.venv\Scripts\Activate.ps1
pytest -v
```

Actualmente **81 tests** cubriendo: validadores (RUT/teléfono/email), CRUD de
propietarios, registro atómico, validaciones de atenciones (cost/follow_up) y
protección de auto-degradación de admin.

## Crear administrador inicial

Para una base de datos nueva, ejecutar desde `backend/`:

```powershell
python scripts/create_admin.py
```

El script solicita email, nombre y contraseña de forma interactiva. Es
**idempotente**: si ya existe al menos un usuario con rol `admin`, avisa y
termina sin modificar nada.

## Licencia

Uso exclusivo para la Municipalidad de Colbún.
