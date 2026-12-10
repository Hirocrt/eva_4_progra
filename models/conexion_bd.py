import os
import oracledb


class ConexionBD:
    def __init__(self):
        self.conexion = None
        self.cursor = None

        usuario = os.environ.get("ORACLE_USER")
        clave = os.environ.get("ORACLE_PASSWORD")
        dsn = os.environ.get("ORACLE_DSN")

        if not usuario or not clave or not dsn:
            print("Faltan las variables de entorno de la base de datos "
                  "(ORACLE_USER, ORACLE_PASSWORD, ORACLE_DSN).")
            return

        try:
            self.conexion = oracledb.connect(user=usuario, password=clave, dsn=dsn)
            self.cursor = self.conexion.cursor()
        except oracledb.DatabaseError:
            self.conexion = None
            self.cursor = None
            print("No se pudo conectar a la base de datos. Intenta nuevamente más tarde.")
