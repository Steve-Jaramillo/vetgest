from datetime import datetime, timezone
from decimal import Decimal
from pydantic import BaseModel, Field, model_validator

from app.models.atencion import ConsultationType


class ProductoUsado(BaseModel):
    producto_id: str
    quantity: int = Field(gt=0)


class AtencionCreate(BaseModel):
    pet_id: str
    type: ConsultationType
    anamnesis: str = Field(min_length=1)
    diagnosis: str = Field(min_length=1)
    treatment: str | None = None
    observations: str | None = None
    is_follow_up: bool = False
    follow_up_date: datetime | None = None
    cost: Decimal | None = Field(None, gt=Decimal("0"))
    productos: list[ProductoUsado] = []

    @model_validator(mode="after")
    def _validate_follow_up(self) -> "AtencionCreate":
        if self.is_follow_up:
            if self.follow_up_date is None:
                raise ValueError("follow_up_date es obligatorio cuando is_follow_up es True")
            if self.follow_up_date <= datetime.now(timezone.utc):
                raise ValueError("follow_up_date debe ser posterior a la fecha actual")
        return self


class AtencionUpdate(BaseModel):
    type: ConsultationType | None = None
    anamnesis: str | None = Field(None, min_length=1)
    diagnosis: str | None = Field(None, min_length=1)
    treatment: str | None = None
    observations: str | None = None
    is_follow_up: bool | None = None
    follow_up_date: datetime | None = None
    cost: Decimal | None = None


class ProductoUsadoResponse(BaseModel):
    id: str
    producto_id: str
    quantity: int
    producto_nombre: str = ""

    model_config = {"from_attributes": True}


class AtencionResponse(BaseModel):
    id: str
    pet_id: str
    pet_name: str = ""
    veterinarian_id: str
    veterinarian_name: str = ""
    date: datetime
    type: str
    anamnesis: str
    diagnosis: str
    treatment: str | None = None
    observations: str | None = None
    is_follow_up: bool
    follow_up_date: datetime | None = None
    cost: Decimal | None = None
    created_at: datetime
    productos_usados: list[ProductoUsadoResponse] = []

    model_config = {"from_attributes": True}


class AtencionList(BaseModel):
    items: list[AtencionResponse]
    total: int
    page: int
    limit: int
