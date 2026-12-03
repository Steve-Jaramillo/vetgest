import sys
import os
import asyncio
import random

# Esto le dice a Python que busque en la carpeta backend/ (un nivel arriba de scripts/)
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app.database import AsyncSessionLocal
from app.models.usuario import Usuario, UserRole
from app.utils.security import get_password_hash

async def seed_users():
    print("Iniciando generación de 1000 usuarios...")
    async with AsyncSessionLocal() as db:
        # Contraseña por defecto para todos: "Password123!"
        hashed_password = get_password_hash("Password123!")
        
        roles = [UserRole.ASSISTANT, UserRole.VETERINARIAN, UserRole.ADMIN]
        
        usuarios = []
        for i in range(1, 1001):
            # Alternar roles para que se vea variado
            rol = roles[i % 3] 
            
            user = Usuario(
                email=f"usuario_prueba_{i}@vetgest.cl",
                password_hash=hashed_password,
                full_name=f"Paciente Prueba {i}",
                role=rol,
                is_active=True
            )
            usuarios.append(user)
        
        # Insertar todos de golpe
        db.add_all(usuarios)
        await db.commit()
        print("✅ 1000 usuarios creados exitosamente.")

if __name__ == "__main__":
    asyncio.run(seed_users())