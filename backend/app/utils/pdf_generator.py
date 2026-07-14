from datetime import datetime, timezone
from jinja2 import Template

from app.config import get_settings
from app.models.mascota import Species, Sex

settings = get_settings()

CERTIFICATE_HTML = Template("""
<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <style>
        body { font-family: 'Arial', sans-serif; margin: 40px; }
        .header { text-align: center; border-bottom: 3px solid #1a5276; padding-bottom: 20px; }
        .header h1 { color: #1a5276; margin: 0; font-size: 20px; }
        .header h2 { color: #2e86c1; margin: 5px 0; font-size: 16px; }
        .content { margin: 30px 0; line-height: 1.8; }
        .content p { font-size: 14px; }
        .bold { font-weight: bold; }
        .footer { margin-top: 50px; text-align: center; font-size: 12px; color: #666; border-top: 1px solid #ccc; padding-top: 15px; }
        .stamp { text-align: center; margin-top: 40px; }
        .stamp .line { display: inline-block; border-top: 1px solid #000; width: 250px; margin-top: 40px; }
        .stamp p { margin: 5px 0; font-size: 13px; }
        table { width: 100%; border-collapse: collapse; margin: 15px 0; }
        table td { padding: 8px; border: 1px solid #ddd; font-size: 13px; }
        table td.label { font-weight: bold; width: 35%; background: #f8f9fa; }
    </style>
</head>
<body>
    <div class="header">
        <h1>MUNICIPALIDAD DE COLBÚN</h1>
        <h2>Departamento de Salud Veterinaria</h2>
        <h3>CERTIFICADO DE {{ tipo|upper }}</h3>
        <p><strong>N° {{ numero }}</strong></p>
    </div>
    <div class="content">
        <p>La Municipalidad de Colbún, a través del Departamento de Salud Veterinaria,</p>
        <p style="text-align: center; font-size: 16px;"><strong>CERTIFICA</strong></p>
        <p>Que la mascota identificada a continuación:</p>
        <table>
            <tr><td class="label">Nombre</td><td>{{ mascota.nombre }}</td></tr>
            <tr><td class="label">Especie</td><td>{{ mascota.especie }}</td></tr>
            {% if mascota.raza %}<tr><td class="label">Raza</td><td>{{ mascota.raza }}</td></tr>{% endif %}
            <tr><td class="label">Sexo</td><td>{{ mascota.sexo }}</td></tr>
            {% if mascota.color %}<tr><td class="label">Color</td><td>{{ mascota.color }}</td></tr>{% endif %}
            {% if mascota.microchip %}<tr><td class="label">Microchip</td><td>{{ mascota.microchip }}</td></tr>{% endif %}
        </table>
        <p>Propietario: <strong>{{ propietario.nombre }}</strong></p>
        <p>RUT: <strong>{{ propietario.rut }}</strong></p>
        {% if detalle %}
        <p><strong>Detalle:</strong></p>
        <p>{{ detalle }}</p>
        {% endif %}
    </div>
    <div class="stamp">
        <p>Colbún, {{ fecha_emision }}</p>
        <div class="line"></div>
        <p><strong>{{ emitido_por.nombre }}</strong></p>
        <p>{{ emitido_por.cargo }}</p>
    </div>
    <div class="footer">
        <p>Este certificado es válido para los fines legales que correspondan. Ley 21.020 - Tenencia Responsable de Mascotas.</p>
        <p>Código de validación: {{ codigo_validacion }}</p>
    </div>
</body>
</html>
""")


async def generar_certificado_pdf(
    tipo: str,
    numero: str,
    mascota: dict,
    propietario: dict,
    emitido_por: dict,
    detalle: str | None = None,
) -> bytes:
    from weasyprint import HTML as WeasyHTML

    fecha_emision = datetime.now(timezone.utc).astimezone().strftime("%d de %B de %Y")
    codigo_validacion = f"VET-{numero}-{datetime.now(timezone.utc).strftime('%Y%m%d%H%M%S')}"

    tipo_label = {"vaccination": "Vacunación", "sterilization": "Esterilización", "health": "Salud"}.get(tipo, tipo)

    species_raw = mascota.get("species", "")
    sex_raw = mascota.get("sex", "")
    try:
        species_enum = Species(species_raw) if species_raw else None
    except ValueError:
        species_enum = None
    try:
        sex_enum = Sex(sex_raw) if sex_raw else None
    except ValueError:
        sex_enum = None

    html = CERTIFICATE_HTML.render(
        tipo=tipo_label,
        numero=numero,
        mascota={
            "nombre": mascota.get("name", ""),
            "especie": species_enum.label_es if species_enum else species_raw,
            "raza": mascota.get("breed"),
            "sexo": sex_enum.label_es if sex_enum else sex_raw,
            "color": mascota.get("color"),
            "microchip": mascota.get("microchip_id"),
        },
        propietario={"nombre": propietario.get("full_name", ""), "rut": propietario.get("rut", "")},
        emitido_por={"nombre": emitido_por.get("full_name", ""), "cargo": emitido_por.get("role", "Veterinario/a")},
        detalle=detalle,
        fecha_emision=fecha_emision,
        codigo_validacion=codigo_validacion,
    )

    pdf_bytes = WeasyHTML(string=html).write_pdf()
    return pdf_bytes
