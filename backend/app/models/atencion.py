import enum
import uuid
from datetime import datetime
from decimal import Decimal
from sqlalchemy import String, Boolean, DateTime, Enum as SAEnum, Text, ForeignKey, Numeric, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class ConsultationType(str, enum.Enum):
    CHECKUP = "checkup"
    EMERGENCY = "emergency"
    VACCINATION = "vaccination"
    SURGERY = "surgery"
    DEWORMING = "deworming"
    OTHER = "other"


class AtencionProducto(Base):
    __tablename__ = "atencion_productos"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    atencion_id: Mapped[str] = mapped_column("atencion_id", String(36), ForeignKey("atenciones.id"), nullable=False, index=True)
    producto_id: Mapped[str] = mapped_column("producto_id", String(36), ForeignKey("productos.id"), nullable=False, index=True)
    quantity: Mapped[int] = mapped_column(nullable=False, default=1)

    atencion = relationship("Atencion", back_populates="productos_usados")
    producto = relationship("Producto")


class Atencion(Base):
    __tablename__ = "atenciones"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    pet_id: Mapped[str] = mapped_column("pet_id", String(36), ForeignKey("mascotas.id"), nullable=False, index=True)
    veterinarian_id: Mapped[str] = mapped_column("veterinarian_id", String(36), ForeignKey("usuarios.id"), nullable=False, index=True)
    date: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    type: Mapped[ConsultationType] = mapped_column(SAEnum(ConsultationType), nullable=False)
    anamnesis: Mapped[str] = mapped_column(Text, nullable=False)
    diagnosis: Mapped[str] = mapped_column(Text, nullable=False)
    treatment: Mapped[str | None] = mapped_column(Text, nullable=True)
    observations: Mapped[str | None] = mapped_column(Text, nullable=True)
    is_follow_up: Mapped[bool] = mapped_column("is_follow_up", Boolean, default=False)
    follow_up_date: Mapped[datetime | None] = mapped_column("follow_up_date", DateTime(timezone=True), nullable=True)
    cost: Mapped[Decimal | None] = mapped_column(Numeric(10, 2), nullable=True)
    created_at: Mapped[datetime] = mapped_column("created_at", DateTime(timezone=True), server_default=func.now())

    mascota = relationship("Mascota", back_populates="atenciones")
    veterinario = relationship("Usuario", back_populates="atenciones")
    productos_usados = relationship("AtencionProducto", back_populates="atencion", cascade="all, delete-orphan")
