from ui import list_menu, form, entry, info, error, question, text_info, checklist
from servicios.socios import SocioService
from servicios.cuotas import CuotaService
from servicios.tesoreria import TesoreriaService
from servicios.reuniones import ReunionService
from servicios.reportes import ReporteService


def _no_vacios(*campos):
    if any(not str(c).strip() for c in campos):
        raise ValueError("No se pueden dejar campos vacíos.")


# ============================================================
# MÓDULO SOCIOS
# ============================================================

def menu_socios(db):
    service = SocioService(db)
    while True:
        op = list_menu(
            "Gestión de Socios",
            "<span size='large' weight='bold'>Módulo de Socios</span>",
            [
                "1. Ver lista de Socios",
                "2. Agregar nuevo Socio",
                "3. Modificar Socio",
                "4. Inactivar/Eliminar Socio",
                "5. Volver al menú principal",
            ],
            width=450,
            height=300,
        )
        if op is None or "Volver" in op:
            break

        try:
            if "Ver lista" in op:
                filas = service.listar()
                contenido = "ID | RUT | Nombre | Apellido | Ingreso | Salida\n"
                contenido += "-" * 70 + "\n"
                for r in filas:
                    contenido += f"{r[0]} | {r[1]} | {r[2]} | {r[3]} | {r[4]} | {r[5] or '-'}\n"
                text_info("Lista de Socios", contenido, width=800, height=400)

            elif "Agregar" in op:
                datos = form(
                    "Agregar Socio",
                    "Ingrese los datos del nuevo socio:",
                    [
                        "Nombre:REQ",
                        "Apellido Paterno:REQ",
                        "RUT (sin puntos ni guion):REQ",
                    ],
                )
                if datos is None:
                    continue
                nom, appell, rut = datos[0], datos[1], datos[2]
                _no_vacios(nom, appell, rut)
                rut_bonito = service.agregar(nom, appell, rut)
                info(f"Socio {nom} {appell} agregado exitosamente.\nRUT: {rut_bonito}")

            elif "Modificar" in op:
                id_mod = entry("Modificar Socio", "Ingrese el ID del socio a modificar:")
                if id_mod is None:
                    continue
                datos = form(
                    "Modificar Socio",
                    f"Nuevos datos para socio ID: {id_mod}",
                    ["Nuevo Nombre:REQ", "Nuevo Apellido Paterno:REQ"],
                    width=400,
                    height=200,
                )
                if datos is None:
                    continue
                nom, appell = datos[0], datos[1]
                _no_vacios(nom, appell)
                service.modificar(id_mod, nom, appell)
                info("Socio actualizado exitosamente.")

            elif "Inactivar" in op:
                id_del = entry("Inactivar/Eliminar Socio", "Ingrese el ID del socio:")
                if id_del is None:
                    continue

                id_int = int(str(id_del).strip())
                fila = db.fetch_one(
                    "SELECT COUNT(*) FROM Tesoreria t "
                    "JOIN Cuota c ON t.id_cuota = c.id_cuota "
                    "WHERE c.id_socio = %s",
                    (id_int,),
                )
                tiene_pagos = fila[0] if fila else 0

                if tiene_pagos > 0:
                    if question(
                        "Este socio registra pagos en Tesorería.\n"
                        "NO se puede eliminar sin descuadrar la contabilidad.\n\n"
                        "¿Desea INACTIVARLO (registrar fecha de salida)?"
                    ):
                        msg = service.inactivar_eliminar(id_int)
                        info(msg)
                else:
                    if question("No tiene pagos. ¿Eliminar definitivamente?"):
                        msg = service.inactivar_eliminar(id_int)
                        info(msg)

        except Exception as e:
            error(str(e))


# ============================================================
# MÓDULO CUOTAS
# ============================================================

def menu_cuotas(db):
    service = CuotaService(db)
    while True:
        op = list_menu(
            "Gestión de Cuotas",
            "<span size='large' weight='bold'>Módulo de Cuotas</span>",
            [
                "1. Ver todas las cuotas",
                "2. Registrar nueva cuota",
                "3. Pagar cuota",
                "4. Eliminar cuota",
                "5. Volver al menú principal",
            ],
            width=450,
            height=300,
        )
        if op is None or "Volver" in op:
            break

        try:
            if "Ver todas" in op:
                filas = service.listar()
                contenido = "ID | RUT | Nombre | Periodo | Monto | Estado\n"
                contenido += "-" * 70 + "\n"
                for r in filas:
                    contenido += f"{r[0]} | {r[1]} | {r[2]} | {r[3]} | {r[4]} | {r[5]}\n"
                text_info("Lista de Cuotas", contenido, width=800, height=400)

            elif "Registrar" in op:
                datos = form(
                    "Registrar Cuota",
                    "Registrar deuda mensual ($1000):",
                    [
                        "RUT del Socio:REQ",
                        "Periodo (AAAA-MM):REQ",
                        "Fecha Vencimiento (AAAA-MM-DD):REQ",
                    ],
                )
                if datos is None:
                    continue
                _no_vacios(datos[0], datos[1], datos[2])
                service.registrar(datos[0], datos[1], datos[2])
                info(f"Cuota de {datos[1]} registrada con éxito.")

            elif "Pagar" in op:
                datos = form(
                    "Pagar Cuota",
                    "Pago de una o varias cuotas por adelantado:",
                    [
                        "RUT del Socio:REQ",
                        "Monto (múltiplo de 1000):REQ",
                        "A partir del mes (AAAA-MM):REQ",
                    ],
                )
                if datos is None:
                    continue
                _no_vacios(datos[0], datos[1], datos[2])
                monto = service.pagar(datos[0], datos[1], datos[2])
                info(f"¡Pago registrado con éxito!\nSe ingresaron ${monto} a la tesorería.")

            elif "Eliminar" in op:
                id_del = entry("Eliminar Cuota", "Ingrese el ID de la cuota:")
                if id_del is None:
                    continue
                if question(
                    f"¿Eliminar cuota ID {id_del}?\n"
                    "Esto también eliminará su registro en Tesorería."
                ):
                    service.eliminar(id_del)
                    info("Cuota eliminada exitosamente.")

        except Exception as e:
            error(str(e))


# ============================================================
# MÓDULO TESORERÍA
# ============================================================

def menu_tesoreria(db):
    service = TesoreriaService(db)
    while True:
        op = list_menu(
            "Tesorería",
            "<span size='large' weight='bold'>Módulo de Tesorería</span>",
            [
                "1. Ver Saldo y Movimientos",
                "2. Registrar un Gasto",
                "3. Volver al menú principal",
            ],
            width=450,
            height=250,
        )
        if op is None or "Volver" in op:
            break

        try:
            if "Ver Saldo" in op:
                saldo = service.saldo()
                filas = service.movimientos()
                contenido = "========================================================\n"
                contenido += f"  SALDO ACTUAL EN CAJA: ${saldo}\n"
                contenido += "========================================================\n\n"
                contenido += "ID | Tipo | Monto | Fecha | Descripción\n"
                contenido += "-" * 70 + "\n"
                for r in filas:
                    contenido += f"{r[0]} | {r[1]} | {r[2]} | {r[3]} | {r[4]}\n"
                text_info("Libro de Tesorería", contenido, width=850, height=450)

            elif "Registrar" in op:
                saldo = service.saldo()
                if saldo <= 0:
                    error(
                        f"El comité no tiene saldo disponible (Saldo: ${saldo}).\n"
                        "No se pueden registrar gastos."
                    )
                    continue

                datos = form(
                    "Registrar Gasto",
                    f"<b>Saldo disponible:</b> ${saldo}",
                    [
                        "Descripción del gasto:REQ",
                        "Monto:REQ",
                        "Categoría:REQ",
                    ],
                )
                if datos is None:
                    continue
                _no_vacios(datos[0], datos[1], datos[2])
                monto = service.registrar_gasto(datos[0], datos[1], datos[2])
                info(f"Gasto registrado exitosamente.\nSe han descontado ${monto} de la tesorería.")

        except Exception as e:
            error(str(e))


# ============================================================
# MÓDULO REUNIONES
# ============================================================

def menu_reuniones(db):
    service = ReunionService(db)
    while True:
        op = list_menu(
            "Gestión de Reuniones",
            "<span size='large' weight='bold'>Módulo de Reuniones</span>",
            [
                "1. Ver reuniones agendadas",
                "2. Ver asistencias",
                "3. Registrar reunión",
                "4. Modificar asistencia",
                "5. Redactar Acta",
                "6. Ver Acta",
                "7. Modificar Reunión",
                "8. Eliminar Reunión",
                "9. Volver al menú principal",
            ],
            width=450,
            height=420,
        )
        if op is None or "Volver" in op:
            break

        try:
            if "Ver reuniones" in op:
                filas = service.listar()
                contenido = "ID | Fecha | Hora | Ubicación | Tipo\n"
                contenido += "-" * 60 + "\n"
                for r in filas:
                    contenido += f"{r[0]} | {r[1]} | {r[2]} | {r[3]} | {r[4]}\n"
                text_info("Lista de Reuniones", contenido, width=750, height=350)

            elif "Ver asistencias" in op:
                filas = service.listar_asistencias()
                contenido = "Fecha | Nombre | Apellido | Estado\n"
                contenido += "-" * 60 + "\n"
                for r in filas:
                    contenido += f"{r[0]} | {r[1]} | {r[2]} | {r[3]}\n"
                text_info("Asistencias", contenido, width=800, height=400)

            elif "Registrar reunión" in op:
                datos = form(
                    "Registrar Reunión",
                    "Datos de la nueva reunión:",
                    [
                        "Fecha (AAAA-MM-DD):REQ",
                        "Hora (HH:MM):REQ",
                        "Ubicación:REQ",
                        "Tipo (Ordinaria/Extraordinaria):REQ",
                    ],
                    width=400,
                    height=280,
                )
                if datos is None:
                    continue
                _no_vacios(datos[0], datos[1], datos[2], datos[3])

                fecha_r, hora_r, ubicacion_r, tipo_r = datos[0], datos[1], datos[2], datos[3]
                id_reunion = service.crear(fecha_r, hora_r, ubicacion_r, tipo_r)

                socios = service.socios_activos()
                if not socios:
                    error("No hay socios activos para hacer el pase de lista.")
                    continue

                filas_check = [(s[0], f"{s[1]} {s[2]}", False) for s in socios]
                presentes = checklist(
                    "Pase de Lista",
                    f"Marque los socios presentes en la reunión ID {id_reunion}:",
                    filas_check,
                )
                if presentes is not None:
                    service.guardar_pase_lista(id_reunion, presentes)
                    info("Reunión y asistencias guardadas exitosamente.")

            elif "Modificar asistencia" in op:
                id_mod = entry("Modificar Asistencia", "Ingrese el ID de la reunión:")
                if id_mod is None:
                    continue
                id_mod = int(str(id_mod).strip())

                actuales = service.obtener_asistencia_reunion(id_mod)
                if not actuales:
                    error("No se encontraron registros de asistencia para esa reunión.")
                    continue

                filas_check = [
                    (r[0], f"{r[1]} {r[2]}", r[3] == "Presente")
                    for r in actuales
                ]
                nuevos_presentes = checklist(
                    "Modificar Asistencia",
                    f"Ajuste la lista para la reunión ID {id_mod}:",
                    filas_check,
                )
                if nuevos_presentes is not None:
                    service.actualizar_asistencia(id_mod, nuevos_presentes)
                    info("Asistencias actualizadas exitosamente.")

            elif "Redactar" in op:
                id_acta = entry("Redactar Acta", "Ingrese el ID de la reunión:")
                if id_acta is None:
                    continue
                id_acta = int(str(id_acta).strip())

                datos = form(
                    "Redactar Acta",
                    f"Contenido del acta para la reunión ID {id_acta}:",
                    ["Detalles:TXT"],
                    width=600,
                    height=450,
                )
                if datos is None:
                    continue
                _no_vacios(datos[0])
                service.redactar_acta(id_acta, datos[0])
                info("Acta guardada exitosamente.")

            elif "Ver Acta" in op:
                id_ver = entry("Ver Acta", "Ingrese el ID de la reunión:")
                if id_ver is None:
                    continue
                id_ver = int(str(id_ver).strip())
                acta = service.ver_acta(id_ver)
                if acta:
                    text_info(f"Acta de la Reunión {id_ver}", acta, width=750, height=450)
                else:
                    error("No hay un acta registrada para esta reunión.")

            elif "Modificar Reunión" in op:
                id_mod = entry("Modificar Reunión", "Ingrese el ID de la reunión a modificar:")
                if id_mod is None:
                    continue
                id_mod = int(str(id_mod).strip())

                reunion = service.obtener_reunion(id_mod)
                if not reunion:
                    error("La reunión no existe.")
                    continue

                datos = form(
                    "Modificar Reunión",
                    f"Modifique los datos de la reunión ID {id_mod}:",
                    [
                        "Fecha (AAAA-MM-DD):REQ",
                        "Hora (HH:MM):REQ",
                        "Ubicación:REQ",
                        "Tipo:REQ",
                    ],
                    width=400,
                    height=280,
                )
                if datos is None:
                    continue
                _no_vacios(datos[0], datos[1], datos[2], datos[3])

                service.modificar(id_mod, datos[0], datos[1], datos[2], datos[3])
                info("Reunión modificada exitosamente.")

            elif "Eliminar Reunión" in op:
                id_del = entry("Eliminar Reunión", "Ingrese el ID de la reunión a eliminar:")
                if id_del is None:
                    continue
                id_del = int(str(id_del).strip())

                if question(
                    f"¿Eliminar la reunión ID {id_del}?\n"
                    "Se borrarán también sus asistencias y actas."
                ):
                    service.eliminar(id_del)
                    info("Reunión eliminada exitosamente.")

        except Exception as e:
            error(str(e))


# ============================================================
# MÓDULO REPORTES
# ============================================================

def menu_reportes(db):
    service = ReporteService(db)
    while True:
        op = list_menu(
            "Generación de Reportes",
            "<span size='large' weight='bold'>Exportar a Excel (CSV)</span>\n"
            "Los reportes se actualizarán automáticamente en la misma carpeta.",
            [
                "1. Reporte de Socios Morosos",
                "2. Reporte de Flujo de Caja",
                "3. Reporte General de Cuotas",
                "4. Volver al menú principal",
            ],
            width=450,
            height=280,
        )
        if op is None or "Volver" in op:
            break

        try:
            if "Morosos" in op:
                ruta = service.morosos()
                info(f"Reporte creado/actualizado:\n<b>{ruta}</b>")
            elif "Flujo de Caja" in op:
                ruta = service.flujo_caja()
                info(f"Reporte creado/actualizado:\n<b>{ruta}</b>")
            elif "General" in op:
                ruta = service.cuotas_general()
                info(f"Reporte creado/actualizado:\n<b>{ruta}</b>")
        except Exception as e:
            error(str(e))


# ============================================================
# MENÚS PRINCIPALES POR ROL
# ============================================================

def menu_presidente(db):
    while True:
        op = list_menu(
            "Menú Principal",
            "<span size='x-large' weight='bold' color='#005a9c'>"
            "Panel de Control - Presidente</span>\nSeleccione el módulo:",
            [
                "👤  Gestión de Socios",
                "💰  Gestión de Cuotas",
                "📅  Reuniones y Asistencias",
                "💵  Tesorería y Gastos",
                "📊  Generar Reportes",
                "🚪  Cerrar Sesión",
            ],
            width=450,
            height=400,
        )
        if op is None or "Cerrar" in op:
            break

        if "Socios" in op:
            menu_socios(db)
        elif "Cuotas" in op:
            menu_cuotas(db)
        elif "Reuniones" in op:
            menu_reuniones(db)
        elif "Tesorería" in op:
            menu_tesoreria(db)
        elif "Reportes" in op:
            menu_reportes(db)


def menu_tesorero(db):
    while True:
        op = list_menu(
            "Menú Principal",
            "<span size='x-large' weight='bold' color='#005a9c'>"
            "Panel de Control - Tesorero</span>\nGestión financiera del comité:",
            [
                "💰  Gestión de Cuotas",
                "💵  Tesorería y Gastos",
                "📊  Generar Reportes",
                "🚪  Cerrar Sesión",
            ],
            width=450,
            height=300,
        )
        if op is None or "Cerrar" in op:
            break

        if "Cuotas" in op:
            menu_cuotas(db)
        elif "Tesorería" in op:
            menu_tesoreria(db)
        elif "Reportes" in op:
            menu_reportes(db)


def menu_secretario(db):
    while True:
        op = list_menu(
            "Menú Principal",
            "<span size='x-large' weight='bold' color='#005a9c'>"
            "Panel de Control - Secretario</span>\nGestión de socios y actas:",
            [
                "👤  Gestión de Socios",
                "📅  Reuniones y Actas",
                "🚪  Cerrar Sesión",
            ],
            width=450,
            height=280,
        )
        if op is None or "Cerrar" in op:
            break

        if "Socios" in op:
            menu_socios(db)
        elif "Reuniones" in op:
            menu_reuniones(db)


def menu_socio(db, socio_id, socio_nombre):
    while True:
        op = list_menu(
            "Menú Socio",
            f"<span size='x-large' weight='bold' color='#005a9c'>"
            f"Bienvenido/a, {socio_nombre}</span>\nConsulta tu información personal:",
            [
                "👤  Ver mis datos personales",
                "💰  Ver mis cuotas",
                "📅  Ver reuniones agendadas",
                "🚪  Cerrar Sesión",
            ],
            width=450,
            height=300,
        )
        if op is None or "Cerrar" in op:
            break

        try:
            if "datos" in op:
                row = db.fetch_one(
                    "SELECT Nombre, Apellido_P, Rut, Correo, Telefono "
                    "FROM Socio WHERE id_socio = %s",
                    (socio_id,),
                )
                if row:
                    contenido = (
                        f"Nombre: {row[0]} {row[1]}\n"
                        f"RUT: {row[2]}\n"
                        f"Correo: {row[3] or '-'}\n"
                        f"Teléfono: {row[4] or '-'}\n"
                    )
                    text_info("Mis Datos", contenido, width=600, height=220)

            elif "cuotas" in op:
                filas = db.fetch_all(
                    "SELECT id_cuota, periodo, monto, Estado "
                    "FROM Cuota WHERE id_socio = %s ORDER BY periodo DESC",
                    (socio_id,),
                )
                contenido = "ID | Periodo | Monto | Estado\n"
                contenido += "-" * 50 + "\n"
                for r in filas:
                    contenido += f"{r[0]} | {r[1]} | {r[2]} | {r[3]}\n"
                text_info("Mis Cuotas", contenido, width=600, height=300)

            elif "reuniones" in op:
                filas = db.fetch_all(
                    "SELECT id_reunion, Fecha_reunion, Hora, Ubicacion "
                    "FROM Reunion ORDER BY Fecha_reunion DESC"
                )
                contenido = "ID | Fecha | Hora | Ubicación\n"
                contenido += "-" * 50 + "\n"
                for r in filas:
                    contenido += f"{r[0]} | {r[1]} | {r[2]} | {r[3]}\n"
                text_info("Reuniones Agendadas", contenido, width=600, height=300)

        except Exception as e:
            error(str(e))