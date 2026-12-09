"""Registro, login y hash de contraseñas (bcrypt)."""
import time

import bcrypt

from models.conexion import Conexion
from models.config import (BLOQUEO_LOGIN_SEG, MAX_INTENTOS_LOGIN, ROL_ADMINISTRADOR,
                           ROL_CLIENTE, ErrorApp, ErrorIntegridad, obtener_logger)
from models.usuario import Administrador, Cliente, Usuario
from models.validador import (validar_cargo, validar_correo, validar_nombre,
                              validar_password, validar_rut, validar_telefono)

_log = obtener_logger()

# Hash falso para gastar el mismo tiempo cuando el correo no existe
# (evita deducir qué correos están registrados midiendo la demora).
_HASH_SENUELO = bcrypt.hashpw(b"senuelo-no-usar", bcrypt.gensalt())

_COLUMNAS = "id_usuario, nombre, correo, rol, telefono, documento, cargo"

_SQL_INSERT = """
    INSERT INTO usuarios (nombre, correo, contrasena_hash, rol, telefono, documento, cargo)
    VALUES (:nombre, :correo, :hash, :rol, :telefono, :documento, :cargo)"""


class Autenticador:
    def __init__(self, conexion: Conexion = None):
        self._db = conexion or Conexion()
        self._usuario_actual = None
        self._intentos = {}     

    @property
    def usuario_actual(self):
        return self._usuario_actual


    @staticmethod
    def hashear_password(password: str) -> str:
        return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")

    @staticmethod
    def verificar_password(password: str, hash_guardado) -> bool:
        try:
            if hash_guardado is None:
                bcrypt.checkpw(password.encode("utf-8"), _HASH_SENUELO)
                return False
            return bcrypt.checkpw(password.encode("utf-8"), hash_guardado.encode("utf-8"))
        except (ValueError, TypeError):
            return False


    def registrar_cliente(self, nombre, correo, clave, confirmacion, telefono, documento) -> Cliente:
        nombre = validar_nombre(nombre)
        correo = validar_correo(correo)
        telefono = validar_telefono(telefono)
        documento = validar_rut(documento)
        hash_ = self._preparar_clave(clave, confirmacion)
        self._insertar(nombre, correo, hash_, ROL_CLIENTE, telefono, documento, None)
        _log.info("Cliente registrado: %s", correo)
        return self._buscar_usuario(correo)

    def registrar_administrador(self, actor, nombre, correo, clave, confirmacion, cargo) -> Administrador:
        if actor is None:
            if self._contar_administradores() > 0:
                raise ErrorApp("No tiene permisos para registrar administradores.")
        elif not (isinstance(actor, Usuario) and actor.es_administrador()):
            raise ErrorApp("No tiene permisos para registrar administradores.")

        nombre = validar_nombre(nombre)
        correo = validar_correo(correo)
        cargo = validar_cargo(cargo)
        hash_ = self._preparar_clave(clave, confirmacion)
        self._insertar(nombre, correo, hash_, ROL_ADMINISTRADOR, None, None, cargo)
        _log.info("Administrador registrado: %s (por %s)", correo,
                  actor.correo if actor else "configuración inicial")
        return self._buscar_usuario(correo)

    def _preparar_clave(self, clave, confirmacion) -> str:
        clave = validar_password(clave, nueva=True)
        if clave != confirmacion:
            raise ErrorApp("Las contraseñas no coinciden.")
        return self.hashear_password(clave)

    def _insertar(self, nombre, correo, hash_, rol, telefono, documento, cargo):
        try:
            self._db.escribir(_SQL_INSERT,
                              {"nombre": nombre, "correo": correo, "hash": hash_, "rol": rol,
                               "telefono": telefono, "documento": documento, "cargo": cargo},
                              "No se pudo registrar el usuario.")
        except ErrorIntegridad:
            raise ErrorApp("Ese correo ya está registrado.") from None

    def iniciar_sesion(self, correo, clave) -> Usuario:
        correo = validar_correo(correo)
        clave = validar_password(clave)

        estado = self._intentos.setdefault(correo, {"fallos": 0, "bloqueado_hasta": 0.0})
        restante = estado["bloqueado_hasta"] - time.monotonic()
        if restante > 0:
            raise ErrorApp(f"Demasiados intentos fallidos. Espere {int(restante) + 1} segundos.")

        filas = self._db.leer(f"SELECT {_COLUMNAS}, contrasena_hash FROM usuarios WHERE correo = :correo",
                              {"correo": correo}, "No se pudo verificar el usuario.", 1)
        fila = filas[0] if filas else None
        hash_guardado = fila[-1] if fila else None

        if fila is not None and self.verificar_password(clave, hash_guardado):
            self._intentos.pop(correo, None)
            self._usuario_actual = Usuario.desde_fila(fila[:-1])
            _log.info("Inicio de sesión correcto: %s", correo)
            return self._usuario_actual

        estado["fallos"] += 1
        _log.warning("Inicio de sesión fallido para: %s (fallo %d)", correo, estado["fallos"])
        if estado["fallos"] >= MAX_INTENTOS_LOGIN:
            estado.update(fallos=0, bloqueado_hasta=time.monotonic() + BLOQUEO_LOGIN_SEG)
            raise ErrorApp(f"Demasiados intentos fallidos. Acceso bloqueado por {BLOQUEO_LOGIN_SEG} segundos.")
        raise ErrorApp("Correo o contraseña incorrectos.")

    def cerrar_sesion(self):
        if self._usuario_actual:
            _log.info("Sesión cerrada: %s", self._usuario_actual.correo)
        self._usuario_actual = None

    def exigir_sesion(self) -> Usuario:
        if self._usuario_actual is None:
            raise ErrorApp("Debe iniciar sesión para usar esta función.")
        return self._usuario_actual

    def exigir_administrador(self) -> Administrador:
        usuario = self.exigir_sesion()
        if not usuario.es_administrador():
            raise ErrorApp("Esta función es solo para administradores.")
        return usuario

    def _buscar_usuario(self, correo) -> Usuario:
        filas = self._db.leer(f"SELECT {_COLUMNAS} FROM usuarios WHERE correo = :correo",
                              {"correo": correo}, "No se pudo leer el usuario.", 1)
        return Usuario.desde_fila(filas[0])

    def existe_administrador(self) -> bool:
        return self._contar_administradores() > 0

    def _contar_administradores(self) -> int:
        filas = self._db.leer("SELECT COUNT(*) FROM usuarios WHERE rol = :rol",
                              {"rol": ROL_ADMINISTRADOR}, "No se pudo verificar los administradores.", 1)
        return int(filas[0][0])
