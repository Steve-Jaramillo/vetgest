from datetime import datetime
from pydantic import BaseModel, Field

from app.models.mascota import Species, Sex


class _MascotaBaseFields(BaseModel):
    name: str = Field(min_length=1)
    species: Species
    breed: str | None = None
    sex: Sex
    birth_date: datetime | None = None
    approximate_age: str | None = None
    weight: float | None = Field(None, gt=0)
    color: str | None = None
    fur_type: str | None = None
    microchip_id: str | None = None
    is_sterilized: bool = False
    sterilization_date: datetime | None = None
    photo_url: str | None = None
    notes: str | None = None
    rcm_id: str | None = None


class MascotaCreate(_MascotaBaseFields):
    owner_id: str


class MascotaCreateSinOwner(_MascotaBaseFields):
    pass


class MascotaUpdate(BaseModel):
    name: str | None = Field(None, min_length=1)
    species: Species | None = None
    breed: str | None = None
    sex: Sex | None = None
    birth_date: datetime | None = None
    approximate_age: str | None = None
    weight: float | None = Field(None, gt=0)
    color: str | None = None
    fur_type: str | None = None
    microchip_id: str | None = None
    is_sterilized: bool | None = None
    sterilization_date: datetime | None = None
    photo_url: str | None = None
    status: str | None = None
    notes: str | None = None
    rcm_id: str | None = None


class MascotaResponse(BaseModel):
    id: str
    name: str
    species: str
    breed: str | None = None
    sex: str
    birth_date: datetime | None = None
    approximate_age: str | None = None
    weight: float | None = None
    color: str | None = None
    fur_type: str | None = None
    microchip_id: str | None = None
    is_sterilized: bool
    sterilization_date: datetime | None = None
    photo_url: str | None = None
    status: str
    rcm_id: str | None = None
    notes: str | None = None
    owner_id: str
    owner_name: str = ""
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class MascotaList(BaseModel):
    items: list[MascotaResponse]
    total: int
    page: int
    limit: int
