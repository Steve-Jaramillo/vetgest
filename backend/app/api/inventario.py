from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.crud.producto import (
    list_productos, create_producto, update_producto, get_producto,
    list_movimientos, get_inventario_stats,
)
from app.schemas.producto import (
    ProductoCreate, ProductoUpdate, ProductoResponse, ProductoList,
    MovimientoCreate, MovimientoResponse, MovimientoList,
)
from app.services.producto_service import registrar_movimiento
from app.dependencies.auth import get_current_user, require_role
from app.models.usuario import Usuario, UserRole

router = APIRouter(dependencies=[Depends(get_current_user)])


@router.get("", response_model=ProductoList)
async def get_productos(
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=500),
    search: str | None = None,
    category: str | None = None,
    low_stock: bool = False,
    expired: bool = False,
    db: AsyncSession = Depends(get_db),
    _: Usuario = Depends(get_current_user),
):
    items, total = await list_productos(db, page=page, limit=limit, search=search, category=category, low_stock=low_stock, expired=expired)
    return ProductoList(
        items=[ProductoResponse.model_validate(p) for p in items],
        total=total,
        page=page,
        limit=limit,
    )


@router.post("", response_model=ProductoResponse, status_code=status.HTTP_201_CREATED)
async def crear_producto(
    data: ProductoCreate,
    db: AsyncSession = Depends(get_db),
    _: Usuario = Depends(require_role(UserRole.ADMIN, UserRole.VETERINARIAN, UserRole.ASSISTANT)),
):
    producto = await create_producto(db, data)
    return producto


@router.get("/{producto_id}", response_model=ProductoResponse)
async def get_producto_by_id(
    producto_id: str,
    db: AsyncSession = Depends(get_db),
    _: Usuario = Depends(get_current_user),
):
    producto = await get_producto(db, producto_id)
    if not producto:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Producto no encontrado")
    return producto


@router.patch("/{producto_id}", response_model=ProductoResponse)
async def actualizar_producto(
    producto_id: str,
    data: ProductoUpdate,
    db: AsyncSession = Depends(get_db),
    _: Usuario = Depends(require_role(UserRole.ADMIN, UserRole.VETERINARIAN, UserRole.ASSISTANT)),
):
    updated = await update_producto(db, producto_id, data)
    if not updated:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Producto no encontrado")
    return updated


@router.post("/{producto_id}/movimientos", response_model=MovimientoResponse, status_code=status.HTTP_201_CREATED)
async def crear_movimiento(
    producto_id: str,
    data: MovimientoCreate,
    db: AsyncSession = Depends(get_db),
    current_user: Usuario = Depends(require_role(UserRole.ADMIN, UserRole.VETERINARIAN)),
):
    movimiento, error = await registrar_movimiento(db, producto_id, data, current_user.id)
    if error:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=error)
    return movimiento


@router.get("/{producto_id}/movimientos", response_model=MovimientoList)
async def get_movimientos(
    producto_id: str,
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
    _: Usuario = Depends(get_current_user),
):
    items, total = await list_movimientos(db, producto_id, page=page, limit=limit)
    return MovimientoList(
        items=[MovimientoResponse.model_validate(m) for m in items],
        total=total,
        page=page,
        limit=limit,
    )


@router.get("/stats/overview")
async def inventario_stats(
    db: AsyncSession = Depends(get_db),
    _: Usuario = Depends(get_current_user),
):
    return await get_inventario_stats(db)
