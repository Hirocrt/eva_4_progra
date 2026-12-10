class Usuario:

    ROL_CLIENTE = "CLIENTE"
    ROL_ADMINISTRADOR = "ADMINISTRADOR"

    def __init__(self, nombre="", correo="", rol="CLIENTE", id_usuario=None):
        self.id_usuario = id_usuario
        self.nombre = nombre
        self.correo = correo
        self.rol = rol

    def es_administrador(self):
        return self.rol == self.ROL_ADMINISTRADOR

    def puede_gestionar_catalogo(self):
        return False

    def __str__(self):
        return self.nombre + " <" + self.correo + "> [" + self.rol + "]"
