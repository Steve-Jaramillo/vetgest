from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.usuario import Usuario, UserRole


async def desactivar_usuario(db: AsyncSession, usuario_id: str) -> tuple[bool, str | None]:
    usuario = await db.get(Usuario, usuario_id)
    if not usuario:
        return False, None
    if usuario.role == UserRole.ADMIN:
        active_admins = await db.execute(
            select(func.count(Usuario.id)).where(
                Usuario.role == UserRole.ADMIN, Usuario.is_active == True, Usuario.id != usuario_id
            )
        )
        if active_admins.scalar() == 0:
            return False, "No se puede desactivar el último administrador activo"
    usuario.is_active = False
    await db.commit()
    return True, None
