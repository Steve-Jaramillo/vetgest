from datetime import date
from fastapi import APIRouter, Depends, HTTPException, status, Query
from fastapi.responses import Response
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.crud.atencion import (
    list_atenciones, update_atencion, get_atencion, get_atenciones_stats,
)
from app.schemas.atencion import (
    AtencionCreate, AtencionUpdate, AtencionResponse, AtencionList, ProductoUsadoResponse,
)
from app.services.atencion_service import crear_atencion_con_stock
from app.services.pdf_service import generar_receta_pdf
from app.dependencies.auth import get_current_user, require_role
from app.models.usuario import Usuario, UserRole


def _atencion_to_response(a) -> AtencionResponse:
    productos = []
    for p in a.productos_usados or []:
        productos.append(ProductoUsadoResponse(
            id=p.id,
            producto_id=p.producto_id,
            quantity=p.quantity,
            producto_nombre=p.producto.name if p.producto else "",
        ))
    return AtencionResponse(
        id=a.id,
        pet_id=a.pet_id,
        pet_name=a.mascota.name if a.mascota else "",
        veterinarian_id=a.veterinarian_id,
        veterinarian_name=a.veterinario.full_name if a.veterinario else "",
        date=a.date,
        type=a.type.value if hasattr(a.type, 'value') else a.type,
        anamnesis=a.anamnesis,
        diagnosis=a.diagnosis,
        treatment=a.treatment,
        observations=a.observations,
        is_follow_up=a.is_follow_up,
        follow_up_date=a.follow_up_date,
        cost=a.cost,
        created_at=a.created_at,
        productos_usados=productos,
    )

router = APIRouter(dependencies=[Depends(get_current_user)])


@router.get("", response_model=AtencionList)
async def get_atenciones(
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
    pet_id: str | None = None,
    tipo: str | None = None,
    desde: date | None = None,
    hasta: date | None = None,
    search: str | None = None,
    db: AsyncSession = Depends(get_db),
    _: Usuario = Depends(get_current_user),
):
    items, total = await list_atenciones(db, page=page, limit=limit, pet_id=pet_id, tipo=tipo, desde=desde, hasta=hasta, search=search)
    return AtencionList(
        items=[_atencion_to_response(a) for a in items],
        total=total,
        page=page,
        limit=limit,
    )


@router.post("", response_model=AtencionResponse, status_code=status.HTTP_201_CREATED)
async def crear_atencion(
    data: AtencionCreate,
    db: AsyncSession = Depends(get_db),
    current_user: Usuario = Depends(require_role(UserRole.ADMIN, UserRole.VETERINARIAN)),
):
    atencion, error = await crear_atencion_con_stock(db, data, current_user.id)
    if error:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=error)
    return _atencion_to_response(atencion)


@router.get("/{atencion_id}", response_model=AtencionResponse)
async def get_atencion_by_id(
    atencion_id: str,
    db: AsyncSession = Depends(get_db),
    _: Usuario = Depends(get_current_user),
):
    atencion = await get_atencion(db, atencion_id)
    if not atencion:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Atención no encontrada")
    return _atencion_to_response(atencion)


@router.get("/{atencion_id}/pdf")
async def descargar_receta_pdf(
    atencion_id: str,
    db: AsyncSession = Depends(get_db),
    _: Usuario = Depends(require_role(UserRole.ADMIN, UserRole.VETERINARIAN)),
):
    pdf_bytes = await generar_receta_pdf(atencion_id, db)
    if pdf_bytes is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Atención no encontrada")
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f"attachment; filename=receta_{atencion_id[:8]}.pdf"},
    )


@router.patch("/{atencion_id}", response_model=AtencionResponse)
async def actualizar_atencion(
    atencion_id: str,
    data: AtencionUpdate,
    db: AsyncSession = Depends(get_db),
    _: Usuario = Depends(require_role(UserRole.ADMIN, UserRole.VETERINARIAN)),
):
    updated = await update_atencion(db, atencion_id, data)
    if not updated:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Atención no encontrada")
    return _atencion_to_response(updated)


@router.get("/stats/overview")
async def atenciones_stats(
    db: AsyncSession = Depends(get_db),
    _: Usuario = Depends(get_current_user),
):
    return await get_atenciones_stats(db)
