from sqlalchemy.ext.asyncio import AsyncSession

from app.crud.mascota import get_mascota_by_microchip, create_mascota, update_mascota
from app.schemas.mascota import MascotaCreate, MascotaUpdate
from app.models.mascota import Mascota


async def crear_mascota(db: AsyncSession, data: MascotaCreate) -> tuple[Mascota | None, str | None]:
    if data.microchip_id:
        existing = await get_mascota_by_microchip(db, data.microchip_id)
        if existing:
            return None, "Microchip ya registrado"
    mascota = await create_mascota(db, data)
    return mascota, None


async def actualizar_mascota(
    db: AsyncSession, mascota_id: str, data: MascotaUpdate
) -> tuple[Mascota | None, str | None]:
    if data.microchip_id:
        existing = await get_mascota_by_microchip(db, data.microchip_id)
        if existing and existing.id != mascota_id:
            return None, "Microchip ya registrado en otra mascota"
    mascota = await update_mascota(db, mascota_id, data)
    if not mascota:
        return None, None
    return mascota, None
