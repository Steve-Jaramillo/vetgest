import logging

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.propietario import Propietario
from app.models.mascota import Mascota
from app.schemas.propietario import PropietarioCreate, RegistroAtomicoCreate
from app.schemas.mascota import MascotaCreate
from app.crud.propietario import get_propietario_by_rut
from app.crud.mascota import get_mascota_by_microchip


logger = logging.getLogger(__name__)


async def registrar_propietario(db: AsyncSession, data: PropietarioCreate) -> tuple[Propietario | None, str | None]:
    """Crea un propietario validando unicidad de RUT."""
    existing = await get_propietario_by_rut(db, data.rut)
    if existing:
        return None, "RUT ya registrado"
    propietario = Propietario(**data.model_dump())
    db.add(propietario)
    await db.commit()
    propietario = (
        await db.execute(
            select(Propietario)
            .options(selectinload(Propietario.mascotas))
            .where(Propietario.id == propietario.id)
        )
    ).scalar_one()
    return propietario, None


async def registrar_propietario_con_mascota(
    db: AsyncSession, data: RegistroAtomicoCreate
) -> tuple[tuple[Propietario, Mascota] | None, str | None]:
    """
    Crea Propietario + Mascota en una transacción atómica.

    Pasos:
      1. Verificar RUT único (sin commitear todavía).
      2. Verificar microchip único si viene.
      3. Insertar Propietario (flush para obtener id).
      4. Insertar Mascota con owner_id = propietario.id.
      5. Commit único. En cualquier error, rollback explícito.
    """
    try:
        # 1. RUT duplicado
        if await get_propietario_by_rut(db, data.propietario.rut):
            return None, "RUT ya registrado"

        # 2. Microchip duplicado
        if data.mascota.microchip_id and await get_mascota_by_microchip(db, data.mascota.microchip_id):
            return None, "Microchip ya registrado"

        # 3. Propietario
        propietario = Propietario(**data.propietario.model_dump())
        db.add(propietario)
        await db.flush()  # obtiene propietario.id sin commitear

        # 4. Mascota vinculada
        mascota_data = data.mascota.model_dump()
        mascota_data["owner_id"] = propietario.id
        mascota = Mascota(**mascota_data)
        db.add(mascota)
        await db.flush()

        # 5. Commit atómico
        await db.commit()
        propietario = (
            await db.execute(
                select(Propietario)
                .options(selectinload(Propietario.mascotas))
                .where(Propietario.id == propietario.id)
            )
        ).scalar_one()
        mascota = (
            await db.execute(
                select(Mascota)
                .options(selectinload(Mascota.propietario))
                .where(Mascota.id == mascota.id)
            )
        ).scalar_one()
        return (propietario, mascota), None
    except Exception:
        logger.error("Error en registrar_propietario_con_mascota", exc_info=True)
        await db.rollback()
        return None, "Error interno al guardar: la operación fue revertida y ningún dato persistió"
