"""Script para generar 500+ dueños con sus mascotas para pruebas de carga.
Ejecutar: python seed_test.py
"""
import asyncio, sys, random
if sys.platform == "win32":
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

from app.database import async_session_factory, engine, Base
from app.models.propietario import Propietario
from app.models.mascota import Mascota, Species, Sex
from sqlalchemy import text as sql_text

# ── Generators ──────────────────────────────────────────────────────────

FIRST_NAMES = [
    "Carlos","María","José","Ana","Juan","Claudia","Pedro","Rosa","Luis","Patricia",
    "Diego","Sandra","Andrés","Mónica","Felipe","Catherine","Cristian","Marcela",
    "Francisco","Carolina","Pablo","Doris","Sergio","Loreto","Jorge","Ángela",
    "Claudio","Elizabeth","Rodrigo","Carmen","Mauricio","Karen","Alex","Valentina",
    "Raúl","Camila","Héctor","Javiera","Víctor","Daniela","Iván","Bárbara",
    "Manuel","Gabriela","Ricardo","Fernanda","Eduardo","Paulina","César","Natalia",
]

LAST_NAMES = [
    "González","Muñoz","Rojas","Díaz","Pérez","Soto","Contreras","Silva","Martínez",
    "Sepúlveda","Morales","Rodríguez","López","Fuentes","Hernández","Torres",
    "Araya","Flores","Espinoza","Valenzuela","Castillo","Ramírez","Reyes","Gutiérrez",
    "Castro","Vega","Ortiz","Carrasco","Álvarez","Cruz","Vargas","Sánchez","Salazar",
    "Pizarro","Navarro","Vásquez","Cáceres","Fernández","Peña","Rivas","Campos",
    "Pino","Vera","Farías","Figueroa","Molina","Ramos","Calderón","Guzmán","Saavedra",
]

DOG_NAMES = [
    "Luna","Max","Bella","Toby","Coco","Chloe","Rocky","Daisy","Bruno","Lola",
    "Tyson","Maya","Thor","Kiara","Zeus","Ambar","Simba","Luna","Rex","Nala",
    "Odin","Pepa","Aquiles","Mila","Canelo","Mora","Bobby","Canela","Copito","Negra",
    "Sultán","Sasha","Tango","Kira","Firulais","Pacha","Ringo","Blanca","Duque","Linda",
    "Apolo","Greta","Bambino","Pelusa","Pluto","Dulce","Oso","Estrella","Chico","Mancha",
]

CAT_NAMES = [
    "Michi","Pelusa","Simba","Luna","Whisky","Canela","Misi","Bigotes","Garfield","Lola",
    "Silvestre","Nina","Tom","Molly","Félix","Kiara","Minino","Mona","Gato","Estrella",
    "Copito","Loki","Negro","Miel","BolaDeNieve","Pepa","Milo","Sasha","Salem","Nieve",
    "Oliver","Cloe","Benito","Coco","Mica","Tigre","Lila","Ron","Zuri","Mía",
]

SECTORS = ["Centro","Los Rulos","Maule Norte","La Florida","El Llano","Los Olivos",
           "Villa Esperanza","San Miguel","Población Sur","Los Maquis","El Mirador",
           "Pueblo Nuevo","Agua Santa","Villa Los Héroes","Los Castaños"]

STREETS = ["Av. Principal","Calle Los Laureles","Pasaje Los Pinos","Av. Bernardo O Higgins",
           "Calle El Carmen","Pasaje Las Flores","Av. Libertad","Calle Colbún",
           "Pasaje Los Arrayanes","Av. Los Ríos","Calle La Paz","Pasaje Las Rosas",
           "Av. Central","Calle Los Cerezos","Pasaje El Arrayán"]

from app.utils.validators import calcular_dv

def generar_rut(used: set) -> str:
    while True:
        body = str(random.randint(20000000, 20100500))
        if body not in used:
            used.add(body)
            return f"{body}-{calcular_dv(body)}"

# ── Main ────────────────────────────────────────────────────────────────

async def seed_test():
    print("Generando 10000 duenos con mascotas...")

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    async with async_session_factory() as db:
        result = await db.execute(sql_text("SELECT COUNT(*) FROM propietarios"))
        total_owners = result.scalar() or 0
        print(f"  Propietarios existentes: {total_owners}")

        used = set()
        try:
            rows = await db.execute(sql_text("SELECT rut FROM propietarios"))
            for r in rows:
                used.add(r[0].split("-")[0])
        except Exception as e:
            print(f"⚠ No se pudieron cargar RUTs existentes: {e}")

        batch_size = 50
        total_created = 0

        for batch_start in range(0, 10000, batch_size):
            owners = []
            pets = []

            for i in range(batch_start, min(batch_start + batch_size, 10000)):
                first = random.choice(FIRST_NAMES)
                last1 = random.choice(LAST_NAMES)
                last2 = random.choice(LAST_NAMES)
                full_name = f"{first} {last1} {last2}"
                rut = generar_rut(used)
                phone = f"+569{random.randint(10000000, 99999999)}"
                street = random.choice(STREETS)
                number = str(random.randint(1, 9999))
                sector = random.choice(SECTORS)

                owner = Propietario(
                    full_name=full_name, rut=rut, phone=phone,
                    address_street=street, address_number=number, address_sector=sector,
                    commune="Colbún",
                )
                owners.append(owner)

            db.add_all(owners)
            await db.flush()

            for owner in owners:
                num_pets = random.choices([1, 2, 3], weights=[60, 30, 10])[0]
                for _ in range(num_pets):
                    if random.random() < 0.7:
                        species = Species.DOG
                        name = random.choice(DOG_NAMES)
                    else:
                        species = Species.CAT
                        name = random.choice(CAT_NAMES)
                    sex = random.choice([Sex.MALE, Sex.FEMALE])
                    pet = Mascota(
                        name=name, species=species, sex=sex,
                        color=random.choice(["Negro","Blanco","Café","Gris","Dorado","Atigrado","Bicolor","Tricolor"]),
                        weight=round(random.uniform(2.0, 40.0), 1),
                        approximate_age=f"{random.randint(1, 14)} años",
                        is_sterilized=random.random() < 0.4,
                        owner_id=owner.id,
                    )
                    pets.append(pet)

            db.add_all(pets)
            await db.flush()
            total_created += len(owners)
            print(f"  ... {total_created} dueños creados ({len(pets)} mascotas)")

        await db.commit()

    print(f"\nOK - {total_created} duenos con mascotas generados exitosamente")
    await engine.dispose()

if __name__ == "__main__":
    asyncio.run(seed_test())
