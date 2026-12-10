from getpass import getpass

from models.autenticador import Autenticador
from models.validador import Validador

validador = Validador()


def pedir_texto(mensaje):
    return input(mensaje).strip()



def menu_registrar_cliente(auth):
    print("--REGISTRO DE CLIENTE--")
    nombre = pedir_texto("Nombre completo: ")
    correo = pedir_texto("Correo: ")
    telefono = pedir_texto("Teléfono (ej: +56912345678): ")
    documento = pedir_texto("RUT (ej: 12.345.678-5): ")
    contrasena = getpass("Contraseña (mín. 8, mayúscula, minúscula y número): ")
    confirmacion = getpass("Repite la contraseña: ")
    auth.registrar_cliente(nombre, correo, contrasena, confirmacion, telefono, documento)


def menu_iniciar_sesion(auth):
    print("--INICIAR SESIÓN--")
    correo = pedir_texto("Correo: ")
    contrasena = getpass("Contraseña: ")
    auth.iniciar_sesion(correo, contrasena)


def menu_registrar_administrador(auth, actor):
    print("--REGISTRO DE ADMINISTRADOR--")
    nombre = pedir_texto("Nombre completo: ")
    correo = pedir_texto("Correo: ")
    cargo = pedir_texto("Cargo: ")
    contrasena = getpass("Contraseña (mín. 8, mayúscula, minúscula y número): ")
    confirmacion = getpass("Repite la contraseña: ")
    auth.registrar_administrador(actor, nombre, correo, contrasena, confirmacion, cargo)


# ----------------------------- menús ---------------------------------------
def menu_acceso(auth):
    """Devuelve True si el usuario quiere salir del programa."""
    hay_admin = auth.existe_administrador()

    print("--VIAJES AVENTURA - ACCESO--")
    print("1. Iniciar sesión")
    print("2. Registrarse como cliente")
    validas = ["0", "1", "2"]
    if hay_admin is False:
        print("3. Crear administrador inicial")
        validas.append("3")
    print("0. Salir")

    opcion = pedir_texto("Elige una opción: ")
    if not validador.validar_opcion(opcion, validas):
        return False

    if opcion == "1":
        menu_iniciar_sesion(auth)
    elif opcion == "2":
        menu_registrar_cliente(auth)
    elif opcion == "3":
        menu_registrar_administrador(auth, None)
    else:
        return True
    return False


def menu_usuario(auth):
    """Devuelve True si el usuario quiere salir del programa."""
    usuario = auth.usuario_actual
    print("--MENÚ PRINCIPAL (" + usuario.rol + ": " + usuario.nombre + ")--")
    # TODO (compañeros): aquí se agregan las opciones de destinos, paquetes y reservas.
    #   Catálogo (destinos/paquetes): if not auth.exigir_administrador(): return False
    #   Reservas:                     if not auth.exigir_sesion(): return False
    print("1. Ver mi perfil")
    validas = ["0", "1", "9"]
    if usuario.es_administrador():
        print("2. Registrar nuevo administrador")
        validas.append("2")
    print("9. Cerrar sesión")
    print("0. Salir")

    opcion = pedir_texto("Elige una opción: ")
    if not validador.validar_opcion(opcion, validas):
        return False

    if opcion == "1":
        print(usuario)
    elif opcion == "2":
        menu_registrar_administrador(auth, usuario)
    elif opcion == "9":
        auth.cerrar_sesion()
        print("Sesión cerrada.")
    else:
        return True
    return False


def main():
    auth = Autenticador()
    salir = False
    while not salir:
        if auth.usuario_actual is None:
            salir = menu_acceso(auth)
        else:
            salir = menu_usuario(auth)
    auth.cerrar_sesion()
    print("FIN DEL PROGRAMA")


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print("\nPrograma finalizado.")
