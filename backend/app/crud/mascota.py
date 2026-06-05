from sqlalchemy import select, func, or_
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.mascota import Mascota, PetStatus
from app.models.propietario import Propietario
from app.schemas.mascota import MascotaCreate, MascotaUpdate
from app.crud import update_entity


async def get_mascota(db: AsyncSession, mascota_id: str) -> Mascota | None:
    result = await db.execute(
        select(Mascota).options(selectinload(Mascota.propietario)).where(Mascota.id == mascota_id)
    )
    return result.scalar_one_or_none()


async def get_mascota_by_microchip(db: AsyncSession, microchip: str) -> Mascota | None:
    result = await db.execute(
        select(Mascota).options(selectinload(Mascota.propietario)).where(Mascota.microchip_id == microchip)
    )
    return result.scalar_one_or_none()


async def list_mascotas(
    db: AsyncSession, page: int = 1, limit: int = 20, search: str | None = None,
    species: str | None = None, owner_id: str | None = None, status: str | None = None
) -> tuple[list[Mascota], int]:
    query = select(Mascota).options(selectinload(Mascota.propietario))
    if search:
        query = query.outerjoin(Mascota.propietario).where(
            or_(
                Mascota.name.ilike(f"%{search}%"),
                Mascota.microchip_id.ilike(f"%{search}%"),
                Propietario.rut.ilike(f"%{search}%"),
            )
        )
    if species:
        query = query.where(Mascota.species == species)
    if owner_id:
        query = query.where(Mascota.owner_id == owner_id)
    if status:
        query = query.where(Mascota.status == status)
    total_query = select(func.count()).select_from(query.subquery())
    total_result = await db.execute(total_query)
    total = total_result.scalar() or 0

    query = query.order_by(Mascota.created_at.desc()).offset((page - 1) * limit).limit(limit)
    result = await db.execute(query)
    return list(result.scalars().all()), total


async def create_mascota(db: AsyncSession, data: MascotaCreate) -> Mascota:
    mascota = Mascota(**data.model_dump())
    db.add(mascota)
    await db.commit()
    return await get_mascota(db, mascota.id)


async def update_mascota(db: AsyncSession, mascota_id: str, data: MascotaUpdate) -> Mascota | None:
    mascota = await get_mascota(db, mascota_id)
    if not mascota:
        return None
    return await update_entity(db, mascota, data, reload_func=lambda: get_mascota(db, mascota_id))


async def delete_mascota(db: AsyncSession, mascota_id: str) -> bool:
    mascota = await get_mascota(db, mascota_id)
    if not mascota:
        return False
    mascota.status = PetStatus.TRANSFERRED
    await db.commit()
    return True
