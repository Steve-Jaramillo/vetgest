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
        mock_db.execute.return_value = MagicMock(scalar_one_or_none=MagicMock(return_value=None))
        data = _propietario_create_payload()

        propietario, error = await registrar_propietario(mock_db, data)
        assert error is None
        assert propietario is not None
        mock_db.add.assert_called_once()
        mock_db.commit.assert_awaited_once()
        mock_db.refresh.assert_awaited_once()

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
        mock_db.execute.return_value = MagicMock(scalar_one_or_none=MagicMock(return_value=None))
        data = RegistroAtomicoCreate(
            propietario=_propietario_create_payload(),
            mascota=_mascota_sin_owner_payload(microchip_id="CHIP001"),
        )

        resultado, error = await registrar_propietario_con_mascota(mock_db, data)
        assert error is None
        propietario, mascota = resultado
        assert isinstance(propietario, Propietario)
        assert isinstance(mascota, Mascota)
        # owner_id debe quedar vinculado tras el flush
        assert mascota.owner_id == propietario.id
        # Transacción atómica: un solo commit, dos flush (no commit intermedio)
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
        """Si db.flush lanza, el service hace rollback y repropaga."""
        mock_db.execute.return_value = MagicMock(scalar_one_or_none=MagicMock(return_value=None))
        mock_db.flush.side_effect = RuntimeError("boom de BD")

        data = RegistroAtomicoCreate(
            propietario=_propietario_create_payload(),
            mascota=_mascota_sin_owner_payload(),
        )
        with pytest.raises(RuntimeError):
            await registrar_propietario_con_mascota(mock_db, data)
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
