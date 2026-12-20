import psycopg2

import config
from db import Database
from models import limpiar_rut
from ui import list_menu, entry, error

MAX_INTENTOS = 3


class AuthService:
    """Servicio de autenticación con separación de credenciales."""

    @staticmethod
    def _login_directivo(usuario_db, titulo):
        intentos = 0
        while intentos < MAX_INTENTOS:
            password = entry(titulo, f"Ingrese contraseña de {titulo}:", hide=True)
            if password is None:
                return None
            try:
                db = Database(user=usuario_db, password=password)
                return db
            except psycopg2.OperationalError:
                intentos += 1
                error(f"Contraseña incorrecta.\nIntento {intentos} de {MAX_INTENTOS}")
        error("Cuenta bloqueada por seguridad. Contacte al administrador.")
        return None

    @staticmethod
    def _login_socio():
        intentos = 0
        while intentos < MAX_INTENTOS:
            rut_input = entry("Ingreso Socio", "Ingrese su RUT (sin puntos ni guion):")
            if rut_input is None:
                return None

            rut_limpio = limpiar_rut(rut_input)
            try:
                db = Database(
                    user=config.SOCIO_DB_USER,
                    password=config.SOCIO_DB_PASSWORD,
                )
            except psycopg2.OperationalError:
                error("No se pudo conectar con el usuario de consulta.")
                return None

            row = db.fetch_one(
                "SELECT id_socio, Nombre FROM Socio "
                "WHERE Fecha_salida IS NULL "
                "AND REPLACE(REPLACE(Rut,'.',''),'-','') = %s",
                (rut_limpio,),
            )
            if not row:
                db.close()
                error("RUT no registrado o socio inactivo.")
                intentos += 1
                continue

            id_socio, nombre = row
            pass_esperada = rut_limpio[:6]

            while intentos < MAX_INTENTOS:
                password = entry(
                    "Autenticación Socio",
                    "Ingrese contraseña (primeros 6 dígitos del RUT):",
                    hide=True,
                )
                if password is None:
                    db.close()
                    return None
                if password == pass_esperada:
                    return {
                        "rol": "socio",
                        "db": db,
                        "socio_id": id_socio,
                        "socio_nombre": nombre,
                    }
                intentos += 1
                error(f"Contraseña incorrecta.\nIntento {intentos} de {MAX_INTENTOS}")

            db.close()
            break

        error("Cuenta bloqueada por seguridad. Contacte al administrador.")
        return None

    @classmethod
    def login(cls):
        rol = list_menu(
            "Acceso al Sistema",
            "<span size='x-large' weight='bold'>Comité de Vivienda</span>\n"
            "<span color='gray'>Seleccione su rol para ingresar al sistema</span>",
            ["👑  Presidente", "💰  Tesorero", "📝  Secretario", "👤  Socio"],
            width=400,
            height=350,
        )

        if rol is None:
            return None

        if "Presidente" in rol:
            db = cls._login_directivo("presidente", "Presidente")
            return {"rol": "presidente", "db": db} if db else None

        if "Tesorero" in rol:
            db = cls._login_directivo("tesorero", "Tesorero")
            return {"rol": "tesorero", "db": db} if db else None

        if "Secretario" in rol:
            db = cls._login_directivo("secretario", "Secretario")
            return {"rol": "secretario", "db": db} if db else None

        if "Socio" in rol:
            return cls._login_socio()

        return None