from datetime import datetime, timezone
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.producto import Producto
from app.models.movimiento_stock import MovimientoStock, MovementType
from app.schemas.producto import MovimientoCreate


async def registrar_movimiento(
    db: AsyncSession, producto_id: str, data: MovimientoCreate, user_id: str
) -> tuple[MovimientoStock | None, str | None]:
    result = await db.execute(
        select(Producto).where(Producto.id == producto_id).with_for_update()
    )
    producto = result.scalar_one_or_none()
    if not producto:
        return None, "Producto no encontrado"

    movimiento = MovimientoStock(
        producto_id=producto_id,
        type=MovementType(data.type),
        quantity=data.quantity,
        reason=data.reason,
        user_id=user_id,
    )
    db.add(movimiento)

    if data.type == "in":
        producto.quantity += data.quantity
        producto.last_restocked_at = datetime.now(timezone.utc)
    elif data.type in ("out", "expired"):
        producto.quantity = max(0, producto.quantity - data.quantity)

    await db.commit()
    await db.refresh(movimiento)
    return movimiento, None
