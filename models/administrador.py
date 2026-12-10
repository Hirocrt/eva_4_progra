from models.usuario import Usuario


class Administrador(Usuario):

    def __init__(self, nombre="", correo="", cargo="", id_usuario=None):
        super().__init__(nombre, correo, Usuario.ROL_ADMINISTRADOR, id_usuario)
        self.cargo = cargo

    def puede_gestionar_catalogo(self):
        return True

    def __str__(self):
        return super().__str__() + " | Cargo: " + self.cargo
