"""Script para poblar la base de datos con datos de prueba.
Ejecutar: python -m backend.seed
"""
import asyncio
import sys
if sys.platform == "win32":
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
from datetime import datetime, timezone, timedelta
from decimal import Decimal

from app.database import AsyncSessionLocal as async_session_factory, engine, Base
from app.models.usuario import Usuario, UserRole
from app.models.propietario import Propietario
from app.models.mascota import Mascota, Species, Sex
from app.models.atencion import Atencion, AtencionProducto, ConsultationType
from app.models.producto import Producto
from app.models.movimiento_stock import MovimientoStock, MovementType
from app.utils.security import hash_password
from sqlalchemy import text as sql_text


async def seed():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    async with async_session_factory() as db:
        await db.execute(sql_text("DELETE FROM atencion_productos"))
        await db.execute(sql_text("DELETE FROM movimientos_stock"))
        await db.execute(sql_text("DELETE FROM atenciones"))
        await db.execute(sql_text("DELETE FROM productos"))
        await db.execute(sql_text("DELETE FROM mascotas"))
        await db.execute(sql_text("DELETE FROM propietarios"))
        await db.execute(sql_text("DELETE FROM usuarios"))
        admin = Usuario(
            email="admin@vetgest.cl",
            password_hash=hash_password("Admin123!"),
            full_name="Administrador Sistema",
            role=UserRole.ADMIN,
            is_active=True,
        )
        vet = Usuario(
            email="vet@vetgest.cl",
            password_hash=hash_password("Vet123!"),
            full_name="María González",
            role=UserRole.VETERINARIAN,
            is_active=True,
        )
        asst = Usuario(
            email="asistente@vetgest.cl",
            password_hash=hash_password("Asistente123!"),
            full_name="Carlos Muñoz",
            role=UserRole.ASSISTANT,
            is_active=True,
        )
        db.add_all([admin, vet, asst])

        prop1 = Propietario(
            full_name="Pedro López",
            rut="12345678-5",
            phone="+56912345678",
            address_street="Av. Principal",
            address_number="123",
            address_sector="Centro",
            commune="Colbún",
        )
        prop2 = Propietario(
            full_name="Ana Martínez",
            rut="98765432-5",
            phone="+56987654321",
            address_street="Camino Viejo",
            address_number="456",
            address_sector="Los Rulos",
            commune="Colbún",
        )
        db.add_all([prop1, prop2])
        await db.flush()

        masc1 = Mascota(
            name="Firulais",
            species=Species.DOG,
            breed="Mestizo",
            sex=Sex.MALE,
            color="Café",
            is_sterilized=False,
            owner_id=prop1.id,
            weight=15.5,
            approximate_age="3 años",
        )
        masc2 = Mascota(
            name="Michi",
            species=Species.CAT,
            breed="Común Europeo",
            sex=Sex.FEMALE,
            color="Negro",
            is_sterilized=True,
            sterilization_date=datetime(2025, 6, 15, tzinfo=timezone.utc),
            owner_id=prop1.id,
            weight=4.2,
            approximate_age="2 años",
        )
        masc3 = Mascota(
            name="Rex",
            species=Species.DOG,
            breed="Pastor Alemán",
            sex=Sex.MALE,
            color="Negro y Café",
            is_sterilized=False,
            owner_id=prop2.id,
            weight=32.0,
            approximate_age="5 años",
            microchip_id="900123456789012",
        )
        db.add_all([masc1, masc2, masc3])
        await db.flush()

        now = datetime.now(timezone.utc)
        atencion1 = Atencion(
            pet_id=masc1.id,
            veterinarian_id=vet.id,
            type=ConsultationType.CHECKUP,
            anamnesis="Control rutinario. Dueño reporta que está comiendo bien.",
            diagnosis="Paciente sano, sin anomalías.",
            treatment="Desparasitación oral. Próxima vacuna en 30 días.",
            cost=Decimal("15000"),
            date=now - timedelta(days=5),
        )
        atencion2 = Atencion(
            pet_id=masc3.id,
            veterinarian_id=vet.id,
            type=ConsultationType.EMERGENCY,
            anamnesis="Cojea de la pata trasera derecha desde ayer.",
            diagnosis="Posible esguince en articulación coxofemoral.",
            treatment="Reposo por 7 días + antiinflamatorio. Control en 10 días.",
            cost=Decimal("25000"),
            date=now - timedelta(days=1),
        )
        db.add_all([atencion1, atencion2])
        await db.flush()

        now = datetime.now(timezone.utc)

        productos = [
            Producto(
                name="Vacuna Antirrábica", category="vaccine", quantity=50, unit="dosis",
                minimum_stock=10, batch_number="RAB-2026-001",
                expiration_date=now + timedelta(days=365),
                supplier="Laboratorio VetPharma",
                last_restocked_at=now - timedelta(days=30),
            ),
            Producto(
                name="Desparasitante Oral", category="medicine", quantity=30, unit="dosis",
                minimum_stock=5, batch_number="DES-2026-001",
                expiration_date=now + timedelta(days=180),
                supplier="Farmavet Ltda.",
                last_restocked_at=now - timedelta(days=15),
            ),
            Producto(
                name="Jeringa 5ml", category="supply", quantity=200, unit="unidades",
                minimum_stock=20, supplier="Distribuidora Médica",
                last_restocked_at=now - timedelta(days=60),
            ),
            Producto(
                name="Ketamina 10%", category="medicine", quantity=15, unit="frascos",
                minimum_stock=3, batch_number="KET-2026-001",
                expiration_date=now + timedelta(days=90),
                supplier="Laboratorio VetPharma",
                last_restocked_at=now - timedelta(days=45),
            ),
            Producto(
                name="Vacuna Quíntuple", category="vaccine", quantity=2, unit="dosis",
                minimum_stock=10, batch_number="QUINT-2026-001",
                expiration_date=now + timedelta(days=270),
                supplier="Farmavet Ltda.",
                last_restocked_at=now - timedelta(days=90),
                notes="STOCK BAJO — solicitar reabastecimiento urgente",
            ),
            Producto(
                name="Antiinflamatorio Canino", category="medicine", quantity=8, unit="comprimidos",
                minimum_stock=15, batch_number="AIC-2025-012",
                expiration_date=now - timedelta(days=10),
                supplier="Laboratorio VetPharma",
                last_restocked_at=now - timedelta(days=180),
                notes="VENCIDO — descartar",
            ),
            Producto(
                name="Gasas Estériles 10x10", category="supply", quantity=3, unit="paquetes",
                minimum_stock=10, supplier="Distribuidora Médica",
                last_restocked_at=now - timedelta(days=120),
                notes="STOCK BAJO — reponer pronto",
            ),
            Producto(
                name="Suero Fisiológico 500ml", category="supply", quantity=12, unit="bolsas",
                minimum_stock=5, batch_number="SF-2025-099",
                expiration_date=now + timedelta(days=730),
                supplier="Distribuidora Médica",
                last_restocked_at=now - timedelta(days=20),
            ),
        ]
        db.add_all(productos)
        await db.flush()

        db.add_all([
            MovimientoStock(
                producto_id=productos[4].id, type=MovementType.IN, quantity=10,
                reason="Compra inicial", user_id=admin.id,
                created_at=now - timedelta(days=90),
            ),
            MovimientoStock(
                producto_id=productos[5].id, type=MovementType.IN, quantity=30,
                reason="Compra inicial", user_id=admin.id,
                created_at=now - timedelta(days=180),
            ),
            MovimientoStock(
                producto_id=productos[2].id, type=MovementType.OUT, quantity=50,
                reason="Uso en atenciones varias", user_id=vet.id,
                created_at=now - timedelta(days=7),
            ),
            MovimientoStock(
                producto_id=productos[5].id, type=MovementType.EXPIRED, quantity=22,
                reason="Producto vencido — descarte", user_id=admin.id,
                created_at=now - timedelta(days=10),
            ),
        ])
        await db.flush()

        db.add_all([
            AtencionProducto(atencion_id=atencion2.id, producto_id=productos[2].id, quantity=3),
            AtencionProducto(atencion_id=atencion2.id, producto_id=productos[5].id, quantity=2),
        ])

        await db.commit()

    print("OK - Base de datos poblada exitosamente")
    print("   Admin:  admin@vetgest.cl / Admin123!")
    print("   Vet:    vet@vetgest.cl / Vet123!")
    print("   Asst:   asistente@vetgest.cl / Asistente123!")
    await engine.dispose()


if __name__ == "__main__":
    asyncio.run(seed())
