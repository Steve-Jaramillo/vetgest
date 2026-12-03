import sys
import os
import asyncio
import random

# Ruta para encontrar los módulos de la app
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app.database import AsyncSessionLocal
from app.models.propietario import Propietario
from app.models.mascota import Mascota

def generar_rut_aleatorio():
    """Genera un RUT válido con su dígito verificador (Módulo 11)"""
    numero = random.randint(10000000, 25000000)
    suma = 0
    multiplicador = 2
    for digito in reversed(str(numero)):
        suma += int(digito) * multiplicador
        multiplicador = multiplicador + 1 if multiplicador < 7 else 2
    resto = suma % 11
    dv = 11 - resto
    if dv == 11:
        dv = 0
    elif dv == 10:
        dv = 'K'
    return f"{numero}-{dv}"

async def seed_owners_and_pets():
    print("Iniciando generación de 1000 dueños y mascotas...")
    async with AsyncSessionLocal() as db:
        
        for i in range(1, 1001):
            # 1. Crear Dueño
            prop = Propietario(
                rut=generar_rut_aleatorio(),
                full_name=f"Dueño de Prueba {i}",
                email=f"dueno_{i}@correo.cl",
                phone=f"+569{random.randint(10000000, 99999999)}",
                address=f"Pasaje Ficticio {i}, Colbún",
                commune="Colbún"
            )
            db.add(prop)
            
            # 2. Crear Mascota vinculada al Dueño (usando relación si existe, o esperando el flush)
            # Al usar 'propietario=prop', SQLAlchemy asigna la FK automáticamente
            mascota = Mascota(
                propietario=prop,
                name=f"Mascota {i}",
                species="perro" if i % 2 == 0 else "gato",
                breed="Mestizo",
                sex="macho" if i % 2 == 0 else "hembra",
                microchip_id=f"CHIP-{random.randint(100000, 999999)}-{i}", # Microchip único
                status="activo"
            )
            db.add(mascota)

            # Hacer commit en lotes de 100 para no saturar la memoria
            if i % 100 == 0:
                await db.commit()
                print(f"✅ {i} registros insertados...")

        await db.commit()
        print("✅ 1000 Dueños y 1000 Mascotas creados exitosamente.")

if __name__ == "__main__":
    asyncio.run(seed_owners_and_pets())