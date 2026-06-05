from datetime import date, datetime, timezone
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.mascota import Mascota
from app.models.atencion import Atencion
from app.models.propietario import Propietario
from app.models.producto import Producto


async def get_dashboard_stats(db: AsyncSession) -> dict:
    now = datetime.now(timezone.utc)
    month_start = now.replace(day=1)
    pets_total = (await db.execute(select(func.count()).select_from(select(Mascota).subquery()))).scalar() or 0
    pets_this_month = (await db.execute(select(func.count()).where(Mascota.created_at >= month_start))).scalar() or 0
    owners_total = (await db.execute(select(func.count()).select_from(select(Propietario).subquery()))).scalar() or 0
    consultations_total = (await db.execute(select(func.count()).select_from(select(Atencion).subquery()))).scalar() or 0
    consultations_month = (await db.execute(select(func.count()).where(Atencion.date >= month_start))).scalar() or 0
    by_species = (await db.execute(
        select(Mascota.species, func.count()).group_by(Mascota.species)
    )).all()
    by_species_dict = {s.value: c for s, c in by_species}
    low_stock = (await db.execute(
        select(func.count()).where(Producto.quantity <= Producto.minimum_stock)
    )).scalar() or 0
    return {
        "pets": {"total": pets_total, "this_month": pets_this_month},
        "owners": {"total": owners_total},
        "consultations": {"total": consultations_total, "this_month": consultations_month},
        "species_distribution": by_species_dict,
        "low_stock_items": low_stock,
    }


async def get_atenciones_report(db: AsyncSession, desde: date | None = None, hasta: date | None = None) -> dict:
    query = select(Atencion.type, func.count()).group_by(Atencion.type)
    if desde:
        query = query.where(Atencion.date >= desde)
    if hasta:
        query = query.where(Atencion.date <= hasta)
    result = await db.execute(query)
    return {"by_type": {t.value: c for t, c in result.all()}}


async def get_mascotas_report(db: AsyncSession) -> dict:
    by_species = (await db.execute(
        select(Mascota.species, func.count()).group_by(Mascota.species)
    )).all()
    by_sex = (await db.execute(
        select(Mascota.sex, func.count()).group_by(Mascota.sex)
    )).all()
    sterilized = (await db.execute(
        select(func.count()).where(Mascota.is_sterilized == True)
    )).scalar() or 0
    total = (await db.execute(select(func.count()).select_from(select(Mascota).subquery()))).scalar() or 0
    return {
        "total": total,
        "by_species": {s.value: c for s, c in by_species},
        "by_sex": {s.value: c for s, c in by_sex},
        "sterilized": sterilized,
        "sterilization_rate": round(sterilized / total * 100, 1) if total > 0 else 0,
    }
