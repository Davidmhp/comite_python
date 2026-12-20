from auth import AuthService
from vistas import menu_presidente, menu_tesorero, menu_secretario, menu_socio


def main():
    sesion = AuthService.login()
    if sesion is None:
        return

    db = sesion["db"]
    rol = sesion["rol"]

    try:
        if rol == "presidente":
            menu_presidente(db)
        elif rol == "tesorero":
            menu_tesorero(db)
        elif rol == "secretario":
            menu_secretario(db)
        elif rol == "socio":
            menu_socio(db, sesion["socio_id"], sesion["socio_nombre"])
    finally:
        db.close()


if __name__ == "__main__":
    main()