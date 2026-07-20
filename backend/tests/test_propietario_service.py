"""
Tests para el registro atómico Propietario + Mascota y validaciones nuevas.

Patrón: mocks de AsyncSession (ver conftest.mock_db) + patch de crud functions,
alineado con backend/tests/test_services.py.
"""
from datetime import datetime, timedelta, timezone
from decimal import Decimal
from unittest.mock import AsyncMock, MagicMock, patch

import pytest
from pydantic import ValidationError

from app.models.mascota import Species, Sex
from app.models.propietario import Propietario
from app.models.mascota import Mascota
from app.services.propietario_service import (
    registrar_propietario,
    registrar_propietario_con_mascota,
)
from app.schemas.propietario import PropietarioCreate, RegistroAtomicoCreate
from app.schemas.mascota import MascotaCreateSinOwner
from app.schemas.atencion import AtencionCreate
from app.models.atencion import ConsultationType


def _propietario_create_payload(rut: str = "11111111-1") -> PropietarioCreate:
    return PropietarioCreate(
        full_name="Juan Pérez",
        rut=rut,
        email="juan@example.com",
        phone="+56912345678",
        address_street="Calle 123",
        address_number="456",
        address_sector="Centro",
    )


def _mascota_sin_owner_payload(microchip_id: str | None = None) -> MascotaCreateSinOwner:
    return MascotaCreateSinOwner(
        name="Firulais",
        species=Species.DOG,
        sex=Sex.MALE,
        breed="Labrador",
        color="Dorado",
        microchip_id=microchip_id,
    )


class TestRegistrarPropietario:
    async def test_creacion_exitosa(self, mock_db):
        propietario_mock = MagicMock(spec=Propietario)
        propietario_mock.id = "p-test-1"
        # primer execute: get_propietario_by_rut → None
        # segundo execute: select(Propietario).options(...) → propietario_mock
        mock_db.execute.side_effect = [
            MagicMock(scalar_one_or_none=MagicMock(return_value=None)),
            MagicMock(scalar_one=MagicMock(return_value=propietario_mock)),
        ]
        data = _propietario_create_payload()

        propietario, error = await registrar_propietario(mock_db, data)
        assert error is None
        assert propietario is propietario_mock
        mock_db.add.assert_called_once()
        mock_db.commit.assert_awaited_once()

    async def test_rut_duplicado(self, mock_db):
        existing = MagicMock(spec=Propietario)
        mock_db.execute.return_value = MagicMock(scalar_one_or_none=MagicMock(return_value=existing))
        data = _propietario_create_payload()

        propietario, error = await registrar_propietario(mock_db, data)
        assert propietario is None
        assert error == "RUT ya registrado"
        mock_db.add.assert_not_called()
        mock_db.commit.assert_not_awaited()


class TestRegistroAtomico:
    async def test_registro_atomico_ok(self, mock_db):
        """Caso feliz: ni RUT ni microchip duplicados → commit único."""
        prop_mock = MagicMock(spec=Propietario)
        prop_mock.id = "p-atom-1"
        masc_mock = MagicMock(spec=Mascota)
        masc_mock.id = "m-atom-1"
        masc_mock.owner_id = prop_mock.id

        # execute calls:
        # 1. get_propietario_by_rut → None
        # 2. get_mascota_by_microchip → None
        # 3. select(Propietario).options(...) → prop_mock
        # 4. select(Mascota).options(...) → masc_mock
        mock_db.execute.side_effect = [
            MagicMock(scalar_one_or_none=MagicMock(return_value=None)),
            MagicMock(scalar_one_or_none=MagicMock(return_value=None)),
            MagicMock(scalar_one=MagicMock(return_value=prop_mock)),
            MagicMock(scalar_one=MagicMock(return_value=masc_mock)),
        ]

        data = RegistroAtomicoCreate(
            propietario=_propietario_create_payload(),
            mascota=_mascota_sin_owner_payload(microchip_id="CHIP001"),
        )

        resultado, error = await registrar_propietario_con_mascota(mock_db, data)
        assert error is None
        propietario, mascota = resultado
        assert propietario is prop_mock
        assert mascota is masc_mock
        assert mascota.owner_id == propietario.id
        mock_db.commit.assert_awaited_once()
        assert mock_db.flush.await_count == 2
        mock_db.rollback.assert_not_awaited()

    async def test_rollback_rut_duplicado(self, mock_db):
        """RUT ya existe → no se inserta nada, rollback (se所需 por el try/except)."""
        existing = MagicMock(spec=Propietario)
        mock_db.execute.return_value = MagicMock(scalar_one_or_none=MagicMock(return_value=existing))
        data = RegistroAtomicoCreate(
            propietario=_propietario_create_payload(),
            mascota=_mascota_sin_owner_payload(),
        )

        resultado, error = await registrar_propietario_con_mascota(mock_db, data)
        assert resultado is None
        assert error == "RUT ya registrado"
        mock_db.add.assert_not_called()
        mock_db.commit.assert_not_awaited()

    async def test_rollback_microchip_duplicado(self, mock_db):
        """RUT libre pero microchip duplicado -> aborta antes de insertar."""
        # Primera query (get_propietario_by_rut) -> None
        # Segunda query (get_mascota_by_microchip) -> existing mascota
        rut_libre = MagicMock(scalar_one_or_none=MagicMock(return_value=None))
        mascota_existente = MagicMock(spec=Mascota)
        microchip_duplicado = MagicMock(scalar_one_or_none=MagicMock(return_value=mascota_existente))
        mock_db.execute.side_effect = [rut_libre, microchip_duplicado]

        data = RegistroAtomicoCreate(
            propietario=_propietario_create_payload(),
            mascota=_mascota_sin_owner_payload(microchip_id="DUP"),
        )

        resultado, error = await registrar_propietario_con_mascota(mock_db, data)
        assert resultado is None
        assert error == "Microchip ya registrado"
        mock_db.add.assert_not_called()
        mock_db.commit.assert_not_awaited()

    async def test_rollback_ante_excepcion_interna(self, mock_db):
        """Si db.flush lanza, el servicio hace rollback y retorna error descriptivo."""
        mock_db.execute.return_value = MagicMock(scalar_one_or_none=MagicMock(return_value=None))
        mock_db.flush.side_effect = RuntimeError("boom de BD")

        data = RegistroAtomicoCreate(
            propietario=_propietario_create_payload(),
            mascota=_mascota_sin_owner_payload(),
        )
        resultado, error = await registrar_propietario_con_mascota(mock_db, data)
        assert resultado is None
        assert "revertida" in error
        mock_db.rollback.assert_awaited_once()
        mock_db.commit.assert_not_awaited()


class TestAtencionCreateValidaciones:
    def test_cost_negativo_rechazado(self):
        with pytest.raises(ValidationError):
            AtencionCreate(
                pet_id="pet-1",
                type=ConsultationType.CHECKUP,
                anamnesis="anamnesis",
                diagnosis="diagnosis",
                cost=Decimal("-10"),
            )

    def test_cost_cero_rechazado(self):
        with pytest.raises(ValidationError):
            AtencionCreate(
                pet_id="pet-1",
                type=ConsultationType.CHECKUP,
                anamnesis="anamnesis",
                diagnosis="diagnosis",
                cost=Decimal("0"),
            )

    def test_cost_positivo_aceptado(self):
        a = AtencionCreate(
            pet_id="pet-1",
            type=ConsultationType.CHECKUP,
            anamnesis="anamnesis",
            diagnosis="diagnosis",
            cost=Decimal("1500"),
        )
        assert a.cost == Decimal("1500")

    def test_follow_up_sin_fecha_rechazado(self):
        with pytest.raises(ValidationError, match="follow_up_date es obligatorio"):
            AtencionCreate(
                pet_id="pet-1",
                type=ConsultationType.CHECKUP,
                anamnesis="anamnesis",
                diagnosis="diagnosis",
                is_follow_up=True,
                follow_up_date=None,
            )

    def test_follow_up_pasado_rechazado(self):
        with pytest.raises(ValidationError, match="posterior a la fecha actual"):
            AtencionCreate(
                pet_id="pet-1",
                type=ConsultationType.CHECKUP,
                anamnesis="anamnesis",
                diagnosis="diagnosis",
                is_follow_up=True,
                follow_up_date=datetime.now(timezone.utc) - timedelta(days=1),
            )

    def test_follow_up_futuro_ok(self):
        future = datetime.now(timezone.utc) + timedelta(days=7)
        a = AtencionCreate(
            pet_id="pet-1",
            type=ConsultationType.CHECKUP,
            anamnesis="anamnesis",
            diagnosis="diagnosis",
            is_follow_up=True,
            follow_up_date=future,
        )
        assert a.follow_up_date == future


class TestPropietarioCreateRegion:
    def test_region_default_maule(self):
        p = _propietario_create_payload()
        assert p.region == "Maule"

    def test_region_personalizada(self):
        p = PropietarioCreate(
            full_name="Ana",
            rut="11111111-1",
            phone="+56912345678",
            address_street="Calle 1",
            address_number="2",
            address_sector="Centro",
            region="Ñuble",
        )
        assert p.region == "Ñuble"


class TestAtencionUpdateValidaciones:
    """Valida simetría de reglas con AtencionCreate (semántica estricta PATCH)."""

    def test_patch_cost_negativo_rechazado(self):
        from app.schemas.atencion import AtencionUpdate
        with pytest.raises(ValidationError):
            AtencionUpdate(cost=Decimal("-5"))

    def test_patch_cost_cero_rechazado(self):
        from app.schemas.atencion import AtencionUpdate
        with pytest.raises(ValidationError):
            AtencionUpdate(cost=Decimal("0"))

    def test_patch_sin_ningun_campo_ok(self):
        """PATCH vacío (todo None) no dispara validación."""
        from app.schemas.atencion import AtencionUpdate
        u = AtencionUpdate()
        assert u.is_follow_up is None
        assert u.follow_up_date is None

    def test_patch_is_follow_up_true_solo_sin_fecha_rechazado(self):
        from app.schemas.atencion import AtencionUpdate
        with pytest.raises(ValidationError, match="follow_up_date es obligatorio"):
            AtencionUpdate(is_follow_up=True)

    def test_patch_follow_up_date_solo_sin_flag_ok(self):
        """
        Enviar sólo follow_up_date (is_follow_up=None no enviado) es válido:
        el validator en mode=after no distingue None-nenviado de None-explicito,
        así que lo acepta (no hay forma de inferir la inconsistencia parcial).
        """
        from app.schemas.atencion import AtencionUpdate
        future = datetime.now(timezone.utc) + timedelta(days=3)
        u = AtencionUpdate(follow_up_date=future)
        assert u.follow_up_date == future

    def test_patch_ambos_consistentes_futuro_ok(self):
        from app.schemas.atencion import AtencionUpdate
        future = datetime.now(timezone.utc) + timedelta(days=3)
        u = AtencionUpdate(is_follow_up=True, follow_up_date=future)
        assert u.is_follow_up is True
        assert u.follow_up_date == future

    def test_patch_ambos_consistentes_pasado_rechazado(self):
        from app.schemas.atencion import AtencionUpdate
        past = datetime.now(timezone.utc) - timedelta(days=3)
        with pytest.raises(ValidationError, match="posterior a la fecha actual"):
            AtencionUpdate(is_follow_up=True, follow_up_date=past)

    def test_patch_desactivar_seguimiento_ok(self):
        """
        PATCH para desactivar seguimiento: is_follow_up=False + follow_up_date=None.
        Válido: significa 'ya no es seguimiento y limpia la fecha'.
        """
        from app.schemas.atencion import AtencionUpdate
        u = AtencionUpdate(is_follow_up=False, follow_up_date=None)
        assert u.is_follow_up is False
        assert u.follow_up_date is None

    def test_patch_is_follow_up_false_con_fecha_rechazado(self):
        """is_follow_up=False con follow_up_date puesto es inconsistente."""
        from app.schemas.atencion import AtencionUpdate
        future = datetime.now(timezone.utc) + timedelta(days=3)
        with pytest.raises(ValidationError, match="solo es válido cuando is_follow_up es True"):
            AtencionUpdate(is_follow_up=False, follow_up_date=future)


class TestMascotasCountRegresion:
    """
    Tests de regresión que documentan la dependencia del cálculo de
    `mascotas_count` en `PropietarioResponse` con `selectinload(Propietario.mascotas)`.

    El esquema usa `model_config = from_attributes=True`; si el ORM Propietario
    NO tiene `mascotas` cargadas (lazy), `_propietario_to_response` usa
    hasattr/else 0 para no romper. Estos tests blindan ese comportamiento.
    """

    def test_proietario_sin_mascotas_devuelve_count_cero(self):
        """Propietario ORM sin atributo `mascotas` -> mascotas_count=0 (no lanza)."""
        from app.api.propietarios import _propietario_to_response
        from datetime import datetime as _dt

        p = MagicMock()
        p.id = "p-1"
        p.full_name = "Juan"
        p.rut = "11111111-1"
        p.email = None
        p.phone = "+56912345678"
        p.alternative_phone = None
        p.address_street = "Calle 1"
        p.address_number = "2"
        p.address_sector = "Centro"
        p.commune = "Colbún"
        p.region = "Maule"
        p.latitude = None
        p.longitude = None
        p.notes = None
        p.created_at = _dt.now(timezone.utc)
        p.updated_at = _dt.now(timezone.utc)
        # No se define `p.mascotas` -> hasattr devuelve False

        resp = _propietario_to_response(p)
        assert resp.mascotas_count == 0

    def test_propietario_con_mascotas_devuelve_count_correcto(self):
        """Propietario ORM con `mascotas` cargadas -> mascotas_count refleja el len."""
        from app.api.propietarios import _propietario_to_response
        from datetime import datetime as _dt

        p = MagicMock()
        p.id = "p-2"
        p.full_name = "Ana"
        p.rut = "22222222-2"
        p.email = None
        p.phone = "+56912345678"
        p.alternative_phone = None
        p.address_street = "Calle 2"
        p.address_number = "3"
        p.address_sector = "Centro"
        p.commune = "Colbún"
        p.region = "Maule"
        p.latitude = None
        p.longitude = None
        p.notes = None
        p.created_at = _dt.now(timezone.utc)
        p.updated_at = _dt.now(timezone.utc)
        p.mascotas = [MagicMock(), MagicMock(), MagicMock()]  # 3 mascotas

        resp = _propietario_to_response(p)
        assert resp.mascotas_count == 3
