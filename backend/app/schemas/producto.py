from datetime import datetime
from pydantic import BaseModel, Field

from app.models.movimiento_stock import MovementType


class ProductoCreate(BaseModel):
    name: str = Field(min_length=1)
    category: str = Field(min_length=1)
    batch_number: str | None = None
    quantity: int = Field(default=0, ge=0)
    unit: str = Field(min_length=1)
    minimum_stock: int = Field(default=5, ge=0)
    expiration_date: datetime | None = None
    supplier: str | None = None
    notes: str | None = None


class ProductoUpdate(BaseModel):
    name: str | None = Field(None, min_length=1)
    category: str | None = None
    batch_number: str | None = None
    quantity: int | None = Field(None, ge=0)
    unit: str | None = None
    minimum_stock: int | None = Field(None, ge=0)
    expiration_date: datetime | None = None
    supplier: str | None = None
    notes: str | None = None


class MovimientoCreate(BaseModel):
    type: MovementType
    quantity: int = Field(gt=0)
    reason: str = Field(min_length=1)


class ProductoResponse(BaseModel):
    id: str
    name: str
    category: str
    batch_number: str | None = None
    quantity: int
    unit: str
    minimum_stock: int
    expiration_date: datetime | None = None
    supplier: str | None = None
    notes: str | None = None
    created_at: datetime
    updated_at: datetime
    is_low_stock: bool = False
    is_expired: bool = False

    model_config = {"from_attributes": True}


class ProductoList(BaseModel):
    items: list[ProductoResponse]
    total: int
    page: int
    limit: int


class MovimientoResponse(BaseModel):
    id: str
    producto_id: str
    type: str
    quantity: int
    reason: str
    created_at: datetime

    model_config = {"from_attributes": True}


class MovimientoList(BaseModel):
    items: list[MovimientoResponse]
    total: int
    page: int
    limit: int
