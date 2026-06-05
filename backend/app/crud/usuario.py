from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.usuario import Usuario, UserRole
from app.schemas.usuario import UsuarioCreate, UsuarioUpdate
from app.utils.security import hash_password, verify_password
from app.crud import update_entity


async def get_usuario(db: AsyncSession, usuario_id: str) -> Usuario | None:
    result = await db.execute(select(Usuario).where(Usuario.id == usuario_id))
    return result.scalar_one_or_none()


async def get_usuario_by_email(db: AsyncSession, email: str) -> Usuario | None:
    result = await db.execute(select(Usuario).where(Usuario.email == email))
    return result.scalar_one_or_none()


async def list_usuarios(
    db: AsyncSession, page: int = 1, limit: int = 20, search: str | None = None
) -> tuple[list[Usuario], int]:
    query = select(Usuario)
    if search:
        query = query.where(
            Usuario.full_name.ilike(f"%{search}%") | Usuario.email.ilike(f"%{search}%")
        )
    total_query = select(func.count()).select_from(query.subquery())
    total_result = await db.execute(total_query)
    total = total_result.scalar() or 0

    query = query.order_by(Usuario.created_at.desc()).offset((page - 1) * limit).limit(limit)
    result = await db.execute(query)
    return list(result.scalars().all()), total


async def create_usuario(db: AsyncSession, data: UsuarioCreate) -> Usuario:
    usuario = Usuario(
        email=data.email,
        password_hash=hash_password(data.password),
        full_name=data.full_name,
        role=UserRole(data.role),
    )
    db.add(usuario)
    await db.commit()
    await db.refresh(usuario)
    return usuario


async def update_usuario(db: AsyncSession, usuario_id: str, data: UsuarioUpdate) -> Usuario | None:
    usuario = await get_usuario(db, usuario_id)
    if not usuario:
        return None
    update_data = data.model_dump(exclude_unset=True)
    if "password" in update_data:
        update_data["password_hash"] = hash_password(update_data.pop("password"))
    if "role" in update_data:
        update_data["role"] = UserRole(update_data["role"])
    for key, value in update_data.items():
        setattr(usuario, key, value)
    await db.commit()
    await db.refresh(usuario)
    return usuario


async def delete_usuario(db: AsyncSession, usuario_id: str) -> bool:
    usuario = await get_usuario(db, usuario_id)
    if not usuario:
        return False
    usuario.is_active = False
    await db.commit()
    return True
