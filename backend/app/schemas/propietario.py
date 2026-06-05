from datetime import datetime
from pydantic import BaseModel, field_validator

from app.utils.validators import validate_rut


class PropietarioCreate(BaseModel):
    full_name: str
    rut: str
    email: str | None = None
    phone: str
    alternative_phone: str | None = None
    address_street: str
    address_number: str
    address_sector: str
    commune: str = "Colbún"
    latitude: float | None = None
    longitude: float | None = None
    notes: str | None = None

    @field_validator("rut")
    @classmethod
    def validate_rut(cls, v: str) -> str:
        return validate_rut(v)


class PropietarioUpdate(BaseModel):
    full_name: str | None = None
    rut: str | None = None
    email: str | None = None
    phone: str | None = None
    alternative_phone: str | None = None
    address_street: str | None = None
    address_number: str | None = None
    address_sector: str | None = None
    commune: str | None = None
    latitude: float | None = None
    longitude: float | None = None
    notes: str | None = None

    @field_validator("rut")
    @classmethod
    def validate_rut(cls, v: str | None) -> str | None:
        return validate_rut(v)


class PropietarioResponse(BaseModel):
    id: str
    full_name: str
    rut: str
    email: str | None = None
    phone: str
    alternative_phone: str | None = None
    address_street: str
    address_number: str
    address_sector: str
    commune: str
    region: str
    latitude: float | None = None
    longitude: float | None = None
    notes: str | None = None
    created_at: datetime
    updated_at: datetime
    mascotas_count: int = 0

    model_config = {"from_attributes": True}


class PropietarioList(BaseModel):
    items: list[PropietarioResponse]
    total: int
    page: int
    limit: int
