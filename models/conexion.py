import oracledb

from models.config import ErrorApp, ErrorIntegridad, leer_config_oracle, obtener_logger

_log = obtener_logger()


class Conexion:
    def __init__(self):
        self.conexion = None
        self.cursor = None

    def conectar(self):
        cfg = leer_config_oracle()
        try:
            self.conexion = oracledb.connect(user=cfg["user"], password=cfg["password"], dsn=cfg["dsn"])
            self.cursor = self.conexion.cursor()
        except oracledb.Error as e:
            _log.error("No se pudo conectar a Oracle: %s", e)
            raise ErrorApp("No se pudo conectar con la base de datos.") from None

    def cerrar(self):
        for recurso in (self.cursor, self.conexion):
            try:
                if recurso is not None:
                    recurso.close()
            except oracledb.Error:
                pass
        self.cursor = self.conexion = None

    def _rollback(self):
        try:
            if self.conexion is not None:
                self.conexion.rollback()
        except oracledb.Error:
            pass


    def escribir(self, sql, binds, mensaje_error):
        self.escribir_varios([(sql, binds)], mensaje_error)

    def escribir_varios(self, operaciones, mensaje_error):
        try:
            self.conectar()
            for sql, binds in operaciones:
                if isinstance(binds, list):
                    self.cursor.executemany(sql, binds)
                else:
                    self.cursor.execute(sql, binds)
            self.conexion.commit()
        except oracledb.IntegrityError as e:
            self._rollback()
            _log.warning("Violación de integridad: %s", e)
            raise ErrorIntegridad(mensaje_error) from None
        except oracledb.DatabaseError as e:
            self._rollback()
            _log.error("%s: %s", mensaje_error, e)
            raise ErrorApp(mensaje_error + " Intente más tarde.") from None
        finally:
            self.cerrar()

    def leer(self, sql, binds, mensaje_error, limite=50):
        try:
            self.conectar()
            self.cursor.execute(sql, binds)
            return self.cursor.fetchmany(limite)
        except oracledb.DatabaseError as e:
            _log.error("%s: %s", mensaje_error, e)
            raise ErrorApp(mensaje_error + " Intente más tarde.") from None
        finally:
            self.cerrar()
