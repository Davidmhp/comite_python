from models import validar_fecha, validar_hora


class ReunionService:
    def __init__(self, db):
        self.db = db

    def listar(self):
        return self.db.fetch_all(
            "SELECT id_reunion, Fecha_reunion, Hora, Ubicacion, Tipo "
            "FROM Reunion ORDER BY Fecha_reunion DESC"
        )

    def listar_asistencias(self):
        return self.db.fetch_all(
            "SELECT r.Fecha_reunion, s.Nombre, s.Apellido_P, a.Estado "
            "FROM Reunion r "
            "JOIN Asistencia a ON r.id_reunion = a.id_reunion "
            "JOIN Socio s ON a.id_socio = s.id_socio "
            "ORDER BY r.Fecha_reunion DESC, s.Nombre"
        )

    def crear(self, fecha, hora, ubicacion, tipo):
        if not validar_fecha(fecha):
            raise ValueError("Fecha inválida (AAAA-MM-DD).")
        if not validar_hora(hora):
            raise ValueError("Hora inválida. Use HH:MM (00:00 a 23:59).")
        if not ubicacion or not str(ubicacion).strip():
            raise ValueError("La ubicación es obligatoria.")
        if not tipo or not str(tipo).strip():
            raise ValueError("El tipo es obligatorio.")

        return self.db.insert_returning(
            "INSERT INTO Reunion (Fecha_reunion, Hora, Ubicacion, Tipo) "
            "VALUES (%s, %s, %s, %s) RETURNING id_reunion",
            (fecha, hora, ubicacion.strip(), tipo.strip()),
        )

    def socios_activos(self):
        return self.db.fetch_all(
            "SELECT id_socio, Nombre, Apellido_P "
            "FROM Socio WHERE Fecha_salida IS NULL ORDER BY id_socio"
        )

    def guardar_pase_lista(self, id_reunion, presentes_ids):
        with self.db.transaction() as d:
            d.execute(
                "INSERT INTO Asistencia (Estado, id_socio, id_reunion) "
                "SELECT 'Ausente', id_socio, %s "
                "FROM Socio WHERE Fecha_salida IS NULL",
                (id_reunion,),
            )
            for id_socio in presentes_ids:
                d.execute(
                    "UPDATE Asistencia SET Estado = 'Presente' "
                    "WHERE id_reunion = %s AND id_socio = %s",
                    (id_reunion, id_socio),
                )
        return len(presentes_ids)

    def obtener_reunion(self, id_reunion):
        return self.db.fetch_one(
            "SELECT id_reunion, Fecha_reunion, Hora, Ubicacion, Tipo "
            "FROM Reunion WHERE id_reunion = %s",
            (id_reunion,),
        )

    def obtener_asistencia_reunion(self, id_reunion):
        return self.db.fetch_all(
            "SELECT s.id_socio, s.Nombre, s.Apellido_P, a.Estado "
            "FROM Socio s "
            "JOIN Asistencia a ON s.id_socio = a.id_socio "
            "WHERE a.id_reunion = %s ORDER BY s.id_socio",
            (id_reunion,),
        )

    def actualizar_asistencia(self, id_reunion, presentes_ids):
        with self.db.transaction() as d:
            d.execute(
                "UPDATE Asistencia SET Estado = 'Ausente' WHERE id_reunion = %s",
                (id_reunion,),
            )
            for id_socio in presentes_ids:
                d.execute(
                    "UPDATE Asistencia SET Estado = 'Presente' "
                    "WHERE id_reunion = %s AND id_socio = %s",
                    (id_reunion, id_socio),
                )
        return True

    def modificar(self, id_reunion, fecha, hora, ubicacion, tipo):
        if not self.obtener_reunion(id_reunion):
            raise ValueError("La reunión no existe.")
        if not validar_fecha(fecha):
            raise ValueError("Fecha inválida.")
        if not validar_hora(hora):
            raise ValueError("Hora inválida.")
        if not ubicacion or not str(ubicacion).strip():
            raise ValueError("Ubicación obligatoria.")
        if not tipo or not str(tipo).strip():
            raise ValueError("Tipo obligatorio.")

        self.db.execute(
            "UPDATE Reunion SET Fecha_reunion = %s, Hora = %s, Ubicacion = %s, Tipo = %s "
            "WHERE id_reunion = %s",
            (fecha, hora, ubicacion.strip(), tipo.strip(), id_reunion),
        )
        return id_reunion

    def eliminar(self, id_reunion):
        if not self.obtener_reunion(id_reunion):
            raise ValueError("La reunión no existe.")
        self.db.execute("DELETE FROM Reunion WHERE id_reunion = %s", (id_reunion,))
        return id_reunion

    def redactar_acta(self, id_reunion, detalles):
        if not self.obtener_reunion(id_reunion):
            raise ValueError("La reunión no existe.")
        if not detalles or not str(detalles).strip():
            raise ValueError("El acta no puede estar vacía.")

        self.db.execute(
            "INSERT INTO Acta (Detalles, Fecha_redaccion, id_reunion) "
            "VALUES (%s, CURRENT_DATE, %s) "
            "ON CONFLICT (id_reunion) DO UPDATE "
            "SET Detalles = EXCLUDED.Detalles, Fecha_redaccion = CURRENT_DATE",
            (detalles.strip(), id_reunion),
        )
        return id_reunion

    def ver_acta(self, id_reunion):
        row = self.db.fetch_one(
            "SELECT Detalles FROM Acta WHERE id_reunion = %s",
            (id_reunion,),
        )
        if not row:
            return None
        return row[0]