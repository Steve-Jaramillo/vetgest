from datetime import date
from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.services.reporte_service import get_dashboard_stats, get_atenciones_report, get_mascotas_report
from app.dependencies.auth import get_current_user, require_role
from app.models.usuario import Usuario, UserRole

router = APIRouter(dependencies=[Depends(get_current_user)])


@router.get("/dashboard")
async def dashboard(db: AsyncSession = Depends(get_db), _: Usuario = Depends(require_role(UserRole.ADMIN))):
    return await get_dashboard_stats(db)


@router.get("/atenciones")
async def reporte_atenciones(
    desde: date | None = None,
    hasta: date | None = None,
    db: AsyncSession = Depends(get_db),
    _: Usuario = Depends(require_role(UserRole.ADMIN, UserRole.VETERINARIAN)),
):
    return await get_atenciones_report(db, desde, hasta)


@router.get("/pets")
async def reporte_mascotas(db: AsyncSession = Depends(get_db), _: Usuario = Depends(require_role(UserRole.ADMIN, UserRole.VETERINARIAN))):
    return await get_mascotas_report(db)
