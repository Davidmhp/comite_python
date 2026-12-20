from decimal import Decimal, InvalidOperation


class TesoreriaService:
    def __init__(self, db):
        self.db = db

    def saldo(self):
        row = self.db.fetch_one(
            "SELECT COALESCE(SUM(CASE WHEN tipo_movimiento = 'Ingreso' THEN monto ELSE -monto END), 0) "
            "FROM Tesoreria"
        )
        return Decimal(row[0])

    def movimientos(self):
        return self.db.fetch_all(
            "SELECT id_tesoreria, tipo_movimiento, monto, fecha, descripcion "
            "FROM Tesoreria ORDER BY fecha DESC, id_tesoreria DESC"
        )

    def registrar_gasto(self, descripcion, monto_str, categoria):
        if not descripcion or not str(descripcion).strip():
            raise ValueError("La descripción es obligatoria.")
        if not categoria or not str(categoria).strip():
            raise ValueError("La categoría es obligatoria.")

        try:
            monto = Decimal(str(monto_str).strip())
        except (InvalidOperation, ValueError):
            raise ValueError("Monto inválido.")

        if monto <= 0:
            raise ValueError("El monto debe ser mayor a 0.")

        saldo = self.saldo()
        if saldo <= 0:
            raise ValueError(f"El comité no tiene saldo disponible (Saldo: ${saldo}).")
        if monto > saldo:
            raise ValueError(f"El monto (${monto}) supera el saldo disponible (${saldo}).")

        with self.db.transaction() as d:
            id_gasto = d.insert_returning(
                "INSERT INTO Gasto (descripcion, Monto, Fecha, Categoria) "
                "VALUES (%s, %s, CURRENT_DATE, %s) RETURNING id_gasto",
                (descripcion.strip(), monto, categoria.strip()),
            )
            d.execute(
                "INSERT INTO Tesoreria (tipo_movimiento, monto, fecha, descripcion, id_gasto) "
                "VALUES ('Egreso', %s, CURRENT_DATE, %s, %s)",
                (monto, descripcion.strip(), id_gasto),
            )

        return monto