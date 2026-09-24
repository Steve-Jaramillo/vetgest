"""Generación de PDF — receta veterinaria (xhtml2pdf).

Documento municipal: membrete de la DMAO, datos del tutor y del paciente,
anamnesis, prescripción (Rp.) y cierre profesional con espacio para
timbre, firma y registro profesional.
"""
import io
from datetime import date
from html import escape

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from xhtml2pdf import pisa

from app.models.atencion import Atencion, AtencionProducto
from app.models.mascota import Mascota

_MESES = [
    "enero", "febrero", "marzo", "abril", "mayo", "junio",
    "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre",
]

_ESPECIES = {"dog": "Perro", "cat": "Gato", "other": "Otro"}
_SEXO = {"male": "Macho", "female": "Hembra"}


def _e(value) -> str:
    """Escapa texto para el HTML del PDF; None -> guion largo."""
    if value is None or value == "":
        return "—"
    return escape(str(value))


def _edad(birth_date, approximate_age) -> str:
    """Calcula la edad en años y meses desde birth_date hasta hoy.
    Fallback: campo approximate_age; sin datos -> '—'."""
    if birth_date:
        hoy, nac = date.today(), birth_date.date()
        meses = (hoy.year - nac.year) * 12 + hoy.month - nac.month
        if hoy.day < nac.day:
            meses -= 1
        if meses < 1:
            return "Menos de 1 mes"
        years, meses_restantes = divmod(meses, 12)
        partes = []
        if years:
            partes.append(f"{years} año{'s' if years != 1 else ''}")
        if meses_restantes:
            partes.append(f"{meses_restantes} mes{'es' if meses_restantes != 1 else ''}")
        return " ".join(partes)
    return approximate_age or "—"


def _enum_value(v):
    return v.value if hasattr(v, "value") else v


async def generar_receta_pdf(atencion_id: str, db: AsyncSession) -> bytes | None:
    """Genera el PDF de la receta de una atención. None si no existe."""
    result = await db.execute(
        select(Atencion)
        .options(
            selectinload(Atencion.mascota).selectinload(Mascota.propietario),
            selectinload(Atencion.veterinario),
            selectinload(Atencion.productos_usados).selectinload(AtencionProducto.producto),
        )
        .where(Atencion.id == atencion_id)
    )
    atencion = result.scalar_one_or_none()
    if atencion is None:
        return None

    hoy = date.today()
    folio = str(atencion.id).replace("-", "")[:8].upper()
    fecha_emision = f"{hoy.day} de {_MESES[hoy.month - 1]} de {hoy.year}"

    mascota = atencion.mascota
    prop = mascota.propietario if mascota else None
    vet = atencion.veterinario

    if prop:
        direccion_tutor = _e(
            f"{prop.address_street} {prop.address_number}, {prop.address_sector} "
            f"— {prop.commune}, {prop.region}"
        )
    else:
        direccion_tutor = "—"

    peso = f"{_e(mascota.weight)} kg" if mascota and mascota.weight is not None else "—"
    edad = _e(_edad(mascota.birth_date, mascota.approximate_age)) if mascota else "—"
    especie = _e(_ESPECIES.get(_enum_value(mascota.species))) if mascota else "—"
    sexo = _e(_SEXO.get(_enum_value(mascota.sex))) if mascota else "—"

    if atencion.productos_usados:
        filas_productos = "".join(
            f"<tr><td>{_e(p.producto.name if p.producto else None)}</td>"
            f"<td align='center'>{_e(p.quantity)}</td></tr>"
            for p in atencion.productos_usados
        )
    else:
        filas_productos = "<tr><td colspan='2'>Sin productos registrados</td></tr>"

    control = (
        "Requiere control posterior" if atencion.is_follow_up else "Sin control programado"
    )

    html = f"""<!doctype html>
<html><head><meta charset='utf-8'/>
<style>
  @page {{ size: A4; margin: 2cm; }}
  body {{ font-family: Helvetica, Arial, sans-serif; font-size: 11pt; color: #111; }}
  h1 {{ font-size: 15pt; margin: 0; }}
  h2 {{ font-size: 12pt; border-bottom: 1px solid #555; padding-bottom: 3px; margin: 16px 0 6px 0; }}
  .membrete {{ text-align: center; }}
  .membrete .sub {{ font-size: 10pt; color: #333; }}
  .folio {{ text-align: right; color: #555; font-size: 9pt; }}
  table.datos td {{ padding: 2px 10px 2px 0; vertical-align: top; }}
  table.rp {{ width: 100%; border-collapse: collapse; margin-top: 6px; }}
  table.rp th, table.rp td {{ border: 1px solid #999; padding: 5px 8px; }}
  table.rp th {{ background-color: #eee; font-weight: bold; }}
  .cierre td {{ text-align: center; color: #333; }}
  .linea {{ border-top: 1px solid #333; padding-top: 4px; width: 150px; }}
  .espacio {{ height: 50px; }}
</style></head>
<body>
  <p class='folio'>Folio N° {folio} — Emitido el {fecha_emision}</p>
  <div class='membrete'>
    <h1>Ilustre Municipalidad de Colbún</h1>
    <p class='sub'>Dirección de Medio Ambiente, Aseo y Ornato (DMAO)<br/>Receta Veterinaria</p>
  </div>

  <h2>Datos del Tutor</h2>
  <table class='datos'>
    <tr>
      <td><b>Nombre:</b> {_e(prop.full_name if prop else None)}</td>
      <td><b>RUT:</b> {_e(prop.rut if prop else None)}</td>
    </tr>
    <tr><td colspan='2'><b>Dirección:</b> {direccion_tutor}</td></tr>
  </table>

  <h2>Datos del Paciente</h2>
  <table class='datos'>
    <tr>
      <td><b>Nombre:</b> {_e(mascota.name if mascota else None)}</td>
      <td><b>Especie:</b> {especie}</td>
    </tr>
    <tr>
      <td><b>Raza:</b> {_e(mascota.breed if mascota else None)}</td>
      <td><b>Sexo:</b> {sexo}</td>
    </tr>
    <tr>
      <td><b>Edad:</b> {edad}</td>
      <td><b>Peso:</b> {peso}</td>
    </tr>
    <tr><td colspan='2'><b>Microchip N°:</b> {_e(mascota.microchip_id if mascota else None)}</td></tr>
  </table>

  <h2>Anamnesis</h2>
  <p>{_e(atencion.anamnesis)}</p>

  <h2>Rp. — Prescripción</h2>
  <p><b>Diagnóstico:</b> {_e(atencion.diagnosis)}</p>
  <table class='rp'>
    <tr><th>Producto</th><th>Cantidad</th></tr>
    {filas_productos}
  </table>
  <p><b>Indicaciones (vía y dosis):</b> {_e(atencion.treatment)}</p>

  <h2>Cierre Profesional</h2>
  <p><b>Indicación de control:</b> {control}</p>
  <p><b>Atendido por:</b> {_e(vet.full_name if vet else None)}</p>
  <div class='espacio'></div>
  <table class='cierre' width='100%'>
    <tr>
      <td><div class='linea'>Timbre</div></td>
      <td><div class='linea'>Firma</div></td>
      <td><div class='linea'>Reg. Prof.</div></td>
    </tr>
  </table>
</body></html>"""

    buffer = io.BytesIO()
    resultado = pisa.CreatePDF(html, dest=buffer)
    if resultado.err:
        raise RuntimeError("Error al renderizar el PDF de la receta")
    return buffer.getvalue()
