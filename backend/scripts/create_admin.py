import asyncio
import os
import sys
import getpass
from sqlalchemy import select

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app.database import AsyncSessionLocal
from app.models.usuario import Usuario, UserRole
from app.utils.security import hash_password

async def create_admin():
    print("Verificando si existe un administrador...")
    async with AsyncSessionLocal() as db:
        result = await db.execute(select(Usuario).where(Usuario.role == UserRole.ADMIN))
        if result.scalars().first():
            print("✅ Ya existe un administrador. No se harán cambios.")
            return

        print("🔴 No hay administradores. Creando uno nuevo...")
        
        # Si estamos en producción (Render), usa datos por defecto
        if os.getenv("ENVIRONMENT") == "production":
            email = "admin@vetgest.cl"
            password = "Admin123!"
            full_name = "Administrador VetGest"
            print(f"Entorno de producción detectado. Creando admin automático: {email}")
        else:
            # Si estamos en local, te pregunta
            email = input("Email del admin: ")
            full_name = input("Nombre completo: ")
            password = getpass.getpass("Contraseña: ")

        admin = Usuario(
            email=email,
            password_hash=hash_password(password),
            full_name=full_name,
            role=UserRole.ADMIN,
            is_active=True
        )
        db.add(admin)
        await db.commit()
        print("✅ Administrador creado con éxito.")

if __name__ == "__main__":
    asyncio.run(create_admin())