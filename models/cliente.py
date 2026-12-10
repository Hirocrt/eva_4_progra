from models.usuario import Usuario


class Cliente(Usuario):

    def __init__(self, nombre="", correo="", telefono="", documento="", id_usuario=None):
        super().__init__(nombre, correo, Usuario.ROL_CLIENTE, id_usuario)
        self.telefono = telefono
        self.documento = documento

    def __str__(self):
        return super().__str__() + " | Tel: " + self.telefono + " | RUT: " + self.documento
