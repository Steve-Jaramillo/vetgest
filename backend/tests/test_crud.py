import pytest
from unittest.mock import MagicMock

from app.crud.propietario import (
    get_propietario,
    get_propietario_by_rut,
    list_propietarios,
    create_propietario,
    update_propietario,
    delete_propietario,
)


@pytest.fixture
def propietario_sample():
    p = MagicMock()
    p.id = "test-id"
    p.rut = "12345678-5"
    p.full_name = "Juan Pérez"
    p.email = "juan@example.com"
    p.phone = "+56912345678"
    p.address_street = "Calle 123"
    p.address_number = "456"
    p.address_sector = "Centro"
    p.commune = "Colbún"
    p.region = "Maule"
    return p


class TestGetPropietario:
    async def test_existente(self, mock_db, mock_scalar_result, propietario_sample):
        mock_db.execute.return_value = mock_scalar_result(value=propietario_sample)
        result = await get_propietario(mock_db, "test-id")
        assert result is propietario_sample
        mock_db.execute.assert_awaited_once()

    async def test_no_existente(self, mock_db, mock_scalar_result):
        mock_db.execute.return_value = mock_scalar_result(value=None)
        result = await get_propietario(mock_db, "no-existe")
        assert result is None


class TestGetPropietarioByRut:
    async def test_existente(self, mock_db, mock_scalar_result, propietario_sample):
        mock_db.execute.return_value = mock_scalar_result(value=propietario_sample)
        result = await get_propietario_by_rut(mock_db, "12345678-5")
        assert result is propietario_sample

    async def test_no_existente(self, mock_db, mock_scalar_result):
        mock_db.execute.return_value = mock_scalar_result(value=None)
        result = await get_propietario_by_rut(mock_db, "00-0")
        assert result is None


class TestListPropietarios:
    async def test_sin_search(self, mock_db, mock_scalar_result, propietario_sample):
        mock_db.execute.return_value = mock_scalar_result(value=2, all_values=[propietario_sample])
        results, total = await list_propietarios(mock_db, page=1, limit=20)
        assert total == 2
        assert len(results) == 1
        assert results[0] is propietario_sample

    async def test_con_search(self, mock_db, mock_scalar_result, propietario_sample):
        mock_db.execute.return_value = mock_scalar_result(value=1, all_values=[propietario_sample])
        results, total = await list_propietarios(mock_db, search="Juan")
        assert total == 1

    async def test_pagina_vacia(self, mock_db, mock_scalar_result):
        mock_db.execute.return_value = mock_scalar_result(value=0, all_values=[])
        results, total = await list_propietarios(mock_db, page=99)
        assert total == 0
        assert results == []


class TestCreatePropietario:
    async def test_creacion(self, mock_db):
        from app.schemas.propietario import PropietarioCreate
        data = PropietarioCreate(
            rut="11111111-1",
            full_name="Juan Pérez",
            email="juan@example.com",
            phone="+56912345678",
            address_street="Calle 123",
            address_number="456",
            address_sector="Centro",
        )
        result = await create_propietario(mock_db, data)
        assert result.rut == "11111111-1"
        mock_db.add.assert_called_once()
        mock_db.commit.assert_awaited_once()
        mock_db.refresh.assert_awaited_once()


class TestUpdatePropietario:
    async def test_existente(self, mock_db, mock_scalar_result, propietario_sample):
        mock_db.execute.return_value = mock_scalar_result(value=propietario_sample)
        from app.schemas.propietario import PropietarioUpdate
        data = PropietarioUpdate(full_name="Juan Actualizado")
        result = await update_propietario(mock_db, "test-id", data)
        assert result is not None
        assert result.full_name == "Juan Actualizado"

    async def test_no_existente(self, mock_db, mock_scalar_result):
        mock_db.execute.return_value = mock_scalar_result(value=None)
        from app.schemas.propietario import PropietarioUpdate
        result = await update_propietario(mock_db, "no-existe", PropietarioUpdate())
        assert result is None


class TestDeletePropietario:
    async def test_existente(self, mock_db, mock_scalar_result, propietario_sample):
        mock_db.execute.return_value = mock_scalar_result(value=propietario_sample)
        result = await delete_propietario(mock_db, "test-id")
        assert result is True
        mock_db.delete.assert_called_once()
        mock_db.commit.assert_awaited_once()

    async def test_no_existente(self, mock_db, mock_scalar_result):
        mock_db.execute.return_value = mock_scalar_result(value=None)
        result = await delete_propietario(mock_db, "no-existe")
        assert result is False
        mock_db.delete.assert_not_called()
