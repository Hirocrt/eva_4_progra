import logging
import os

ROL_CLIENTE = "CLIENTE"
ROL_ADMINISTRADOR = "ADMINISTRADOR"
ROLES_VALIDOS = (ROL_CLIENTE, ROL_ADMINISTRADOR)

MAX_INTENTOS_LOGIN = 3
BLOQUEO_LOGIN_SEG = 30
MAX_BYTES_BCRYPT = 72      


class ErrorApp(Exception):
    pass
    
class ErrorIntegridad(ErrorApp):
    pass


def obtener_logger() -> logging.Logger:
    logger = logging.getLogger("viajes_aventura")
    if not logger.handlers:
        logger.addHandler(logging.NullHandler())
    logger.propagate = False
    return logger


def leer_config_oracle() -> dict:
    cfg = {
        "user": os.environ.get("ORACLE_USER"),
        "password": os.environ.get("ORACLE_PASSWORD"),
        "dsn": os.environ.get("ORACLE_DSN"),
    }
    faltan = [f"ORACLE_{k.upper()}" for k, v in cfg.items() if not v]
    if faltan:
        raise ErrorApp("Falta configurar variables de entorno: " + ", ".join(faltan)
                       + ". Revisa el README (sección Puesta en marcha).")
    return cfg
