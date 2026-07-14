import pytest
from unittest.mock import AsyncMock, MagicMock, patch

from app.models.usuario import Usuario, UserRole
from app.models.mascota import Mascota, Species, Sex
from app.services.usuario_service import desactivar_usuario, actualizar_usuario
from app.services.mascota_service import crear_mascota, actualizar_mascota


@pytest.fixture
def admin_user():
    u = MagicMock(spec=Usuario)
    u.id = "admin-id"
    u.email = "admin@test.cl"
    u.full_name = "Admin Test"
    u.role = UserRole.ADMIN
    u.is_active = True
    return u


@pytest.fixture
def vet_user():
    u = MagicMock(spec=Usuario)
    u.id = "vet-id"
    u.email = "vet@test.cl"
    u.full_name = "Vet Test"
    u.role = UserRole.VETERINARIAN
    u.is_active = True
    return u


class TestDesactivarUsuario:
    async def test_desactivar_no_existente(self, mock_db):
        mock_db.get.return_value = None
        ok, error = await desactivar_usuario(mock_db, "no-existe")
        assert ok is False
        assert error is None

    async def test_desactivar_vet(self, mock_db, vet_user):
        mock_db.get.return_value = vet_user
        ok, error = await desactivar_usuario(mock_db, "vet-id")
        assert ok is True
        assert error is None
        assert vet_user.is_active is False
        mock_db.commit.assert_awaited_once()

    async def test_desactivar_admin_con_otro_activo(self, mock_db, admin_user):
        mock_db.get.return_value = admin_user
        mock_scalar = MagicMock()
        mock_scalar.scalar.return_value = 1
        mock_db.execute.return_value = mock_scalar
        ok, error = await desactivar_usuario(mock_db, "admin-id")
        assert ok is True
        assert error is None

    async def test_desactivar_ultimo_admin(self, mock_db, admin_user):
        mock_db.get.return_value = admin_user
        mock_scalar = MagicMock()
        mock_scalar.scalar.return_value = 0
        mock_db.execute.return_value = mock_scalar
        ok, error = await desactivar_usuario(mock_db, "admin-id")
        assert ok is False
        assert error == "No se puede desactivar el último administrador activo"
        mock_db.commit.assert_not_called()


class TestCrearMascota:
    async def test_creacion_exitosa(self, mock_db):
        mock_db.execute.return_value = MagicMock(scalar_one_or_none=MagicMock(return_value=None))

        created = MagicMock(spec=Mascota)
        created.name = "Firulais"
        created.id = "mascota-nueva"

        from app.schemas.mascota import MascotaCreate
        data = MascotaCreate(
            name="Firulais",
            species=Species.DOG,
            breed="Labrador",
            sex=Sex.MALE,
            birth_date="2020-01-01",
            color="Dorado",
            owner_id="prop-1",
        )

        with patch("app.services.mascota_service.create_mascota", new_callable=AsyncMock, return_value=created):
            mascota, error = await crear_mascota(mock_db, data)
        assert error is None
        assert mascota is not None
        assert mascota.id == "mascota-nueva"

    async def test_microchip_duplicado(self, mock_db):
        existing = MagicMock(spec=Mascota)
        existing.microchip_id = "ABC123"
        existing.id = "existente"
        mock_db.execute.return_value = MagicMock(scalar_one_or_none=MagicMock(return_value=existing))

        from app.schemas.mascota import MascotaCreate
        data = MascotaCreate(
            name="Firulais",
            species=Species.DOG,
            sex=Sex.MALE,
            microchip_id="ABC123",
            color="Negro",
            owner_id="prop-1",
        )
        mascota, error = await crear_mascota(mock_db, data)
        assert mascota is None
        assert error == "Microchip ya registrado"


class TestActualizarMascota:
    async def test_update_exitoso(self, mock_db):
        mock_db.execute.return_value = MagicMock(scalar_one_or_none=MagicMock(return_value=None))

        updated = MagicMock(spec=Mascota)
        updated.name = "Firulais Actualizado"
        updated.id = "masc-1"

        from app.schemas.mascota import MascotaUpdate
        data = MascotaUpdate(name="Firulais Actualizado")

        with patch("app.services.mascota_service.update_mascota", new_callable=AsyncMock, return_value=updated):
            mascota, error = await actualizar_mascota(mock_db, "masc-1", data)
        assert error is None
        assert mascota.name == "Firulais Actualizado"

    async def test_microchip_duplicado_otra_mascota(self, mock_db):
        existing = MagicMock(spec=Mascota)
        existing.id = "otra"
        existing.microchip_id = "ABC999"
        mock_db.execute.return_value = MagicMock(scalar_one_or_none=MagicMock(return_value=existing))

        from app.schemas.mascota import MascotaUpdate
        data = MascotaUpdate(microchip_id="ABC999")
        mascota, error = await actualizar_mascota(mock_db, "masc-1", data)
        assert mascota is None
        assert error == "Microchip ya registrado en otra mascota"

    async def test_update_no_existente(self, mock_db):
        mock_db.execute.return_value = MagicMock(scalar_one_or_none=MagicMock(return_value=None))

        from app.schemas.mascota import MascotaUpdate
        data = MascotaUpdate(name="Nuevo")

        with patch("app.services.mascota_service.update_mascota", new_callable=AsyncMock, return_value=None):
            mascota, error = await actualizar_mascota(mock_db, "no-existe", data)
        assert mascota is None
        assert error is None


class TestDesactivarAutoProteccion:
    """Garantiza que un admin no pueda desactivarse a sí mismo."""

    async def test_auto_desactivacion_bloqueada(self, mock_db, admin_user):
        mock_db.get.return_value = admin_user
        ok, error = await desactivar_usuario(mock_db, "admin-id", current_user_id="admin-id")
        assert ok is False
        assert error == "No puedes desactivar tu propia cuenta"
        assert admin_user.is_active is True
        mock_db.commit.assert_not_awaited()

    async def test_desactivar_otro_admin_ok(self, mock_db, admin_user):
        """Un admin puede desactivar a OTRO admin distinto de sí mismo."""
        mock_db.get.return_value = admin_user
        mock_scalar = MagicMock()
        mock_scalar.scalar.return_value = 1
        mock_db.execute.return_value = mock_scalar
        ok, error = await desactivar_usuario(mock_db, "admin-id", current_user_id="otro-admin-id")
        assert ok is True
        assert error is None
        assert admin_user.is_active is False
        mock_db.commit.assert_awaited_once()


class TestActualizarAutoProteccion:
    """Garantiza que un admin no pueda auto-degradarse ni auto-desactivarse vía PATCH."""

    async def test_auto_degradacion_rol_bloqueada(self, mock_db, admin_user):
        mock_db.execute.return_value = MagicMock(scalar_one_or_none=MagicMock(return_value=admin_user))
        from app.schemas.usuario import UsuarioUpdate
        data = UsuarioUpdate(role=UserRole.ASSISTANT)

        with patch("app.crud.usuario.update_usuario", new_callable=AsyncMock) as mock_update:
            updated, error = await actualizar_usuario(mock_db, "admin-id", data, current_user_id="admin-id")
        assert updated is None
        assert error == "No puedes degradar tu propio rol"
        mock_update.assert_not_called()

    async def test_auto_desactivacion_bloqueada(self, mock_db, admin_user):
        mock_db.execute.return_value = MagicMock(scalar_one_or_none=MagicMock(return_value=admin_user))
        from app.schemas.usuario import UsuarioUpdate
        data = UsuarioUpdate(is_active=False)

        with patch("app.crud.usuario.update_usuario", new_callable=AsyncMock) as mock_update:
            updated, error = await actualizar_usuario(mock_db, "admin-id", data, current_user_id="admin-id")
        assert updated is None
        assert error == "No puedes desactivar tu propia cuenta"
        mock_update.assert_not_called()

    async def test_auto_cambio_rol_a_admin_ok(self, mock_db, admin_user):
        """Un admin re-confirmando su rol ADMIN sobre sí mismo está permitido."""
        mock_db.execute.return_value = MagicMock(scalar_one_or_none=MagicMock(return_value=admin_user))
        from app.schemas.usuario import UsuarioUpdate
        data = UsuarioUpdate(role=UserRole.ADMIN)

        with patch("app.crud.usuario.update_usuario", new_callable=AsyncMock, return_value=admin_user) as mock_update:
            updated, error = await actualizar_usuario(mock_db, "admin-id", data, current_user_id="admin-id")
        assert error is None
        assert updated is admin_user
        mock_update.assert_awaited_once()

    async def test_actualizar_otro_usuario_sin_current_user_id(self, mock_db, admin_user):
        """Sin current_user_id (legacy), cualquier update cae al CRUD."""
        mock_db.execute.return_value = MagicMock(scalar_one_or_none=MagicMock(return_value=admin_user))
        from app.schemas.usuario import UsuarioUpdate
        data = UsuarioUpdate(role=UserRole.ASSISTANT)

        with patch("app.crud.usuario.update_usuario", new_callable=AsyncMock, return_value=admin_user) as mock_update:
            updated, error = await actualizar_usuario(mock_db, "admin-id", data)
        assert error is None
        assert updated is admin_user
        mock_update.assert_awaited_once()
