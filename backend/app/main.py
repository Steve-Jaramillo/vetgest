import asyncio
import sys
import os
from pathlib import Path
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from starlette.middleware.trustedhost import TrustedHostMiddleware
from starlette.middleware.httpsredirect import HTTPSRedirectMiddleware

from app.config import get_settings
from app.database import engine
from app.rate_limit import limiter
from app.api import auth, admin, propietarios, mascotas, atenciones, inventario, reportes

# Fix para Windows
if sys.platform == "win32":
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

settings = get_settings()

@asynccontextmanager
async def lifespan(app: FastAPI):
    # 1. Crear directorios automáticamente al iniciar
    Path(settings.upload_dir).mkdir(parents=True, exist_ok=True)
    Path(settings.backup_dir).mkdir(parents=True, exist_ok=True)
    
    # 2. Las migraciones se manejan con Alembic (alembic upgrade head)
    #    No usar Base.metadata.create_all — eso bypassa el versionado
    yield
    # 3. Limpiar al cerrar
    await engine.dispose()

app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    lifespan=lifespan,
)

# Rate limit state y handler para 429 Too Many Requests
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

# Security middleware (solo en producción)
if os.getenv("ENVIRONMENT") == "production":
    app.add_middleware(HTTPSRedirectMiddleware)
    # Permitir cualquier subdominio de onrender y vercel
    app.add_middleware(TrustedHostMiddleware, allowed_hosts=["*.onrender.com", "*.vercel.app", "localhost"])

# Middleware y configuración
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",           # Para desarrollo local
        "http://127.0.0.1:5173",
        "https://vetgest-ebon.vercel.app"  # <-- Tu URL SIN el /login
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

os.makedirs(settings.upload_dir, exist_ok=True)

# Montar archivos estáticos
app.mount("/static", StaticFiles(directory=settings.upload_dir), name="static")

# Rutas
app.include_router(auth.router, prefix="/api/auth", tags=["Auth"])
app.include_router(admin.router, prefix="/api/admin", tags=["Admin"])
app.include_router(propietarios.router, prefix="/api/propietarios", tags=["Propietarios"])
app.include_router(mascotas.router, prefix="/api/mascotas", tags=["Mascotas"])
app.include_router(atenciones.router, prefix="/api/atenciones", tags=["Atenciones"])
app.include_router(inventario.router, prefix="/api/inventario", tags=["Inventario"])
app.include_router(reportes.router, prefix="/api/reportes", tags=["Reportes"])

@app.get("/api/health")
async def health():
    return {"status": "ok", "version": settings.app_version}