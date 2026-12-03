import sys
import os
import asyncio
import random
from datetime import datetime

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app.database import AsyncSessionLocal
from app.models.propietario import Propietario
from app.models.mascota import Mascota, Species, Sex, PetStatus

def generar_rut_aleatorio():
    numero = random.randint(10000000, 25000000)
    suma = 0
    multiplicador = 2
    for digito in reversed(str(numero)):
        suma += int(digito) * multiplicador
        multiplicador = multiplicador + 1 if multiplicador < 7 else 2
    resto = suma % 11
    dv = 11 - resto
    if dv == 11: dv = 0
    elif dv == 10: dv = 'K'
    return f"{numero}-{dv}"

async def seed_owners_and_pets():
    print("Iniciando generación de 1000 dueños y mascotas...")
    async with AsyncSessionLocal() as db:
        for i in range(1, 1001):
            # 1. Crear Dueño (con los campos exactos de tu modelo)
            prop = Propietario(
                full_name=f"Dueño de Prueba {i}",
                rut=generar_rut_aleatorio(),
                email=f"dueno_{i}@correo.cl",
                phone=f"+569{random.randint(10000000, 99999999)}",
                address_street=f"Calle Ficticia {i}",
                address_number=str(random.randint(1, 999)),
                address_sector=random.choice(["Centro", "Los Rulos", "Maule Norte", "Colbún Sur"]),
                commune="Colbún",
                region="Maule"
            )
            db.add(prop)
            
            # 2. Crear Mascota (usando los Enums correctos)
            mascota = Mascota(
                propietario=prop,
                name=f"Mascota {i}",
                species=Species.DOG if i % 2 == 0 else Species.CAT,
                breed="Mestizo",
                sex=Sex.MALE if i % 2 == 0 else Sex.FEMALE,
                microchip_id=f"CHIP-{random.randint(100000, 999999)}-{i}",
                status=PetStatus.ACTIVE
            )
            db.add(mascota)

            # Commit en lotes para no colapsar la memoria
            if i % 100 == 0:
                await db.commit()
                print(f"✅ {i} registros insertados...")

        await db.commit()
        print("✅ 1000 Dueños y 1000 Mascotas creados exitosamente.")

if __name__ == "__main__":
    asyncio.run(seed_owners_and_pets())