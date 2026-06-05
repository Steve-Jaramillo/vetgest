import re


def calcular_dv(body: str) -> str:
    total, mult = 0, 2
    for c in reversed(body):
        total += int(c) * mult
        mult = 2 if mult == 7 else mult + 1
    dv = 11 - (total % 11)
    if dv == 11: return "0"
    if dv == 10: return "K"
    return str(dv)


def validate_rut(v: str | None) -> str:
    if v is None:
        return v
    v = v.upper().replace(".", "").strip()
    dv_char = v[-1] if v else ""
    body = v[:-1] if len(v) > 1 else v
    body = body.replace("-", "")
    if not re.match(r"^\d{7,8}$", body):
        raise ValueError("Formato RUT inválido. Use: 12345678-9")
    expected_dv = calcular_dv(body)
    if dv_char != expected_dv:
        raise ValueError(f"Dígito verificador inválido. Se esperaba {expected_dv}, se obtuvo {dv_char}")
    return f"{body}-{expected_dv}"


def validate_phone(phone: str | None) -> str | None:
    if phone is None:
        return None
    cleaned = re.sub(r"[+\s\-()]", "", phone)
    if not re.match(r"^(\+?56)?9\d{8}$", cleaned) and not re.match(r"^(\+?56)?2\d{7,8}$", cleaned):
        raise ValueError("Teléfono inválido. Use formato chileno: +569XXXXXXXX")
    return phone


def validate_email(email: str | None) -> str | None:
    if email is None:
        return None
    if not re.match(r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$", email):
        raise ValueError("Email inválido")
    return email
