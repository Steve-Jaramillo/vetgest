from sqlalchemy import select, func, or_
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.propietario import Propietario
from app.schemas.propietario import PropietarioCreate, PropietarioUpdate
from app.crud import update_entity


async def get_propietario(db: AsyncSession, propietario_id: str) -> Propietario | None:
    result = await db.execute(
        select(Propietario)
        .options(selectinload(Propietario.mascotas))
        .where(Propietario.id == propietario_id)
    )
    return result.scalar_one_or_none()


async def get_propietario_by_rut(db: AsyncSession, rut: str) -> Propietario | None:
    result = await db.execute(
        select(Propietario)
        .options(selectinload(Propietario.mascotas))
        .where(Propietario.rut == rut)
    )
    return result.scalar_one_or_none()


async def list_propietarios(
    db: AsyncSession, page: int = 1, limit: int = 20, search: str | None = None
) -> tuple[list[Propietario], int]:
    query = select(Propietario).options(selectinload(Propietario.mascotas))
    if search:
        query = query.where(
            or_(
                Propietario.full_name.ilike(f"%{search}%"),
                Propietario.rut.ilike(f"%{search}%"),
                Propietario.phone.ilike(f"%{search}%"),
            )
        )
    total_query = select(func.count()).select_from(query.subquery())
    total_result = await db.execute(total_query)
    total = total_result.scalar() or 0

    query = query.order_by(Propietario.created_at.desc()).offset((page - 1) * limit).limit(limit)
    result = await db.execute(query)
    return list(result.scalars().all()), total


async def create_propietario(db: AsyncSession, data: PropietarioCreate) -> Propietario:
    propietario = Propietario(**data.model_dump())
    db.add(propietario)
    await db.commit()
    await db.refresh(propietario)
    return propietario


async def update_propietario(db: AsyncSession, propietario_id: str, data: PropietarioUpdate) -> Propietario | None:
    propietario = await get_propietario(db, propietario_id)
    if not propietario:
        return None
    return await update_entity(db, propietario, data, reload_func=lambda: get_propietario(db, propietario_id))


async def delete_propietario(db: AsyncSession, propietario_id: str) -> bool:
    propietario = await get_propietario(db, propietario_id)
    if not propietario:
        return False
    await db.delete(propietario)
    await db.commit()
    return True
