from datetime import datetime
from pydantic import BaseModel, EmailStr, Field

from app.models.usuario import UserRole


class UsuarioCreate(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8)
    full_name: str = Field(min_length=1)
    role: UserRole = UserRole.ASSISTANT


class UsuarioUpdate(BaseModel):
    full_name: str | None = Field(None, min_length=1)
    email: EmailStr | None = None
    password: str | None = Field(None, min_length=8)
    role: UserRole | None = None
    is_active: bool | None = None


class UsuarioResponse(BaseModel):
    id: str
    email: str
    full_name: str
    role: str
    is_active: bool
    last_login: datetime | None = None
    created_at: datetime

    model_config = {"from_attributes": True}


class UsuarioList(BaseModel):
    items: list[UsuarioResponse]
    total: int
    page: int
    limit: int
