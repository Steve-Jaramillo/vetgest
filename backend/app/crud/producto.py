from datetime import datetime, timezone
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.producto import Producto
from app.models.movimiento_stock import MovimientoStock
from app.schemas.producto import ProductoCreate, ProductoUpdate
from app.crud import update_entity


async def get_producto(db: AsyncSession, producto_id: str) -> Producto | None:
    result = await db.execute(select(Producto).where(Producto.id == producto_id))
    return result.scalar_one_or_none()


async def list_productos(
    db: AsyncSession, page: int = 1, limit: int = 20,
    search: str | None = None, category: str | None = None,
    low_stock: bool = False, expired: bool = False
) -> tuple[list[Producto], int]:
    query = select(Producto)
    if search:
        query = query.where(Producto.name.ilike(f"%{search}%"))
    if category:
        query = query.where(Producto.category == category)
    if low_stock:
        query = query.where(Producto.quantity <= Producto.minimum_stock)
    if expired:
        now = datetime.now(timezone.utc)
        query = query.where(Producto.expiration_date < now)

    total_query = select(func.count()).select_from(query.subquery())
    total_result = await db.execute(total_query)
    total = total_result.scalar() or 0

    query = query.order_by(Producto.name.asc()).offset((page - 1) * limit).limit(limit)
    result = await db.execute(query)
    return list(result.scalars().all()), total


async def create_producto(db: AsyncSession, data: ProductoCreate) -> Producto:
    producto = Producto(**data.model_dump())
    db.add(producto)
    await db.commit()
    await db.refresh(producto)
    return producto


async def update_producto(db: AsyncSession, producto_id: str, data: ProductoUpdate) -> Producto | None:
    producto = await get_producto(db, producto_id)
    if not producto:
        return None
    return await update_entity(db, producto, data)


async def descontar_stock(
    db: AsyncSession, producto_id: str, quantity: int
) -> tuple[bool, str | None]:
    result = await db.execute(
        select(Producto).where(Producto.id == producto_id).with_for_update()
    )
    prod = result.scalar_one_or_none()
    if not prod:
        return False, f"Producto {producto_id} no encontrado"
    if prod.quantity < quantity:
        return False, f"Stock insuficiente para {prod.name}: disponible {prod.quantity}, requerido {quantity}"
    prod.quantity -= quantity
    return True, None


async def list_movimientos(
    db: AsyncSession, producto_id: str, page: int = 1, limit: int = 20
) -> tuple[list[MovimientoStock], int]:
    query = select(MovimientoStock).where(MovimientoStock.producto_id == producto_id)
    total_query = select(func.count()).select_from(query.subquery())
    total_result = await db.execute(total_query)
    total = total_result.scalar() or 0

    query = query.order_by(MovimientoStock.created_at.desc()).offset((page - 1) * limit).limit(limit)
    result = await db.execute(query)
    return list(result.scalars().all()), total


async def get_inventario_stats(db: AsyncSession) -> dict:
    total = (await db.execute(select(func.count()).select_from(select(Producto).subquery()))).scalar() or 0
    low = (
        await db.execute(
            select(func.count()).select_from(
                select(Producto).where(Producto.quantity <= Producto.minimum_stock).subquery()
            )
        )
    ).scalar() or 0
    now = datetime.now(timezone.utc)
    expired = (
        await db.execute(
            select(func.count()).select_from(
                select(Producto).where(Producto.expiration_date < now).subquery()
            )
        )
    ).scalar() or 0
    return {"total": total, "low_stock": low, "expired": expired}
