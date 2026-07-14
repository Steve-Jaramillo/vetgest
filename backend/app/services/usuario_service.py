from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.usuario import Usuario, UserRole
from app.schemas.usuario import UsuarioUpdate


async def desactivar_usuario(
    db: AsyncSession, usuario_id: str, *, current_user_id: str | None = None
) -> tuple[bool, str | None]:
    """
    Desactiva (soft delete) un usuario.

    Reglas:
      - No existe -> (False, None).
      - Un admin intenta desactivarse a sí mismo -> bloqueado
        (evita que un admin se auto-bloquee, incluso si quedan otros).
      - Último admin activo -> bloqueado para garantizar al menos un admin.
    """
    usuario = await db.get(Usuario, usuario_id)
    if not usuario:
        return False, None
    if current_user_id and current_user_id == usuario_id:
        return False, "No puedes desactivar tu propia cuenta"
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


async def actualizar_usuario(
    db: AsyncSession,
    usuario_id: str,
    data: UsuarioUpdate,
    *,
    current_user_id: str | None = None,
) -> tuple[Usuario | None, str | None]:
    """
    Actualiza un usuario.

    Reglas:
      - No existe -> (None, None).
      - Un admin intenta cambiarse su propio rol a uno inferior -> bloqueado.
      - Un admin intenta desactivarse a sí mismo (is_active=False) -> bloqueado.
    Cualquier otra combinación cae al CRUD update_usuario.
    """
    from app.crud.usuario import get_usuario, update_usuario

    usuario = await get_usuario(db, usuario_id)
    if not usuario:
        return None, None

    if current_user_id and current_user_id == usuario_id:
        update_data = data.model_dump(exclude_unset=True)
        # Auto-degradación de rol
        if "role" in update_data and update_data["role"] != UserRole.ADMIN.value:
            return None, "No puedes degradar tu propio rol"
        # Auto-desactivación
        if update_data.get("is_active") is False:
            return None, "No puedes desactivar tu propia cuenta"

    updated = await update_usuario(db, usuario_id, data)
    return updated, None
