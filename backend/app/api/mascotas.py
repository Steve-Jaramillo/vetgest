from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.crud.mascota import (
    list_mascotas, get_mascota, delete_mascota,
)
from app.schemas.mascota import MascotaCreate, MascotaUpdate, MascotaResponse, MascotaList
from app.services.mascota_service import crear_mascota, actualizar_mascota
from app.dependencies.auth import get_current_user, require_role
from app.models.usuario import Usuario, UserRole

router = APIRouter(dependencies=[Depends(get_current_user)])


def _mascota_to_response(m) -> MascotaResponse:
    return MascotaResponse(
        id=m.id,
        name=m.name,
        species=m.species.value if hasattr(m.species, 'value') else m.species,
        breed=m.breed,
        sex=m.sex.value if hasattr(m.sex, 'value') else m.sex,
        birth_date=m.birth_date,
        approximate_age=m.approximate_age,
        weight=m.weight,
        color=m.color,
        fur_type=m.fur_type,
        microchip_id=m.microchip_id,
        is_sterilized=m.is_sterilized,
        sterilization_date=m.sterilization_date,
        photo_url=m.photo_url,
        status=m.status,
        rcm_id=m.rcm_id,
        notes=m.notes,
        owner_id=m.owner_id,
        owner_name=m.propietario.full_name if hasattr(m, 'propietario') and m.propietario else "",
        created_at=m.created_at,
        updated_at=m.updated_at,
    )


@router.get("", response_model=MascotaList)
async def get_mascotas(
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
    search: str | None = None,
    species: str | None = None,
    owner_id: str | None = None,
    status: str | None = None,
    db: AsyncSession = Depends(get_db),
    _: Usuario = Depends(get_current_user),
):
    items, total = await list_mascotas(db, page=page, limit=limit, search=search, species=species, owner_id=owner_id, status=status)
    return MascotaList(
        items=[_mascota_to_response(m) for m in items],
        total=total,
        page=page,
        limit=limit,
    )


@router.post("", response_model=MascotaResponse, status_code=status.HTTP_201_CREATED)
async def crear_mascota(
    data: MascotaCreate,
    db: AsyncSession = Depends(get_db),
    _: Usuario = Depends(require_role(UserRole.ADMIN, UserRole.VETERINARIAN, UserRole.ASSISTANT)),
):
    mascota, error = await crear_mascota(db, data)
    if error:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=error)
    return _mascota_to_response(mascota)


@router.get("/{mascota_id}", response_model=MascotaResponse)
async def get_mascota_by_id(
    mascota_id: str,
    db: AsyncSession = Depends(get_db),
    _: Usuario = Depends(get_current_user),
):
    mascota = await get_mascota(db, mascota_id)
    if not mascota:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Mascota no encontrada")
    return _mascota_to_response(mascota)


@router.patch("/{mascota_id}", response_model=MascotaResponse)
async def actualizar_mascota(
    mascota_id: str,
    data: MascotaUpdate,
    db: AsyncSession = Depends(get_db),
    _: Usuario = Depends(require_role(UserRole.ADMIN, UserRole.VETERINARIAN, UserRole.ASSISTANT)),
):
    mascota, error = await actualizar_mascota(db, mascota_id, data)
    if error:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=error)
    if not mascota:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Mascota no encontrada")
    return _mascota_to_response(mascota)


@router.delete("/{mascota_id}")
async def eliminar_mascota(
    mascota_id: str,
    db: AsyncSession = Depends(get_db),
    _: Usuario = Depends(require_role(UserRole.ADMIN, UserRole.VETERINARIAN)),
):
    if not await delete_mascota(db, mascota_id):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Mascota no encontrada")
    return {"message": "Mascota marcada como trasladada"}
