from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.crud import propietario as propietario_crud
from app.crud import mascota as mascota_crud
from app.schemas.propietario import PropietarioResponse, PropietarioList, PropietarioUpdate
from app.schemas.mascota import MascotaResponse
from app.dependencies.auth import get_current_user

router = APIRouter(dependencies=[Depends(get_current_user)])


def _propietario_to_response(p) -> PropietarioResponse:
    return PropietarioResponse(
        id=p.id, full_name=p.full_name, rut=p.rut, email=p.email,
        phone=p.phone, alternative_phone=p.alternative_phone,
        address_street=p.address_street, address_number=p.address_number,
        address_sector=p.address_sector, commune=p.commune, region=p.region,
        latitude=p.latitude, longitude=p.longitude, notes=p.notes,
        created_at=p.created_at, updated_at=p.updated_at,
        mascotas_count=len(p.mascotas) if hasattr(p, 'mascotas') and p.mascotas else 0,
    )


@router.get("", response_model=PropietarioList)
async def list_propietarios(
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
    search: str | None = None,
    db: AsyncSession = Depends(get_db),
):
    propietarios, total = await propietario_crud.list_propietarios(db, page=page, limit=limit, search=search)
    return PropietarioList(
        items=[_propietario_to_response(p) for p in propietarios],
        total=total, page=page, limit=limit,
    )


@router.get("/{propietario_id}", response_model=PropietarioResponse)
async def get_propietario(
    propietario_id: str,
    db: AsyncSession = Depends(get_db),
):
    p = await propietario_crud.get_propietario(db, propietario_id)
    if not p:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="No encontrado")
    return _propietario_to_response(p)


@router.patch("/{propietario_id}", response_model=PropietarioResponse)
async def update_propietario(
    propietario_id: str,
    data: PropietarioUpdate,
    db: AsyncSession = Depends(get_db),
):
    updated = await propietario_crud.update_propietario(db, propietario_id, data)
    if not updated:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="No encontrado")
    return _propietario_to_response(updated)


@router.delete("/{propietario_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_propietario(
    propietario_id: str,
    db: AsyncSession = Depends(get_db),
):
    if not await propietario_crud.delete_propietario(db, propietario_id):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="No encontrado")
    return None


@router.get("/{propietario_id}/mascotas")
async def get_mascotas_by_propietario(
    propietario_id: str,
    page: int = Query(1, ge=1),
    limit: int = Query(50, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
):
    mascotas, total = await mascota_crud.list_mascotas(db, page=page, limit=limit, owner_id=propietario_id)
    return {"items": [MascotaResponse.model_validate(m) for m in mascotas], "total": total, "page": page, "limit": limit}
