"""
models.py - Tablas de la base de datos (SQLAlchemy -> MySQL)
"""
from datetime import datetime

from flask_login import UserMixin
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.dialects.mysql import LONGBLOB
from werkzeug.security import check_password_hash, generate_password_hash

db = SQLAlchemy()
INNODB = {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"}

ROLES = {"vecino": "Vecino", "lider": "Líder vecinal", "admin": "Administrador municipal"}
TAREAS = {"limpieza": "Limpieza", "riego": "Riego", "poda": "Poda", "plantacion": "Plantación"}
ESTADOS_PARQUE = {"bueno": "Bueno", "regular": "Regular", "malo": "Necesita atención"}
ESTADOS_REPORTE = {"pendiente": "Pendiente", "en_revision": "En revisión", "atendido": "Atendido"}
TIPOS_REPORTE = {
    "basura": "Acumulación de basura",
    "riego": "Falta de riego",
    "danio": "Área dañada",
    "poda": "Necesidad de poda",
    "otro": "Otro",
}
ESTADOS_JORNADA = {"programada": "Programada", "realizada": "Realizada", "cancelada": "Cancelada"}
ESTADOS_SOLICITUD = {"pendiente": "Pendiente", "aprobada": "Aprobada", "rechazada": "Rechazada"}


class Usuario(UserMixin, db.Model):
    __tablename__ = "usuarios"
    __table_args__ = INNODB
    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    telefono = db.Column(db.String(20))
    password_hash = db.Column(db.String(255), nullable=False)
    rol = db.Column(db.Enum("vecino", "lider", "admin", name="rol_usuario"), nullable=False, default="vecino")
    activo = db.Column(db.Boolean, default=True)
    creado = db.Column(db.DateTime, default=datetime.now)

    def set_password(self, clave):
        self.password_hash = generate_password_hash(clave)

    def check_password(self, clave):
        return check_password_hash(self.password_hash, clave)

    @property
    def rol_nombre(self):
        return ROLES.get(self.rol, self.rol)


class Parque(db.Model):
    __tablename__ = "parques"
    __table_args__ = INNODB
    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(120), nullable=False)
    direccion = db.Column(db.String(200))
    descripcion = db.Column(db.Text)
    latitud = db.Column(db.Float)
    longitud = db.Column(db.Float)
    estado = db.Column(db.Enum("bueno", "regular", "malo", name="estado_parque"), default="regular")
    necesidades = db.Column(db.Text)
    foto = db.Column(db.String(255))
    actualizado = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now)

    reportes = db.relationship("Reporte", backref="parque", lazy=True)
    jornadas = db.relationship("Jornada", backref="parque", lazy=True)


class Reporte(db.Model):
    __tablename__ = "reportes"
    __table_args__ = INNODB
    id = db.Column(db.Integer, primary_key=True)
    usuario_id = db.Column(db.Integer, db.ForeignKey("usuarios.id"), nullable=False)
    parque_id = db.Column(db.Integer, db.ForeignKey("parques.id"), nullable=False)
    tipo = db.Column(db.String(20), nullable=False)
    descripcion = db.Column(db.Text, nullable=False)
    foto = db.Column(db.String(255))
    latitud = db.Column(db.Float)
    longitud = db.Column(db.Float)
    estado = db.Column(db.Enum("pendiente", "en_revision", "atendido", name="estado_reporte"), default="pendiente")
    respuesta = db.Column(db.Text)
    creado = db.Column(db.DateTime, default=datetime.now)
    actualizado = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now)

    usuario = db.relationship("Usuario", backref="reportes")


class Jornada(db.Model):
    __tablename__ = "jornadas"
    __table_args__ = INNODB
    id = db.Column(db.Integer, primary_key=True)
    parque_id = db.Column(db.Integer, db.ForeignKey("parques.id"), nullable=False)
    lider_id = db.Column(db.Integer, db.ForeignKey("usuarios.id"), nullable=False)
    reporte_id = db.Column(db.Integer, db.ForeignKey("reportes.id"))
    titulo = db.Column(db.String(150), nullable=False)
    descripcion = db.Column(db.Text)
    fecha = db.Column(db.Date, nullable=False)
    hora_inicio = db.Column(db.Time, nullable=False)
    hora_fin = db.Column(db.Time, nullable=False)
    cupos = db.Column(db.Integer, nullable=False, default=20)
    estado = db.Column(db.Enum("programada", "realizada", "cancelada", name="estado_jornada"), default="programada")
    creado = db.Column(db.DateTime, default=datetime.now)

    lider = db.relationship("Usuario", backref="jornadas_lideradas")
    reporte = db.relationship("Reporte", backref="jornadas")
    inscripciones = db.relationship("Inscripcion", backref="jornada", lazy=True, cascade="all, delete-orphan")
    resultado = db.relationship("ResultadoJornada", backref="jornada", uselist=False, cascade="all, delete-orphan")

    @property
    def cupos_disponibles(self):
        return self.cupos - len(self.inscripciones)


class Inscripcion(db.Model):
    __tablename__ = "inscripciones"
    __table_args__ = (db.UniqueConstraint("jornada_id", "usuario_id", name="uq_jornada_usuario"), INNODB)
    id = db.Column(db.Integer, primary_key=True)
    jornada_id = db.Column(db.Integer, db.ForeignKey("jornadas.id"), nullable=False)
    usuario_id = db.Column(db.Integer, db.ForeignKey("usuarios.id"), nullable=False)
    tarea = db.Column(db.Enum("limpieza", "riego", "poda", "plantacion", name="tipo_tarea"), nullable=False)
    asistio = db.Column(db.Boolean, default=False)
    completada = db.Column(db.Boolean, default=False)
    creado = db.Column(db.DateTime, default=datetime.now)

    usuario = db.relationship("Usuario", backref="inscripciones")


class ResultadoJornada(db.Model):
    __tablename__ = "resultados_jornada"
    __table_args__ = INNODB
    id = db.Column(db.Integer, primary_key=True)
    jornada_id = db.Column(db.Integer, db.ForeignKey("jornadas.id"), unique=True, nullable=False)
    resumen = db.Column(db.Text, nullable=False)
    foto_antes = db.Column(db.String(255))
    foto_despues = db.Column(db.String(255))
    nuevo_estado_parque = db.Column(db.String(10))
    registrado = db.Column(db.DateTime, default=datetime.now)


class Herramienta(db.Model):
    __tablename__ = "herramientas"
    __table_args__ = INNODB
    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(100), nullable=False)
    tipo = db.Column(db.Enum("herramienta", "insumo", name="tipo_herramienta"), default="herramienta")
    cantidad = db.Column(db.Integer, default=0)
    descripcion = db.Column(db.String(255))


class SolicitudHerramienta(db.Model):
    __tablename__ = "solicitudes_herramientas"
    __table_args__ = INNODB
    id = db.Column(db.Integer, primary_key=True)
    jornada_id = db.Column(db.Integer, db.ForeignKey("jornadas.id"), nullable=False)
    herramienta_id = db.Column(db.Integer, db.ForeignKey("herramientas.id"), nullable=False)
    solicitante_id = db.Column(db.Integer, db.ForeignKey("usuarios.id"), nullable=False)
    cantidad = db.Column(db.Integer, nullable=False, default=1)
    estado = db.Column(db.Enum("pendiente", "aprobada", "rechazada", name="estado_solicitud"), default="pendiente")
    creado = db.Column(db.DateTime, default=datetime.now)

    jornada = db.relationship("Jornada", backref="solicitudes")
    herramienta = db.relationship("Herramienta", backref="solicitudes")
    solicitante = db.relationship("Usuario")


class Notificacion(db.Model):
    __tablename__ = "notificaciones"
    __table_args__ = INNODB
    id = db.Column(db.Integer, primary_key=True)
    usuario_id = db.Column(db.Integer, db.ForeignKey("usuarios.id"), nullable=False)
    mensaje = db.Column(db.String(255), nullable=False)
    enlace = db.Column(db.String(255))
    leida = db.Column(db.Boolean, default=False)
    creado = db.Column(db.DateTime, default=datetime.now)


class Foto(db.Model):
    """Fotografías guardadas dentro de la base de datos (funciona en Vercel, PythonAnywhere y XAMPP)."""
    __tablename__ = "fotos_subidas"
    __table_args__ = INNODB
    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(255), unique=True, nullable=False, index=True)
    mime = db.Column(db.String(50), nullable=False)
    datos = db.Column(db.LargeBinary().with_variant(LONGBLOB(), "mysql"), nullable=False)
    creado = db.Column(db.DateTime, default=datetime.now)
