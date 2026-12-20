import os


class ReporteService:
    def __init__(self, db):
        self.db = db

    def _exportar(self, nombre_archivo, consulta_copy):
        ruta = os.path.join(os.getcwd(), nombre_archivo)
        with open(ruta, "wb") as archivo:
            with self.db.connection.cursor() as cur:
                cur.copy_expert(consulta_copy, archivo)
        return ruta

    def morosos(self):
        consulta = """
            COPY (
                SELECT s.Rut, s.Nombre, s.Apellido_P, c.periodo, c.monto, c.Estado
                FROM Cuota c
                JOIN Socio s ON c.id_socio = s.id_socio
                WHERE c.Estado = 'Pendiente'
                ORDER BY s.Nombre
            ) TO STDOUT WITH CSV HEADER DELIMITER ';'
        """
        return self._exportar("reporte_morosos.csv", consulta)

    def flujo_caja(self):
        consulta = """
            COPY (
                SELECT
                    t.id_tesoreria,
                    t.fecha,
                    t.tipo_movimiento,
                    t.monto,
                    CASE
                        WHEN t.tipo_movimiento = 'Ingreso'
                            THEN 'Pago de cuota: ' || s.Nombre || ' ' || s.Apellido_P ||
                                 ' (Periodo: ' || c.periodo || ')'
                        WHEN t.tipo_movimiento = 'Egreso'
                            THEN 'Gasto: ' || g.descripcion ||
                                 ' (Categoría: ' || g.Categoria || ')'
                        ELSE t.descripcion
                    END AS detalle_completo
                FROM Tesoreria t
                LEFT JOIN Cuota c ON t.id_cuota = c.id_cuota
                LEFT JOIN Socio s ON c.id_socio = s.id_socio
                LEFT JOIN Gasto g ON t.id_gasto = g.id_gasto
                ORDER BY t.fecha DESC, t.id_tesoreria DESC
            ) TO STDOUT WITH CSV HEADER DELIMITER ';'
        """
        return self._exportar("reporte_tesoreria.csv", consulta)

    def cuotas_general(self):
        consulta = """
            COPY (
                SELECT
                    c.id_cuota,
                    s.Rut,
                    s.Nombre,
                    s.Apellido_P,
                    c.periodo,
                    c.monto,
                    c.Estado,
                    c.Fecha_vencimiento
                FROM Cuota c
                JOIN Socio s ON c.id_socio = s.id_socio
                ORDER BY c.periodo DESC, s.Nombre
            ) TO STDOUT WITH CSV HEADER DELIMITER ';'
        """
        return self._exportar("reporte_cuotas.csv", consulta)