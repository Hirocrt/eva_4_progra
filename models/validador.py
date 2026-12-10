import re


class Validador:

    MAX_BYTES_CONTRASENA = 72   

    PATRON_NOMBRE = r"[A-Za-zÁÉÍÓÚÜÑáéíóúüñ][A-Za-zÁÉÍÓÚÜÑáéíóúüñ' .-]{1,99}"
    PATRON_CORREO = r"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}"
    PATRON_TELEFONO = r"\+?\d{8,15}"
    PATRON_RUT = r"(\d{7,8})-?([\dK])"
    PATRON_CARGO = r"[A-Za-zÁÉÍÓÚÜÑáéíóúüñ][A-Za-zÁÉÍÓÚÜÑáéíóúüñ .-]{2,49}"

    def validar_nombre(self, nombre):
        nombre = nombre.strip()
        if nombre == "":
            print("El nombre no puede estar vacío.")
            return False
        if re.fullmatch(self.PATRON_NOMBRE, nombre) is None:
            print("Nombre inválido: use solo letras (2 a 100 caracteres).")
            return False
        return True

    def validar_correo(self, correo):
        correo = correo.strip().lower()
        if correo == "":
            print("El correo no puede estar vacío.")
            return False
        if len(correo) > 100 or re.fullmatch(self.PATRON_CORREO, correo) is None:
            print("Correo inválido. Ejemplo: nombre@dominio.cl")
            return False
        return True

    def validar_contrasena(self, contrasena, nueva=False):
        if contrasena.strip() == "":
            print("La contraseña no puede estar vacía.")
            return False

        tiene_control = any(ord(c) < 32 or ord(c) == 127 for c in contrasena)
        if tiene_control or len(contrasena.encode("utf-8")) > self.MAX_BYTES_CONTRASENA:
            print("La contraseña ingresada no es válida.")
            return False

        if nueva:
            if len(contrasena) < 8:
                print("La contraseña debe tener al menos 8 caracteres.")
                return False
            if not (re.search(r"[a-z]", contrasena) and re.search(r"[A-Z]", contrasena)
                    and re.search(r"\d", contrasena)):
                print("La contraseña debe incluir mayúsculas, minúsculas y números.")
                return False
        return True

    def limpiar_telefono(self, telefono):
        return re.sub(r"[ \-]", "", telefono.strip())

    def validar_telefono(self, telefono):
        telefono = self.limpiar_telefono(telefono)
        if telefono == "":
            print("El teléfono no puede estar vacío.")
            return False
        if re.fullmatch(self.PATRON_TELEFONO, telefono) is None:
            print("Teléfono inválido: use de 8 a 15 dígitos (puede llevar '+').")
            return False
        return True

    def formatear_rut(self, rut):
        limpio = rut.replace(".", "").replace(" ", "").replace("-", "").upper()
        return limpio[:-1] + "-" + limpio[-1]

    def validar_rut(self, rut):
        limpio = rut.replace(".", "").replace(" ", "").upper()
        coincidencia = re.fullmatch(self.PATRON_RUT, limpio)
        if coincidencia is None:
            print("RUT inválido. Ejemplo: 12.345.678-5")
            return False

        cuerpo = coincidencia.group(1)
        digito = coincidencia.group(2)

        suma = 0
        factor = 2
        for numero in reversed(cuerpo):
            suma += int(numero) * factor
            factor = factor + 1 if factor < 7 else 2

        esperado = 11 - suma % 11
        if esperado == 11:
            esperado = "0"
        elif esperado == 10:
            esperado = "K"
        else:
            esperado = str(esperado)

        if digito != esperado:
            print("RUT inválido: el dígito verificador no corresponde.")
            return False
        return True

    def validar_cargo(self, cargo):
        cargo = cargo.strip()
        if cargo == "":
            print("El cargo no puede estar vacío.")
            return False
        if re.fullmatch(self.PATRON_CARGO, cargo) is None:
            print("Cargo inválido: use solo letras (3 a 50 caracteres).")
            return False
        return True

    def validar_opcion(self, opcion, validas):
        if opcion.strip() not in validas:
            print("Opción no válida. Intenta nuevamente.")
            return False
        return True

    def validar_entero_positivo(self, texto, maximo=9999, nombre="El valor"):
        texto = texto.strip()
        if not texto.isdigit() or not (1 <= int(texto) <= maximo):
            print(nombre, "debe ser un número entero entre 1 y", maximo, ".")
            return False
        return True
