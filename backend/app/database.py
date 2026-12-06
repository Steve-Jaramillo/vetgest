import re
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.orm import declarative_base
from app.config import get_settings

settings = get_settings()

# 1. Limpiar la URL de parámetros que asyncpg no entiende (sslmode, channel_binding)
database_url = settings.database_url
if database_url:
    database_url = re.sub(r'[?&]sslmode=[^&]*', '', database_url)
    database_url = re.sub(r'[?&]channel_binding=[^&]*', '', database_url)
    database_url = database_url.rstrip('?&') # Evitar dejar un '?' colgando

# 2. Crear el motor asíncrono y forzar SSL
engine = create_async_engine(
    database_url, 
    echo=False, 
    future=True,
    connect_args={"ssl": True} # <-- Requerido por asyncpg para conectar a Neon
)

# Factory para sesiones
AsyncSessionLocal = async_sessionmaker(
    bind=engine, 
    class_=AsyncSession, 
    expire_on_commit=False
)

Base = declarative_base()

# Dependencia para inyectar en endpoints
async def get_db():
    async with AsyncSessionLocal() as session:
        try:
            yield session
        finally:
            await session.close()