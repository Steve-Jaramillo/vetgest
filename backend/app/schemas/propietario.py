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
    region: str = "Maule"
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
    region: str | None = None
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


class RegistroAtomicoCreate(BaseModel):
    """Payload para crear Propietario + Mascota en una sola operación atómica."""

    propietario: PropietarioCreate
    mascota: "MascotaCreateSinOwner"


class RegistroAtomicoResponse(BaseModel):
    """Respuesta del registro atómico: ambos recursos con sus ids."""

    propietario: PropietarioResponse
    mascota: "MascotaResponse"


from app.schemas.mascota import MascotaCreateSinOwner, MascotaResponse  # noqa: E402

RegistroAtomicoCreate.model_rebuild()
RegistroAtomicoResponse.model_rebuild()
