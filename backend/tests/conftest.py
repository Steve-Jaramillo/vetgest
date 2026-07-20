from unittest.mock import AsyncMock, MagicMock, create_autospec

import pytest
from sqlalchemy.ext.asyncio import AsyncSession


@pytest.fixture
def mock_db():
    db = create_autospec(AsyncSession, instance=True)
    db.execute = AsyncMock()
    db.get = AsyncMock()
    db.add = MagicMock()
    db.flush = AsyncMock()
    db.commit = AsyncMock()
    db.refresh = AsyncMock()
    db.delete = AsyncMock()
    db.close = AsyncMock()
    return db


@pytest.fixture
def mock_scalar_result():
    def _make(value=None, all_values=None):
        mock = MagicMock()
        mock.scalar = MagicMock(return_value=value)
        mock.scalar_one_or_none = MagicMock(return_value=value)
        mock.scalar_one = MagicMock(return_value=value)
        mock.scalars = MagicMock()
        mock.scalars.return_value.all = MagicMock(return_value=all_values or [])
        return mock
    return _make
