import getpass
import traceback

from models.autenticador import Autenticador
from models.config import ErrorApp, obtener_logger
from models.validador import validar_opcion

_log = obtener_logger()


def pedir(texto: str) -> str:
    return input(texto).strip()



def registrar_cliente(auth: Autenticador):
    nombre = pedir("Nombre completo: ")
    correo = pedir("Correo: ")
    telefono = pedir("Teléfono (ej: +56912345678): ")
    documento = pedir("RUT (ej: 12.345.678-5): ")
    clave = getpass.getpass("Contraseña (mín. 8, mayúscula, minúscula y número): ")
    confirmacion = getpass.getpass("Repita la contraseña: ")
    auth.registrar_cliente(nombre, correo, clave, confirmacion, telefono, documento)
    print("Cliente registrado. Ahora puede iniciar sesión.")


def iniciar_sesion(auth: Autenticador):
    usuario = auth.iniciar_sesion(pedir("Correo: "), getpass.getpass("Contraseña: "))
    print(f" Bienvenido(a), {usuario.nombre}.")


def registrar_administrador(auth: Autenticador):
    admin = auth.exigir_administrador()
    nombre = pedir("Nombre completo: ")
    correo = pedir("Correo: ")
    cargo = pedir("Cargo: ")
    clave = getpass.getpass("Contraseña: ")
    confirmacion = getpass.getpass("Repita la contraseña: ")
    auth.registrar_administrador(admin, nombre, correo, clave, confirmacion, cargo)
    print("Administrador registrado.")


# menus
def crear_administrador_inicial(auth: Autenticador):
    if auth.existe_administrador():
        raise ErrorApp("Ya existe un administrador. Solicite a uno de ellos que registre nuevas cuentas.")

    nombre = pedir("Nombre completo: ")
    correo = pedir("Correo: ")
    cargo = pedir("Cargo: ")
    clave = getpass.getpass("Contraseña (mín. 8, mayúscula, minúscula y número): ")
    confirmacion = getpass.getpass("Repita la contraseña: ")

    admin = auth.registrar_administrador(
        None, nombre, correo, clave, confirmacion, cargo
    )
    print(f" Administrador inicial creado: {admin}")
    print("Ahora puede iniciar sesión con esa cuenta.")


def menu_acceso(auth: Autenticador) -> bool:
    print("VIAJES AVENTURA - ACCESO ")
    print("1. Iniciar sesión")
    print("2. Registrarse como cliente")
    if not auth.existe_administrador():
        print("3. Crear administrador inicial")
    print("0. Salir")

    try:
        validas = ("0", "1", "2", "3") if not auth.existe_administrador() else ("0", "1", "2")
        opcion = validar_opcion(pedir("Opción: "), validas)
        if opcion == "1":
            iniciar_sesion(auth)
        elif opcion == "2":
            registrar_cliente(auth)
        elif opcion == "3":
            crear_administrador_inicial(auth)
        else:
            return False
    except ErrorApp as e:
        print(f" {e}")
    return True


def menu_principal(auth: Autenticador) -> bool:
    usuario = auth.usuario_actual
    print(f"MENÚ PRINCIPAL ({usuario.rol}: {usuario.nombre})")
    print("1. Ver mi perfil")
    if usuario.es_administrador():
        print("2. Registrar nuevo administrador")
    print("9. Cerrar sesión\n0. Salir")
    try:
        validas = ("0", "1", "2", "9") if usuario.es_administrador() else ("0", "1", "9")
        opcion = validar_opcion(pedir("Opción: "), validas)
        if opcion == "1":
            print("\n" + str(usuario))
        elif opcion == "2":
            registrar_administrador(auth)
        elif opcion == "9":
            auth.cerrar_sesion()
            print("Sesión cerrada.")
            return True
        else:
            return False
    except ErrorApp as e:
        print(f" {e}")
    except Exception as e:
        _log.exception("Error inesperado en el menú principal: %s", type(e).__name__)
        print("Ocurrió un error inesperado. La operación fue cancelada.")
    input("\nPresione ENTER para continuar...")
    return True


def main():
    auth = Autenticador()
    print("Sistema de gestión - Viajes Aventura")
    try:
        seguir = True
        while seguir:
            seguir = menu_principal(auth) if auth.usuario_actual else menu_acceso(auth)
    except (KeyboardInterrupt, EOFError):
        print("Interrupción detectada.")
    except Exception as e:
        _log.exception("Error inesperado fatal: %s", type(e).__name__)
        print("Error inesperado. Detalle del error:")
        traceback.print_exc()
        input("\nPresiona ENTER para cerrar...")
    finally:
        auth.cerrar_sesion()
    print("\nFIN DEL PROGRAMA")


if __name__ == "__main__":
    main()
