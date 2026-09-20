import enum
import uuid
from datetime import datetime
from sqlalchemy import String, Boolean, DateTime, Enum as SAEnum, Float, Text, ForeignKey, func, Index, desc
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class Species(str, enum.Enum):
    DOG = "dog"
    CAT = "cat"
    OTHER = "other"

    @property
    def label_es(self) -> str:
        return {"dog": "Canino", "cat": "Felino", "other": "Otro"}.get(self.value, self.value)


class Sex(str, enum.Enum):
    MALE = "male"
    FEMALE = "female"

    @property
    def label_es(self) -> str:
        return {"male": "Macho", "female": "Hembra"}.get(self.value, self.value)


class PetStatus(str, enum.Enum):
    ACTIVE = "active"
    DECEASED = "deceased"
    TRANSFERRED = "transferred"


class Mascota(Base):
    __tablename__ = "mascotas"
    __table_args__ = (
        Index("ix_mascotas_owner_id", "owner_id"),
        Index("ix_mascotas_created_at", desc("created_at")),
        Index(
            "ix_mascotas_name_trgm",
            "name",
            postgresql_using="gin",
            postgresql_ops={"name": "gin_trgm_ops"},
        ),
    )

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    species: Mapped[Species] = mapped_column(SAEnum(Species), nullable=False)
    breed: Mapped[str | None] = mapped_column(String(255), nullable=True)
    sex: Mapped[Sex] = mapped_column(SAEnum(Sex), nullable=False)
    birth_date: Mapped[datetime | None] = mapped_column("birth_date", DateTime(timezone=True), nullable=True)
    approximate_age: Mapped[str | None] = mapped_column("approximate_age", String(50), nullable=True)
    weight: Mapped[float | None] = mapped_column(Float, nullable=True)
    color: Mapped[str | None] = mapped_column(String(100), nullable=True)
    fur_type: Mapped[str | None] = mapped_column("fur_type", String(50), nullable=True)
    microchip_id: Mapped[str | None] = mapped_column("microchip_id", String(50), unique=True, nullable=True)
    is_sterilized: Mapped[bool] = mapped_column("is_sterilized", Boolean, default=False)
    sterilization_date: Mapped[datetime | None] = mapped_column("sterilization_date", DateTime(timezone=True), nullable=True)
    photo_url: Mapped[str | None] = mapped_column("photo_url", String(500), nullable=True)
    status: Mapped[PetStatus] = mapped_column(SAEnum(PetStatus), nullable=False, default=PetStatus.ACTIVE)
    rcm_id: Mapped[str | None] = mapped_column("rcm_id", String(100), nullable=True)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    owner_id: Mapped[str] = mapped_column("owner_id", String(36), ForeignKey("propietarios.id"), nullable=False, index=True)
    created_at: Mapped[datetime] = mapped_column("created_at", DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column("updated_at", DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    propietario = relationship("Propietario", back_populates="mascotas")
    atenciones = relationship("Atencion", back_populates="mascota", cascade="all, delete-orphan")
