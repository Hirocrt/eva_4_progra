"""Validaciones de datos y seguridad. Toda entrada del usuario pasa por aquí
ANTES de llegar a la base de datos o al autenticador."""
import re

from models.config import ErrorApp, MAX_BYTES_BCRYPT, ROLES_VALIDOS

_RE_NOMBRE = re.compile(r"[A-Za-zÁÉÍÓÚÜÑáéíóúüñ][A-Za-zÁÉÍÓÚÜÑáéíóúüñ' .-]{1,99}")
_RE_CORREO = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}")
_RE_TELEFONO = re.compile(r"\+?\d{8,15}")
_RE_RUT = re.compile(r"(\d{7,8})-?([\dK])")
_RE_CARGO = re.compile(r"[A-Za-zÁÉÍÓÚÜÑáéíóúüñ][A-Za-zÁÉÍÓÚÜÑáéíóúüñ .-]{2,49}")


def _texto(valor) -> str:
    return (valor or "").strip()


def validar_nombre(texto: str) -> str:
    texto = _texto(texto)
    if not texto:
        raise ErrorApp("El nombre no puede estar vacío.")
    if not _RE_NOMBRE.fullmatch(texto):
        raise ErrorApp("Nombre inválido: use solo letras (2 a 100 caracteres).")
    return " ".join(texto.split())


def validar_correo(texto: str) -> str:
    texto = _texto(texto).lower()
    if not texto:
        raise ErrorApp("El correo no puede estar vacío.")
    if len(texto) > 100 or not _RE_CORREO.fullmatch(texto):
        raise ErrorApp("Correo inválido. Ejemplo: nombre@dominio.cl")
    return texto


def validar_password(texto: str, nueva: bool = False) -> str:
    """Con nueva=False solo se revisa que sea utilizable (login).
    Con nueva=True se exige una contraseña robusta (registro)."""
    if not (texto or "").strip():
        raise ErrorApp("La contraseña no puede estar vacía.")
    if any(ord(c) < 32 or ord(c) == 127 for c in texto) or len(texto.encode("utf-8")) > MAX_BYTES_BCRYPT:
        raise ErrorApp("La contraseña ingresada no es válida.")
    if nueva:
        if len(texto) < 8:
            raise ErrorApp("La contraseña debe tener al menos 8 caracteres.")
        if not (re.search(r"[a-z]", texto) and re.search(r"[A-Z]", texto) and re.search(r"\d", texto)):
            raise ErrorApp("La contraseña debe incluir mayúsculas, minúsculas y números.")
    return texto


def validar_telefono(texto: str) -> str:
    limpio = re.sub(r"[ \-]", "", _texto(texto))
    if not limpio:
        raise ErrorApp("El teléfono no puede estar vacío.")
    if not _RE_TELEFONO.fullmatch(limpio):
        raise ErrorApp("Teléfono inválido: use de 8 a 15 dígitos (puede llevar '+').")
    return limpio


def validar_rut(texto: str) -> str:
    """Valida RUT chileno con dígito verificador (módulo 11). Devuelve '12345678-5'."""
    limpio = _texto(texto).replace(".", "").replace(" ", "").upper()
    m = _RE_RUT.fullmatch(limpio)
    if not m:
        raise ErrorApp("RUT inválido. Ejemplo: 12.345.678-5")
    cuerpo, dv = m.groups()
    suma = sum(int(d) * f for d, f in zip(reversed(cuerpo), [2, 3, 4, 5, 6, 7] * 2))
    esperado = 11 - suma % 11
    esperado = "0" if esperado == 11 else "K" if esperado == 10 else str(esperado)
    if dv != esperado:
        raise ErrorApp("RUT inválido: el dígito verificador no corresponde.")
    return f"{cuerpo}-{dv}"


def validar_cargo(texto: str) -> str:
    texto = _texto(texto)
    if not texto:
        raise ErrorApp("El cargo no puede estar vacío.")
    if not _RE_CARGO.fullmatch(texto):
        raise ErrorApp("Cargo inválido: use solo letras (3 a 50 caracteres).")
    return " ".join(texto.split())


def validar_rol(texto: str) -> str:
    rol = _texto(texto).upper()
    if rol not in ROLES_VALIDOS:
        raise ErrorApp("Rol no válido. Opciones: " + ", ".join(ROLES_VALIDOS) + ".")
    return rol


def validar_opcion(texto: str, validas) -> str:
    opcion = _texto(texto)
    if opcion not in validas:
        raise ErrorApp("Opción no válida. Intente nuevamente.")
    return opcion


def validar_entero_positivo(texto, maximo: int = 9999, nombre: str = "El valor") -> int:
    """Útil para cupos, cantidad de personas, ids, etc."""
    texto = _texto(str(texto) if texto is not None else "")
    if not texto.isdigit() or not (1 <= int(texto) <= maximo):
        raise ErrorApp(f"{nombre} debe ser un número entero entre 1 y {maximo}.")
    return int(texto)
