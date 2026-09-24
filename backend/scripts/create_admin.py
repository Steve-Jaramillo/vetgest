"""Bootstrap del primer usuario administrador de VetGest.

Uso:  cd backend && python scripts/create_admin.py

- Idempotente: si ya existe al menos un usuario con rol 'admin',
  avisa y termina sin modificar nada.
- Interactivo: solicita email, nombre y contraseña (con confirmación,
  oculta) por stdin.
"""
import asyncio
import getpass
import sys
from pathlib import Path

# Permite importar el paquete 'app' ejecutando desde backend/
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

# Fix para Windows: solo necesario en Python < 3.14
# (en 3.14+ el event loop por defecto ya es seguro para asyncpg y
# WindowsSelectorEventLoopPolicy está deprecado, remoción en 3.16)
if sys.platform == "win32" and sys.version_info < (3, 14):
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

from sqlalchemy import select, func            # noqa: E402
from sqlalchemy.exc import IntegrityError      # noqa: E402

from app.database import AsyncSessionLocal, engine       # noqa: E402
from app.models.usuario import Usuario, UserRole         # noqa: E402
from app.schemas.usuario import UsuarioCreate            # noqa: E402
from app.utils.security import hash_password             # noqa: E402


async def main() -> None:
    try:
        async with AsyncSessionLocal() as db:
            # 1+2. Idempotencia: si ya existe un admin, no se hace nada
            result = await db.execute(
                select(func.count(Usuario.id)).where(Usuario.role == UserRole.ADMIN)
            )
            if (result.scalar() or 0) > 0:
                print("Ya existe al menos un usuario administrador. No se modificó nada.")
                return

            # 3. Datos por stdin
            print("=== Creación del primer usuario administrador ===")
            email = input("Email: ").strip()
            full_name = input("Nombre completo: ").strip()
            password = getpass.getpass("Contraseña (mín. 8 caracteres): ")
            confirm = getpass.getpass("Confirma la contraseña: ")

            # 4. Confirmación de contraseña
            if password != confirm:
                print("Error: las contraseñas no coinciden.")
                return

            # 5. Validar con el mismo schema que usa la API
            try:
                data = UsuarioCreate(
                    email=email, full_name=full_name, password=password, role=UserRole.ADMIN
                )
            except ValueError as exc:
                print(f"Error de validación: {exc}")
                return

            # 6+7. Insertar con el mismo método de hash que el CRUD
            usuario = Usuario(
                email=data.email,
                password_hash=hash_password(data.password),
                full_name=data.full_name,
                role=UserRole.ADMIN,
                is_active=True,
            )
            db.add(usuario)
            try:
                await db.commit()
            except IntegrityError:
                await db.rollback()
                print(f"Error: ya existe un usuario con el email '{email}'.")
                return

            # 8. Confirmación
            print(f"Administrador creado exitosamente: {usuario.email}")
    finally:
        # dispose() dentro del event loop activo (fuera causaría RuntimeError: loop cerrado)
        await engine.dispose()


if __name__ == "__main__":
    asyncio.run(main())
