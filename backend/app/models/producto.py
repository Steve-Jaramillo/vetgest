import uuid
from datetime import datetime
from sqlalchemy import String, Integer, DateTime, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class Producto(Base):
    __tablename__ = "productos"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    category: Mapped[str] = mapped_column(String(50), nullable=False)  # vaccine, medicine, supply, equipment
    batch_number: Mapped[str | None] = mapped_column("batch_number", String(100), nullable=True)
    quantity: Mapped[int] = mapped_column(nullable=False, default=0)
    unit: Mapped[str] = mapped_column(String(50), nullable=False)
    minimum_stock: Mapped[int] = mapped_column("minimum_stock", nullable=False, default=5)
    expiration_date: Mapped[datetime | None] = mapped_column("expiration_date", DateTime(timezone=True), nullable=True)
    supplier: Mapped[str | None] = mapped_column(String(255), nullable=True)
    last_restocked_at: Mapped[datetime | None] = mapped_column("last_restocked_at", DateTime(timezone=True), nullable=True)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column("created_at", DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column("updated_at", DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    movimientos = relationship("MovimientoStock", back_populates="producto", cascade="all, delete-orphan")
