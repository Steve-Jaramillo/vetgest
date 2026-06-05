from sqlalchemy.ext.asyncio import AsyncSession

from app.models.atencion import Atencion, AtencionProducto
from app.schemas.atencion import AtencionCreate
from app.crud.producto import descontar_stock


async def crear_atencion_con_stock(
    db: AsyncSession,
    data: AtencionCreate,
    user_id: str,
) -> tuple[Atencion | None, str | None]:
    atencion = Atencion(
        pet_id=data.pet_id,
        veterinarian_id=user_id,
        type=data.type,
        anamnesis=data.anamnesis,
        diagnosis=data.diagnosis,
        treatment=data.treatment,
        observations=data.observations,
        is_follow_up=data.is_follow_up,
        follow_up_date=data.follow_up_date,
        cost=data.cost,
    )
    db.add(atencion)
    await db.flush()

    for p in data.productos:
        ap = AtencionProducto(atencion_id=atencion.id, producto_id=p.producto_id, quantity=p.quantity)
        db.add(ap)
        ok, error = await descontar_stock(db, p.producto_id, p.quantity)
        if not ok:
            return None, error

    await db.commit()
    await db.refresh(atencion)
    return atencion, None
