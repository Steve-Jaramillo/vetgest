from datetime import date
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.atencion import Atencion, AtencionProducto
from app.models.mascota import Mascota
from app.schemas.atencion import AtencionUpdate
from app.crud import update_entity


async def get_atencion(db: AsyncSession, atencion_id: str) -> Atencion | None:
    result = await db.execute(
        select(Atencion)
        .options(
            selectinload(Atencion.mascota),
            selectinload(Atencion.veterinario),
            selectinload(Atencion.productos_usados).selectinload(AtencionProducto.producto),
        )
        .where(Atencion.id == atencion_id)
    )
    return result.scalar_one_or_none()


async def list_atenciones(
    db: AsyncSession, page: int = 1, limit: int = 20,
    pet_id: str | None = None, tipo: str | None = None,
    desde: date | None = None, hasta: date | None = None,
    search: str | None = None,
) -> tuple[list[Atencion], int]:
    query = (
        select(Atencion)
        .options(
            selectinload(Atencion.mascota),
            selectinload(Atencion.veterinario),
            selectinload(Atencion.productos_usados).selectinload(AtencionProducto.producto),
        )
    )
    if pet_id:
        query = query.where(Atencion.pet_id == pet_id)
    if tipo:
        query = query.where(Atencion.type == tipo)
    if desde:
        query = query.where(Atencion.date >= desde)
    if hasta:
        query = query.where(Atencion.date <= hasta)
    if search:
        query = query.join(Atencion.mascota).where(
            Mascota.name.ilike(f"%{search}%")
        )

    total_query = select(func.count()).select_from(query.subquery())
    total_result = await db.execute(total_query)
    total = total_result.scalar() or 0

    query = query.order_by(Atencion.date.desc()).offset((page - 1) * limit).limit(limit)
    result = await db.execute(query)
    return list(result.scalars().all()), total


async def update_atencion(db: AsyncSession, atencion_id: str, data: AtencionUpdate) -> Atencion | None:
    atencion = await get_atencion(db, atencion_id)
    if not atencion:
        return None
    return await update_entity(db, atencion, data, reload_func=lambda: get_atencion(db, atencion_id))


async def get_atenciones_stats(db: AsyncSession) -> dict:
    today = date.today()
    month_start = today.replace(day=1)

    total_query = select(func.count()).select_from(select(Atencion).subquery())
    total = (await db.execute(total_query)).scalar() or 0

    month_query = select(func.count()).where(Atencion.date >= month_start)
    month_total = (await db.execute(month_query)).scalar() or 0

    by_type_query = (
        select(Atencion.type, func.count())
        .group_by(Atencion.type)
    )
    result = await db.execute(by_type_query)
    by_type = dict(result.all())

    return {
        "total": total,
        "this_month": month_total,
        "by_type": by_type,
    }
