from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.crud import propietario as propietario_crud
from app.crud import mascota as mascota_crud
from app.schemas.propietario import (
    PropietarioCreate, PropietarioResponse, PropietarioList, PropietarioUpdate,
    RegistroAtomicoCreate, RegistroAtomicoResponse,
)
from app.schemas.mascota import MascotaResponse, MascotaCreateSinOwner
from app.dependencies.auth import get_current_user, require_role
from app.models.usuario import Usuario, UserRole
from app.services.propietario_service import (
    registrar_propietario, registrar_propietario_con_mascota,
)
from app.services.mascota_service import crear_mascota
from app.schemas.mascota import MascotaCreate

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


def _mascota_to_response(m) -> MascotaResponse:
    return MascotaResponse(
        id=m.id, name=m.name,
        species=m.species.value if hasattr(m.species, 'value') else m.species,
        breed=m.breed,
        sex=m.sex.value if hasattr(m.sex, 'value') else m.sex,
        birth_date=m.birth_date, approximate_age=m.approximate_age,
        weight=m.weight, color=m.color, fur_type=m.fur_type,
        microchip_id=m.microchip_id, is_sterilized=m.is_sterilized,
        sterilization_date=m.sterilization_date, photo_url=m.photo_url,
        status=m.status.value if hasattr(m.status, 'value') else m.status,
        rcm_id=m.rcm_id, notes=m.notes,
        owner_id=m.owner_id,
        owner_name=m.propietario.full_name if hasattr(m, 'propietario') and m.propietario else "",
        created_at=m.created_at, updated_at=m.updated_at,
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


@router.post("", response_model=PropietarioResponse, status_code=status.HTTP_201_CREATED)
async def crear_propietario(
    data: PropietarioCreate,
    db: AsyncSession = Depends(get_db),
    _: Usuario = Depends(require_role(UserRole.ADMIN, UserRole.VETERINARIAN, UserRole.ASSISTANT)),
):
    propietario, error = await registrar_propietario(db, data)
    if error:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=error)
    return _propietario_to_response(propietario)


@router.post("/con-mascota", response_model=RegistroAtomicoResponse, status_code=status.HTTP_201_CREATED)
async def registro_atomico(
    data: RegistroAtomicoCreate,
    db: AsyncSession = Depends(get_db),
    _: Usuario = Depends(require_role(UserRole.ADMIN, UserRole.VETERINARIAN, UserRole.ASSISTANT)),
):
    resultado, error = await registrar_propietario_con_mascota(db, data)
    if error:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=error)
    propietario, mascota = resultado
    return RegistroAtomicoResponse(
        propietario=_propietario_to_response(propietario),
        mascota=_mascota_to_response(mascota),
    )


@router.post("/{propietario_id}/mascotas", response_model=MascotaResponse, status_code=status.HTTP_201_CREATED)
async def crear_mascota_para_propietario(
    propietario_id: str,
    data: MascotaCreateSinOwner,
    db: AsyncSession = Depends(get_db),
    _: Usuario = Depends(require_role(UserRole.ADMIN, UserRole.VETERINARIAN, UserRole.ASSISTANT)),
):
    """Crea una mascota asociada a un propietario existente."""
    propietario = await propietario_crud.get_propietario(db, propietario_id)
    if not propietario:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Propietario no encontrado")
    mascota_create = MascotaCreate(**data.model_dump(), owner_id=propietario_id)
    mascota, error = await crear_mascota(db, mascota_create)
    if error:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=error)
    return _mascota_to_response(mascota)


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
    _: Usuario = Depends(require_role(UserRole.ADMIN, UserRole.VETERINARIAN)),
):
    updated = await propietario_crud.update_propietario(db, propietario_id, data)
    if not updated:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="No encontrado")
    return _propietario_to_response(updated)


@router.delete("/{propietario_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_propietario(
    propietario_id: str,
    db: AsyncSession = Depends(get_db),
    _: Usuario = Depends(require_role(UserRole.ADMIN)),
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
