import uuid
from datetime import datetime
from sqlalchemy import String, DateTime, Float, Text, func, Index, desc
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class Propietario(Base):
    __tablename__ = "propietarios"
    __table_args__ = (
        Index(
            "ix_propietarios_full_name_trgm",
            "full_name",
            postgresql_using="gin",
            postgresql_ops={"full_name": "gin_trgm_ops"},
        ),
        Index("ix_propietarios_created_at", desc("created_at")),
    )

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    full_name: Mapped[str] = mapped_column("full_name", String(255), nullable=False)
    rut: Mapped[str] = mapped_column(String(12), unique=True, nullable=False, index=True)
    email: Mapped[str | None] = mapped_column(String(255), nullable=True)
    phone: Mapped[str] = mapped_column(String(20), nullable=False)
    alternative_phone: Mapped[str | None] = mapped_column("alternative_phone", String(20), nullable=True)
    address_street: Mapped[str] = mapped_column("address_street", String(255), nullable=False)
    address_number: Mapped[str] = mapped_column("address_number", String(20), nullable=False)
    address_sector: Mapped[str] = mapped_column("address_sector", String(255), nullable=False)
    commune: Mapped[str] = mapped_column(String(100), nullable=False, default="Santiago")
    region: Mapped[str] = mapped_column(String(100), nullable=False, default="Maule")
    latitude: Mapped[float | None] = mapped_column(Float, nullable=True)
    longitude: Mapped[float | None] = mapped_column(Float, nullable=True)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column("created_at", DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column("updated_at", DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    mascotas = relationship("Mascota", back_populates="propietario", cascade="all, delete-orphan")
