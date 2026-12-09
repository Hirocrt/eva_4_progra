"""Estructura y datos de los usuarios: Usuario (base), Cliente y Administrador.
El hash de la contraseña NUNCA se guarda en estos objetos: solo vive en la BD
y se compara dentro del Autenticador."""
from models.config import ROL_ADMINISTRADOR, ROL_CLIENTE
from models.validador import (validar_cargo, validar_correo, validar_nombre,
                              validar_rut, validar_telefono)


class Usuario:
    def __init__(self, nombre, correo, rol=ROL_CLIENTE, id_usuario=None):
        self.__id_usuario = id_usuario
        self.__rol = rol
        self.nombre = nombre          # pasan por los setters (validan)
        self.correo = correo

    # ----------------------------- propiedades -------------------------------
    @property
    def id_usuario(self):
        return self.__id_usuario

    @property
    def rol(self):
        return self.__rol

    @property
    def nombre(self):
        return self.__nombre

    @nombre.setter
    def nombre(self, valor):
        self.__nombre = validar_nombre(valor)

    @property
    def correo(self):
        return self.__correo

    @correo.setter
    def correo(self, valor):
        self.__correo = validar_correo(valor)

    # ----------------------------- comportamiento ----------------------------
    def es_administrador(self) -> bool:
        return self.rol == ROL_ADMINISTRADOR

    def puede_gestionar_catalogo(self) -> bool:
        """¿Puede crear/editar/eliminar destinos y paquetes?"""
        return False

    def __str__(self):
        return f"{self.nombre} <{self.correo}> [{self.rol}]"

    # ----------------------------- fábrica -----------------------------------
    @staticmethod
    def desde_fila(fila) -> "Usuario":
        """Construye Cliente o Administrador según el rol.
        Fila: (id_usuario, nombre, correo, rol, telefono, documento, cargo)"""
        id_usuario, nombre, correo, rol, telefono, documento, cargo = fila
        if rol == ROL_ADMINISTRADOR:
            return Administrador(nombre, correo, cargo, id_usuario)
        return Cliente(nombre, correo, telefono, documento, id_usuario)


class Cliente(Usuario):
    def __init__(self, nombre, correo, telefono, documento, id_usuario=None):
        super().__init__(nombre, correo, ROL_CLIENTE, id_usuario)
        self.telefono = telefono
        self.documento = documento

    @property
    def telefono(self):
        return self.__telefono

    @telefono.setter
    def telefono(self, valor):
        self.__telefono = validar_telefono(valor)

    @property
    def documento(self):
        return self.__documento

    @documento.setter
    def documento(self, valor):
        self.__documento = validar_rut(valor)

    def __str__(self):
        return f"{super().__str__()} | Tel: {self.telefono} | RUT: {self.documento}"


class Administrador(Usuario):
    def __init__(self, nombre, correo, cargo, id_usuario=None):
        super().__init__(nombre, correo, ROL_ADMINISTRADOR, id_usuario)
        self.cargo = cargo

    @property
    def cargo(self):
        return self.__cargo

    @cargo.setter
    def cargo(self, valor):
        self.__cargo = validar_cargo(valor)

    def puede_gestionar_catalogo(self) -> bool:
        return True

    def __str__(self):
        return f"{super().__str__()} | Cargo: {self.cargo}"
