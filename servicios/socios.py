from psycopg2 import errors
from models import validar_nombre, validar_rut, limpiar_rut, formatear_rut


class SocioService:
    def __init__(self, db):
        self.db = db

    def listar(self):
        return self.db.fetch_all(
            "SELECT id_socio, Rut, Nombre, Apellido_P, Fecha_ingreso, Fecha_salida "
            "FROM Socio ORDER BY id_socio"
        )

    def agregar(self, nombre, apellido, rut):
        if not validar_nombre(nombre) or not validar_nombre(apellido):
            raise ValueError("El nombre y apellido solo pueden contener letras y espacios.")
        if not validar_rut(rut):
            raise ValueError("RUT inválido. Use 7-8 dígitos y dígito verificador.")

        limpio = limpiar_rut(rut)
        bonito = formatear_rut(limpio)

        existe = self.db.fetch_one(
            "SELECT id_socio FROM Socio WHERE REPLACE(REPLACE(Rut,'.',''),'-','') = %s",
            (limpio,),
        )
        if existe:
            raise ValueError(f"El RUT {bonito} ya está registrado.")

        try:
            self.db.execute(
                "INSERT INTO Socio (Nombre, Apellido_P, Rut, Fecha_ingreso) "
                "VALUES (%s, %s, %s, CURRENT_DATE)",
                (nombre.strip(), apellido.strip(), bonito),
            )
        except errors.UniqueViolation:
            raise ValueError("El RUT ya está registrado.")

        return bonito

    def modificar(self, id_socio, nombre, apellido):
        try:
            id_int = int(str(id_socio).strip())
        except ValueError:
            raise ValueError("El ID debe ser un número entero.")

        if not validar_nombre(nombre) or not validar_nombre(apellido):
            raise ValueError("El nombre y apellido solo pueden contener letras y espacios.")

        existe = self.db.fetch_one("SELECT id_socio FROM Socio WHERE id_socio = %s", (id_int,))
        if not existe:
            raise ValueError(f"El ID {id_int} no existe.")

        self.db.execute(
            "UPDATE Socio SET Nombre = %s, Apellido_P = %s WHERE id_socio = %s",
            (nombre.strip(), apellido.strip(), id_int),
        )
        return id_int

    def inactivar_eliminar(self, id_socio):
        try:
            id_int = int(str(id_socio).strip())
        except ValueError:
            raise ValueError("El ID debe ser un número entero.")

        existe = self.db.fetch_one("SELECT id_socio FROM Socio WHERE id_socio = %s", (id_int,))
        if not existe:
            raise ValueError(f"El ID {id_int} no existe.")

        row = self.db.fetch_one(
            "SELECT COUNT(*) FROM Tesoreria t "
            "JOIN Cuota c ON t.id_cuota = c.id_cuota "
            "WHERE c.id_socio = %s",
            (id_int,),
        )
        tiene_pagos = row[0] if row else 0

        if tiene_pagos > 0:
            self.db.execute(
                "UPDATE Socio SET Fecha_salida = CURRENT_DATE WHERE id_socio = %s",
                (id_int,),
            )
            return "Socio inactivado correctamente (tenía pagos registrados)."

        self.db.execute("DELETE FROM Socio WHERE id_socio = %s", (id_int,))
        return "Socio eliminado definitivamente."