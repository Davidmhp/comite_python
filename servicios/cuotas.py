from datetime import date, timedelta
from psycopg2 import errors
from models import validar_periodo, validar_fecha, limpiar_rut


class CuotaService:
    def __init__(self, db):
        self.db = db

    @staticmethod
    def _sumar_mes(periodo):
        y, m = map(int, periodo.split("-"))
        if m == 12:
            return f"{y + 1}-01"
        return f"{y}-{m + 1:02d}"

    @staticmethod
    def _ultimo_dia_mes(periodo):
        y, m = map(int, periodo.split("-"))
        if m == 12:
            next_month = date(y + 1, 1, 1)
        else:
            next_month = date(y, m + 1, 1)
        return (next_month - timedelta(days=1)).isoformat()

    def listar(self):
        return self.db.fetch_all(
            "SELECT c.id_cuota, s.Rut, s.Nombre, c.periodo, c.monto, c.Estado "
            "FROM Cuota c JOIN Socio s ON c.id_socio = s.id_socio "
            "ORDER BY c.periodo DESC"
        )

    def registrar(self, rut, periodo, fecha_v):
        if not validar_periodo(periodo):
            raise ValueError("Periodo inválido. Formato AAAA-MM y mes 01-12.")
        if not validar_fecha(fecha_v):
            raise ValueError("Fecha de vencimiento inválida (AAAA-MM-DD).")

        limpio = limpiar_rut(rut)
        socio = self.db.fetch_one(
            "SELECT id_socio FROM Socio "
            "WHERE Fecha_salida IS NULL "
            "AND REPLACE(REPLACE(Rut,'.',''),'-','') = %s",
            (limpio,),
        )
        if not socio:
            raise ValueError("Socio no encontrado o inactivo.")
        id_socio = socio[0]

        try:
            self.db.execute(
                "INSERT INTO Cuota (periodo, monto, Fecha_vencimiento, Estado, id_socio) "
                "VALUES (%s, 1000, %s, 'Pendiente', %s)",
                (periodo, fecha_v, id_socio),
            )
        except errors.UniqueViolation:
            raise ValueError(f"El socio ya tiene una cuota para el periodo {periodo}.")

        return id_socio

    def pagar(self, rut, monto_str, periodo_inicio):
        if not validar_periodo(periodo_inicio):
            raise ValueError("Mes de inicio inválido. Formato AAAA-MM.")

        try:
            monto = int(str(monto_str).strip())
        except ValueError:
            raise ValueError("Monto inválido. Debe ser un número entero.")

        if monto < 1000 or monto % 1000 != 0:
            raise ValueError("El monto debe ser múltiplo de 1000 y mínimo 1000.")

        limpio = limpiar_rut(rut)
        socio = self.db.fetch_one(
            "SELECT id_socio FROM Socio "
            "WHERE Fecha_salida IS NULL "
            "AND REPLACE(REPLACE(Rut,'.',''),'-','') = %s",
            (limpio,),
        )
        if not socio:
            raise ValueError("Socio no encontrado o inactivo.")
        id_socio = socio[0]

        meses = monto // 1000
        periodo_actual = periodo_inicio

        for _ in range(meses):
            row = self.db.fetch_one(
                "SELECT Estado FROM Cuota WHERE id_socio = %s AND periodo = %s",
                (id_socio, periodo_actual),
            )
            if row and row[0] == "Pagada":
                raise ValueError(f"El socio ya pagó el periodo {periodo_actual}. Operación abortada.")
            periodo_actual = self._sumar_mes(periodo_actual)

        with self.db.transaction() as d:
            periodo_actual = periodo_inicio
            for _ in range(meses):
                row = d.fetch_one(
                    "SELECT id_cuota FROM Cuota WHERE id_socio = %s AND periodo = %s",
                    (id_socio, periodo_actual),
                )
                fecha_v = self._ultimo_dia_mes(periodo_actual)
                if row is None:
                    id_cuota = d.insert_returning(
                        "INSERT INTO Cuota (periodo, monto, Fecha_vencimiento, Estado, id_socio) "
                        "VALUES (%s, 1000, %s, 'Pagada', %s) RETURNING id_cuota",
                        (periodo_actual, fecha_v, id_socio),
                    )
                else:
                    id_cuota = row[0]
                    d.execute(
                        "UPDATE Cuota SET Estado = 'Pagada' WHERE id_cuota = %s",
                        (id_cuota,),
                    )

                d.execute(
                    "INSERT INTO Tesoreria (tipo_movimiento, monto, fecha, descripcion, id_cuota) "
                    "VALUES ('Ingreso', 1000, CURRENT_DATE, %s, %s)",
                    (f"Pago Cuota {periodo_actual}", id_cuota),
                )
                periodo_actual = self._sumar_mes(periodo_actual)

        return monto

    def eliminar(self, id_cuota):
        try:
            id_int = int(str(id_cuota).strip())
        except ValueError:
            raise ValueError("ID de cuota inválido.")

        existe = self.db.fetch_one("SELECT id_cuota FROM Cuota WHERE id_cuota = %s", (id_int,))
        if not existe:
            raise ValueError("La cuota no existe.")

        with self.db.transaction() as d:
            d.execute("DELETE FROM Tesoreria WHERE id_cuota = %s", (id_int,))
            d.execute("DELETE FROM Cuota WHERE id_cuota = %s", (id_int,))

        return id_int