import pytest
from app.utils.validators import calcular_dv, validate_rut, validate_phone, validate_email


class TestCalcularDv:
    def test_dv_0(self):
        dv = calcular_dv("18765432")
        expected = "7"
        assert dv == expected, f"Esperado {expected}, obtuvo {dv}"

    def test_dv_numerico(self):
        assert calcular_dv("12345678") == "5"

    def test_dv_otro(self):
        assert calcular_dv("11111111") == "1"

    def test_dv_2(self):
        assert calcular_dv("22222222") == "2"


class TestValidateRut:
    def test_rut_valido_con_guion(self):
        assert validate_rut("12345678-5") == "12345678-5"

    def test_rut_valido_sin_guion(self):
        assert validate_rut("123456785") == "12345678-5"

    def test_rut_con_puntos(self):
        assert validate_rut("12.345.678-5") == "12345678-5"

    def test_rut_cuerpo_corto(self):
        with pytest.raises(ValueError, match="Formato RUT inválido"):
            validate_rut("123456-9")

    def test_rut_cuerpo_largo(self):
        with pytest.raises(ValueError, match="Formato RUT inválido"):
            validate_rut("123456789-9")

    def test_rut_dv_invalido(self):
        with pytest.raises(ValueError, match="Dígito verificador inválido"):
            validate_rut("12345678-0")

    def test_rut_vacio(self):
        with pytest.raises(ValueError):
            validate_rut("")

    def test_rut_none(self):
        assert validate_rut(None) is None

    def test_rut_dv_invalido_otro(self):
        with pytest.raises(ValueError, match="Dígito verificador inválido"):
            validate_rut("22222222-5")


class TestValidatePhone:
    def test_phone_valido_9_digitos(self):
        assert validate_phone("+56912345678") == "+56912345678"

    def test_phone_sin_mas(self):
        assert validate_phone("56912345678") == "56912345678"

    def test_phone_sin_prefijo(self):
        assert validate_phone("912345678") == "912345678"

    def test_phone_con_espacios(self):
        assert validate_phone("+569 1234 5678") == "+569 1234 5678"

    def test_phone_con_guiones(self):
        assert validate_phone("+569-1234-5678") == "+569-1234-5678"

    def test_phone_fijo_santiago(self):
        assert validate_phone("+56212345678") == "+56212345678"

    def test_phone_invalido_corto(self):
        with pytest.raises(ValueError, match="Teléfono inválido"):
            validate_phone("1234567")

    def test_phone_invalido_letras(self):
        with pytest.raises(ValueError, match="Teléfono inválido"):
            validate_phone("abcdefghij")

    def test_phone_none(self):
        assert validate_phone(None) is None


class TestValidateEmail:
    def test_email_valido(self):
        assert validate_email("test@example.com") == "test@example.com"

    def test_email_con_puntos(self):
        assert validate_email("test.name@example.co") == "test.name@example.co"

    def test_email_valido_dominio_largo(self):
        assert validate_email("user@sub.domain.com") == "user@sub.domain.com"

    def test_email_invalido_sin_arroba(self):
        with pytest.raises(ValueError, match="Email inválido"):
            validate_email("testexample.com")

    def test_email_invalido_sin_dominio(self):
        with pytest.raises(ValueError, match="Email inválido"):
            validate_email("test@")

    def test_email_invalido_vacio(self):
        with pytest.raises(ValueError, match="Email inválido"):
            validate_email("")

    def test_email_none(self):
        assert validate_email(None) is None
