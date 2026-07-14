from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.crud.usuario import list_usuarios, create_usuario, get_usuario_by_email
from app.schemas.usuario import UsuarioCreate, UsuarioUpdate, UsuarioResponse, UsuarioList
from app.services.usuario_service import desactivar_usuario, actualizar_usuario
from app.dependencies.auth import get_current_user, require_role
from app.models.usuario import Usuario, UserRole

router = APIRouter(dependencies=[Depends(require_role(UserRole.ADMIN))])


@router.get("/usuarios", response_model=UsuarioList)
async def get_usuarios(
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
    search: str | None = None,
    db: AsyncSession = Depends(get_db),
    _: Usuario = Depends(get_current_user),
):
    items, total = await list_usuarios(db, page=page, limit=limit, search=search)
    return UsuarioList(
        items=[UsuarioResponse.model_validate(u) for u in items],
        total=total,
        page=page,
        limit=limit,
    )


@router.post("/usuarios", response_model=UsuarioResponse, status_code=status.HTTP_201_CREATED)
async def crear_usuario(
    data: UsuarioCreate,
    db: AsyncSession = Depends(get_db),
    current_user: Usuario = Depends(get_current_user),
):
    existing = await get_usuario_by_email(db, data.email)
    if existing:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Email ya registrado")
    usuario = await create_usuario(db, data)
    return usuario


@router.patch("/usuarios/{usuario_id}", response_model=UsuarioResponse)
async def actualizar_usuario_endpoint(
    usuario_id: str,
    data: UsuarioUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: Usuario = Depends(get_current_user),
):
    updated, error = await actualizar_usuario(db, usuario_id, data, current_user_id=current_user.id)
    if error:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=error)
    if not updated:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Usuario no encontrado")
    return updated


@router.delete("/usuarios/{usuario_id}")
async def eliminar_usuario(
    usuario_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: Usuario = Depends(get_current_user),
):
    success, error = await desactivar_usuario(db, usuario_id, current_user_id=current_user.id)
    if not success and error:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=error)
    if not success:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Usuario no encontrado")
    return {"message": "Usuario desactivado"}
