import re
from datetime import datetime


def limpiar_rut(rut):
    return re.sub(r"[.\-\s]", "", str(rut)).upper()


def formatear_rut(rut):
    limpio = limpiar_rut(rut)
    if len(limpio) < 2:
        return str(rut)
    cuerpo, dv = limpio[:-1], limpio[-1]
    cuerpo_con_puntos = ""
    while len(cuerpo) > 3:
        cuerpo_con_puntos = "." + cuerpo[-3:] + cuerpo_con_puntos
        cuerpo = cuerpo[:-3]
    cuerpo_con_puntos = cuerpo + cuerpo_con_puntos
    return f"{cuerpo_con_puntos}-{dv}"


def validar_rut(rut):
    limpio = limpiar_rut(rut)
    return bool(re.fullmatch(r"[0-9]{7,8}[0-9K]", limpio))


def validar_nombre(texto):
    texto = str(texto).strip()
    return bool(re.fullmatch(r"[A-Za-zÁÉÍÓÚÜáéíóúüÑñ ]+", texto)) and len(texto) > 0


def validar_periodo(periodo):
    return bool(re.fullmatch(r"[0-9]{4}-(0[1-9]|1[0-2])", str(periodo).strip()))


def validar_fecha(fecha_str):
    fecha_str = str(fecha_str).strip()
    if not re.fullmatch(r"[0-9]{4}-(0[1-9]|1[0-2])-(0[1-9]|[12][0-9]|3[01])", fecha_str):
        return False
    try:
        datetime.strptime(fecha_str, "%Y-%m-%d")
        return True
    except ValueError:
        return False


def validar_hora(hora_str):
    return bool(re.fullmatch(r"([01][0-9]|2[0-3]):[0-5][0-9]", str(hora_str).strip()))


class Persona:
    """Clase base con atributos encapsulados."""

    def __init__(self, rut=None, nombre=None, apellido_p=None, telefono=None, correo=None, direccion=None):
        self._rut = None
        self._nombre = None
        self._apellido_p = None
        self._telefono = telefono
        self._correo = correo
        self._direccion = direccion

        if rut is not None:
            self.rut = rut
        if nombre is not None:
            self.nombre = nombre
        if apellido_p is not None:
            self.apellido_p = apellido_p

    @property
    def rut(self):
        return self._rut

    @rut.setter
    def rut(self, value):
        if not validar_rut(value):
            raise ValueError("RUT inválido")
        self._rut = formatear_rut(value)

    @property
    def nombre(self):
        return self._nombre

    @nombre.setter
    def nombre(self, value):
        if not validar_nombre(value):
            raise ValueError("Nombre inválido: solo letras y espacios")
        self._nombre = str(value).strip()

    @property
    def apellido_p(self):
        return self._apellido_p

    @apellido_p.setter
    def apellido_p(self, value):
        if not validar_nombre(value):
            raise ValueError("Apellido inválido: solo letras y espacios")
        self._apellido_p = str(value).strip()

    @property
    def telefono(self):
        return self._telefono

    @property
    def correo(self):
        return self._correo

    @property
    def direccion(self):
        return self._direccion


class Socio(Persona):
    """Hereda de Persona. Representa a un socio del comité."""

    def __init__(self, rut, nombre, apellido_p, id_socio=None, fecha_ingreso=None, fecha_salida=None):
        super().__init__(rut=rut, nombre=nombre, apellido_p=apellido_p)
        self._id_socio = id_socio
        self._fecha_ingreso = fecha_ingreso
        self._fecha_salida = fecha_salida

    @property
    def id_socio(self):
        return self._id_socio

    @property
    def fecha_ingreso(self):
        return self._fecha_ingreso

    @property
    def fecha_salida(self):
        return self._fecha_salida

    def esta_activo(self):
        return self._fecha_salida is None


class Directivo(Persona):
    """Hereda de Persona. Representa a un miembro de la directiva."""

    def __init__(self, rol, usuario, nombre="Directivo"):
        super().__init__(nombre=nombre)
        self._rol = rol
        self._usuario = usuario

    @property
    def rol(self):
        return self._rol

    @property
    def usuario(self):
        return self._usuario


class Cuota:
    def __init__(self, id_socio, periodo, fecha_vencimiento, monto=1000, estado="Pendiente", id_cuota=None):
        self._id_cuota = id_cuota
        self._id_socio = id_socio
        self._periodo = None
        self._monto = None
        self._fecha_vencimiento = None
        self._estado = estado

        self.periodo = periodo
        self.monto = monto
        self.fecha_vencimiento = fecha_vencimiento

    @property
    def id_cuota(self):
        return self._id_cuota

    @property
    def id_socio(self):
        return self._id_socio

    @property
    def periodo(self):
        return self._periodo

    @periodo.setter
    def periodo(self, value):
        if not validar_periodo(value):
            raise ValueError("Periodo inválido: use AAAA-MM y mes 01-12")
        self._periodo = str(value).strip()

    @property
    def monto(self):
        return self._monto

    @monto.setter
    def monto(self, value):
        if float(value) <= 0:
            raise ValueError("Monto inválido")
        self._monto = value

    @property
    def fecha_vencimiento(self):
        return self._fecha_vencimiento

    @fecha_vencimiento.setter
    def fecha_vencimiento(self, value):
        if not validar_fecha(value):
            raise ValueError("Fecha de vencimiento inválida")
        self._fecha_vencimiento = str(value).strip()

    @property
    def estado(self):
        return self._estado


class Reunion:
    def __init__(self, fecha_reunion, hora, ubicacion, tipo, id_reunion=None):
        self._id_reunion = id_reunion
        self._fecha_reunion = None
        self._hora = None
        self._ubicacion = None
        self._tipo = None

        self.fecha_reunion = fecha_reunion
        self.hora = hora
        self.ubicacion = ubicacion
        self.tipo = tipo

    @property
    def id_reunion(self):
        return self._id_reunion

    @property
    def fecha_reunion(self):
        return self._fecha_reunion

    @fecha_reunion.setter
    def fecha_reunion(self, value):
        if not validar_fecha(value):
            raise ValueError("Fecha de reunión inválida")
        self._fecha_reunion = str(value).strip()

    @property
    def hora(self):
        return self._hora

    @hora.setter
    def hora(self, value):
        if not validar_hora(value):
            raise ValueError("Hora inválida: use HH:MM")
        self._hora = str(value).strip()

    @property
    def ubicacion(self):
        return self._ubicacion

    @ubicacion.setter
    def ubicacion(self, value):
        if not str(value).strip():
            raise ValueError("Ubicación obligatoria")
        self._ubicacion = str(value).strip()

    @property
    def tipo(self):
        return self._tipo

    @tipo.setter
    def tipo(self, value):
        if not str(value).strip():
            raise ValueError("Tipo obligatorio")
        self._tipo = str(value).strip()


class Acta:
    def __init__(self, id_reunion, detalles, fecha_redaccion=None, id_acta=None):
        self._id_acta = id_acta
        self._id_reunion = id_reunion
        self._detalles = str(detalles).strip() if detalles else ""
        self._fecha_redaccion = fecha_redaccion

    @property
    def id_acta(self):
        return self._id_acta

    @property
    def id_reunion(self):
        return self._id_reunion

    @property
    def detalles(self):
        return self._detalles

    @property
    def fecha_redaccion(self):
        return self._fecha_redaccion


class Asistencia:
    def __init__(self, id_socio, id_reunion, estado="Ausente", id_asistencia=None):
        self._id_asistencia = id_asistencia
        self._id_socio = id_socio
        self._id_reunion = id_reunion
        self._estado = estado

    @property
    def id_asistencia(self):
        return self._id_asistencia

    @property
    def id_socio(self):
        return self._id_socio

    @property
    def id_reunion(self):
        return self._id_reunion

    @property
    def estado(self):
        return self._estado


class Gasto:
    def __init__(self, descripcion, monto, categoria, fecha=None, id_gasto=None):
        self._id_gasto = id_gasto
        self._descripcion = str(descripcion).strip()
        self._monto = monto
        self._fecha = fecha
        self._categoria = str(categoria).strip()

    @property
    def id_gasto(self):
        return self._id_gasto

    @property
    def descripcion(self):
        return self._descripcion

    @property
    def monto(self):
        return self._monto

    @property
    def fecha(self):
        return self._fecha

    @property
    def categoria(self):
        return self._categoria


class Tesoreria:
    def __init__(self, tipo_movimiento, monto, descripcion, fecha=None, id_cuota=None, id_gasto=None, id_tesoreria=None):
        self._id_tesoreria = id_tesoreria
        self._tipo_movimiento = tipo_movimiento
        self._monto = monto
        self._fecha = fecha
        self._descripcion = str(descripcion).strip()
        self._id_cuota = id_cuota
        self._id_gasto = id_gasto

    @property
    def id_tesoreria(self):
        return self._id_tesoreria

    @property
    def tipo_movimiento(self):
        return self._tipo_movimiento

    @property
    def monto(self):
        return self._monto

    @property
    def fecha(self):
        return self._fecha

    @property
    def descripcion(self):
        return self._descripcion

    @property
    def id_cuota(self):
        return self._id_cuota

    @property
    def id_gasto(self):
        return self._id_gasto