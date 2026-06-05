import enum
import uuid
from datetime import datetime
from sqlalchemy import String, Integer, DateTime, Enum as SAEnum, Text, ForeignKey, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class MovementType(str, enum.Enum):
    IN = "in"
    OUT = "out"
    EXPIRED = "expired"
    ADJUSTMENT = "adjustment"


class MovimientoStock(Base):
    __tablename__ = "movimientos_stock"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    producto_id: Mapped[str] = mapped_column("producto_id", String(36), ForeignKey("productos.id"), nullable=False, index=True)
    type: Mapped[MovementType] = mapped_column(SAEnum(MovementType), nullable=False)
    quantity: Mapped[int] = mapped_column(nullable=False)
    reason: Mapped[str] = mapped_column(Text, nullable=False)
    user_id: Mapped[str] = mapped_column("user_id", String(36), ForeignKey("usuarios.id"), nullable=False, index=True)
    created_at: Mapped[datetime] = mapped_column("created_at", DateTime(timezone=True), server_default=func.now())

    producto = relationship("Producto", back_populates="movimientos")
