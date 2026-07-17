from datetime import datetime, timezone
from decimal import Decimal
from pydantic import BaseModel, Field, model_validator

from app.models.atencion import ConsultationType


def _check_follow_up_consistency(
    is_follow_up: bool | None,
    follow_up_date: datetime | None,
    *,
    is_patch: bool,
) -> None:
    """
    Validación de consistencia entre is_follow_up y follow_up_date.

    Limitación mode="after": no distingue "campo no enviado" vs "enviado como None",
    por lo que la regla aplicable es por valor final post-default.

    Reglas:
      - is_follow_up=True exige follow_up_date estrictamente futuro.
      - is_follow_up=False (explícito o default) con follow_up_date no nulo
        es inconsistencia.

    En PATCH, los None se interpretan como "no se envió" -> skip si is_follow_up
    es None o False.
    """
    now = datetime.now(timezone.utc)

    if is_follow_up is True:
        if follow_up_date is None:
            raise ValueError("follow_up_date es obligatorio cuando is_follow_up es True")
        if follow_up_date <= now:
            raise ValueError("follow_up_date debe ser posterior a la fecha actual")
    elif is_follow_up is False and not is_patch and follow_up_date is not None:
        raise ValueError("follow_up_date solo es válido cuando is_follow_up es True")
    elif is_patch and is_follow_up is False and follow_up_date is not None:
        # PATCH: si el usuario desactiva seguimiento pero dejó una fecha, es inconsistente.
        raise ValueError("follow_up_date solo es válido cuando is_follow_up es True")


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
        _check_follow_up_consistency(
            self.is_follow_up, self.follow_up_date, is_patch=False
        )
        return self


class AtencionUpdate(BaseModel):
    type: ConsultationType | None = None
    anamnesis: str | None = Field(None, min_length=1)
    diagnosis: str | None = Field(None, min_length=1)
    treatment: str | None = None
    observations: str | None = None
    is_follow_up: bool | None = None
    follow_up_date: datetime | None = None
    cost: Decimal | None = Field(None, gt=Decimal("0"))

    @model_validator(mode="after")
    def _validate_follow_up(self) -> "AtencionUpdate":
        _check_follow_up_consistency(
            self.is_follow_up, self.follow_up_date, is_patch=True
        )
        return self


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
