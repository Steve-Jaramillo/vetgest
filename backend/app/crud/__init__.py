from collections.abc import Awaitable, Callable
from typing import Any

from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import BaseModel


async def update_entity(
    db: AsyncSession,
    entity,
    data: BaseModel,
    *,
    exclude_unset: bool = True,
    reload_func: Callable[[], Awaitable[Any]] | None = None,
):
    update_data = data.model_dump(exclude_unset=exclude_unset)
    for key, value in update_data.items():
        setattr(entity, key, value)
    await db.commit()
    if reload_func:
        return await reload_func()
    await db.refresh(entity)
    return entity
