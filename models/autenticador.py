import time

import bcrypt
import oracledb

from models.administrador import Administrador
from models.cliente import Cliente
from models.conexion_bd import ConexionBD
from models.usuario import Usuario
from models.validador import Validador


class Autenticador:

    MAX_INTENTOS = 3
    SEGUNDOS_BLOQUEO = 30

    def __init__(self):
        self.usuario_actual = None
        self.validador = Validador()
        self.intentos = {}      
        self.bloqueados = {}    
        self.hash_senuelo = bcrypt.hashpw(b"senuelo-no-usar", bcrypt.gensalt()).decode("utf-8")

    def encriptar(self, contrasena):
        hash_bytes = bcrypt.hashpw(contrasena.encode("utf-8"), bcrypt.gensalt())
        return hash_bytes.decode("utf-8")

    def verificar_contrasena(self, contrasena, hash_guardado):
        if hash_guardado is None:
            hash_guardado = self.hash_senuelo
            bcrypt.checkpw(contrasena.encode("utf-8"), hash_guardado.encode("utf-8"))
            return False
        try:
            return bcrypt.checkpw(contrasena.encode("utf-8"), hash_guardado.encode("utf-8"))
        except ValueError:
            return False
        
    def existe_correo(self, correo):
        c = ConexionBD()
        if c.conexion is None:
            return None

        try:
            sql = "SELECT COUNT(*) FROM usuarios WHERE correo = :correo"
            c.cursor.execute(sql, {"correo": correo})
            return c.cursor.fetchone()[0] > 0
        except oracledb.DatabaseError:
            print("Error al acceder a la base de datos. Intenta nuevamente más tarde.")
            return None
        finally:
            c.cursor.close()
            c.conexion.close()

    def existe_administrador(self):
        c = ConexionBD()
        if c.conexion is None:
            return None

        try:
            sql = "SELECT COUNT(*) FROM usuarios WHERE rol = :rol"
            c.cursor.execute(sql, {"rol": Usuario.ROL_ADMINISTRADOR})
            return c.cursor.fetchone()[0] > 0
        except oracledb.DatabaseError:
            print("Error al acceder a la base de datos. Intenta nuevamente más tarde.")
            return None
        finally:
            c.cursor.close()
            c.conexion.close()

    def crear_usuario_desde_fila(self, fila):
        id_usuario, nombre, correo, rol, telefono, documento, cargo = fila
        if rol == Usuario.ROL_ADMINISTRADOR:
            return Administrador(nombre, correo, cargo, id_usuario)
        return Cliente(nombre, correo, telefono, documento, id_usuario)

    def guardar_usuario(self, nombre, correo, contrasena_hash, rol, telefono, documento, cargo):
        existe = self.existe_correo(correo)
        if existe is None:
            return False
        if existe:
            print("Ese correo ya está registrado.")
            return False

        c = ConexionBD()
        if c.conexion is None:
            return False

        try:
            sql = """INSERT INTO usuarios
                         (nombre, correo, contrasena_hash, rol, telefono, documento, cargo)
                     VALUES (:nombre, :correo, :hash, :rol, :telefono, :documento, :cargo)"""
            c.cursor.execute(sql, {"nombre": nombre, "correo": correo, "hash": contrasena_hash,
                                   "rol": rol, "telefono": telefono, "documento": documento,
                                   "cargo": cargo})
            c.conexion.commit()
            return True
        except oracledb.IntegrityError:
            c.conexion.rollback()
            print("Ese correo ya está registrado.")
            return False
        except oracledb.DatabaseError:
            c.conexion.rollback()
            print("No se pudo registrar el usuario. Intenta nuevamente más tarde.")
            return False
        finally:
            c.cursor.close()
            c.conexion.close()

    def registrar_cliente(self, nombre, correo, contrasena, confirmacion, telefono, documento):
        v = self.validador
        if not (v.validar_nombre(nombre) and v.validar_correo(correo)
                and v.validar_telefono(telefono) and v.validar_rut(documento)
                and v.validar_contrasena(contrasena, nueva=True)):
            return False
        if contrasena != confirmacion:
            print("Las contraseñas no coinciden.")
            return False

        guardado = self.guardar_usuario(
            " ".join(nombre.split()), correo.strip().lower(), self.encriptar(contrasena),
            Usuario.ROL_CLIENTE, v.limpiar_telefono(telefono), v.formatear_rut(documento), None)
        if guardado:
            print("Cliente registrado correctamente.")
        return guardado

    def registrar_administrador(self, actor, nombre, correo, contrasena, confirmacion, cargo):
        if actor is None:
            existe = self.existe_administrador()
            if existe is None:
                return False
            if existe:
                print("No tiene permisos para registrar administradores.")
                return False
        elif not actor.es_administrador():
            print("No tiene permisos para registrar administradores.")
            return False

        v = self.validador
        if not (v.validar_nombre(nombre) and v.validar_correo(correo)
                and v.validar_cargo(cargo)
                and v.validar_contrasena(contrasena, nueva=True)):
            return False
        if contrasena != confirmacion:
            print("Las contraseñas no coinciden.")
            return False

        guardado = self.guardar_usuario(
            " ".join(nombre.split()), correo.strip().lower(), self.encriptar(contrasena),
            Usuario.ROL_ADMINISTRADOR, None, None, " ".join(cargo.split()))
        if guardado:
            print("Administrador registrado correctamente.")
        return guardado

    def esta_bloqueado(self, correo):
        if correo in self.bloqueados:
            restante = self.bloqueados[correo] - time.time()
            if restante > 0:
                print("Demasiados intentos fallidos. Espere", int(restante) + 1, "segundos.")
                return True
            del self.bloqueados[correo]
        return False

    def registrar_fallo(self, correo):
        self.intentos[correo] = self.intentos.get(correo, 0) + 1
        if self.intentos[correo] >= self.MAX_INTENTOS:
            self.intentos[correo] = 0
            self.bloqueados[correo] = time.time() + self.SEGUNDOS_BLOQUEO
            print("Demasiados intentos fallidos. Acceso bloqueado por",
                  self.SEGUNDOS_BLOQUEO, "segundos.")
        else:
            print("Correo o contraseña incorrectos.")

    def iniciar_sesion(self, correo, contrasena):
        if not (self.validador.validar_correo(correo)
                and self.validador.validar_contrasena(contrasena)):
            return None

        correo = correo.strip().lower()
        if self.esta_bloqueado(correo):
            return None

        c = ConexionBD()
        if c.conexion is None:
            return None

        try:
            sql = """SELECT id_usuario, nombre, correo, rol, telefono, documento, cargo,
                            contrasena_hash
                       FROM usuarios WHERE correo = :correo"""
            c.cursor.execute(sql, {"correo": correo})
            fila = c.cursor.fetchone()

            hash_guardado = fila[7] if fila is not None else None
            if fila is not None and self.verificar_contrasena(contrasena, hash_guardado):
                self.intentos.pop(correo, None)
                self.usuario_actual = self.crear_usuario_desde_fila(fila[:7])
                print("Inicio de sesión exitoso. Bienvenido/a,", self.usuario_actual.nombre)
                return self.usuario_actual

            if fila is None:
                self.verificar_contrasena(contrasena, None)  
            self.registrar_fallo(correo)
            return None
        except oracledb.DatabaseError:
            print("Error al acceder a la base de datos. Intenta nuevamente más tarde.")
            return None
        finally:
            c.cursor.close()
            c.conexion.close()

    def cerrar_sesion(self):
        self.usuario_actual = None

    def exigir_sesion(self):
        if self.usuario_actual is None:
            print("Debe iniciar sesión para usar esta función.")
            return False
        return True

    def exigir_administrador(self):
        if not self.exigir_sesion():
            return False
        if not self.usuario_actual.es_administrador():
            print("Esta función es solo para administradores.")
            return False
        return True
