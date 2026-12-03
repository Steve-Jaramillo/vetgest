import sys
import os
import asyncio
from sqlalchemy import delete

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app.database import AsyncSessionLocal
from app.models.usuario import Usuario

async def cleanup_users():
    print("Eliminando usuarios de prueba...")
    async with AsyncSessionLocal() as db:
        # Borra todos los que tengan el correo que generamos
        stmt = delete(Usuario).where(Usuario.email.like("usuario_prueba_%"))
        result = await db.execute(stmt)
        await db.commit()
        print(f"✅ {result.rowcount} usuarios de prueba eliminados.")

if __name__ == "__main__":
    asyncio.run(cleanup_users())