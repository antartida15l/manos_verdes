"""
seed.py - Crea las tablas y carga datos de prueba.
Ejecutar:  python seed.py      (OJO: borra y vuelve a crear todas las tablas)

Usuarios de prueba (se entra solo con el correo)
    admin@manosverdes.pe   -> Administrador municipal
    lider@manosverdes.pe   -> Líder vecinal
    ana@correo.com         -> Vecino
    luis@correo.com        -> Vecino
    rosa@correo.com        -> Vecino
"""
from datetime import date, time, timedelta

from app import app
from models import (Herramienta, Inscripcion, Jornada, Notificacion, Parque,
                    Reporte, ResultadoJornada, SolicitudHerramienta, Usuario,
                    db)


def proximo_sabado(desde, semanas=0):
    dias = (5 - desde.weekday()) % 7 or 7
    return desde + timedelta(days=dias + 7 * semanas)


def cargar_datos_prueba():
    """Inserta los datos de prueba (las tablas ya deben existir). Usar dentro de app.app_context()."""
    def usuario(nombre, email, rol, tel=""):
        u = Usuario(nombre=nombre, email=email, rol=rol, telefono=tel)
        u.set_password("123456")
        db.session.add(u)
        return u

    admin = usuario("Municipalidad de Arequipa", "admin@manosverdes.pe", "admin", "951000001")
    lider = usuario("Carmen Quispe", "lider@manosverdes.pe", "lider", "951000002")
    ana = usuario("Ana Mamani", "ana@correo.com", "vecino", "951000003")
    luis = usuario("Luis Condori", "luis@correo.com", "vecino", "951000004")
    rosa = usuario("Rosa Apaza", "rosa@correo.com", "vecino", "951000005")

    p1 = Parque(nombre="Parque Selva Alegre", direccion="Av. Selva Alegre, Cercado de Arequipa",
                latitud=-16.3877, longitud=-71.5302,
                descripcion="El parque más grande de la ciudad, con lagunas, juegos y áreas verdes junto al río Chili.",
                estado="regular", necesidades="Riego de jardines y poda de arbustos.")
    p2 = Parque(nombre="Mirador de Yanahuara", direccion="Plaza de Yanahuara, Yanahuara",
                latitud=-16.3876, longitud=-71.5419,
                descripcion="Plaza con arcos de sillar y vista al volcán Misti.", estado="malo",
                necesidades="Limpieza de basura y plantación de molles.")
    p3 = Parque(nombre="Plaza de Armas de Arequipa", direccion="Cercado de Arequipa",
                latitud=-16.3989, longitud=-71.5369,
                descripcion="Plaza principal con palmeras, jardines y la pileta del Tuturutu.", estado="bueno",
                necesidades="Mantenimiento general.")
    p4 = Parque(nombre="Mirador de Carmen Alto", direccion="Carmen Alto, Cayma",
                latitud=-16.3705, longitud=-71.5443,
                descripcion="Mirador con vista a la campiña y andenes de cultivo.", estado="regular",
                necesidades="Riego de andenes y retiro de maleza.")
    p5 = Parque(nombre="Parque Lambramani", direccion="Av. Lambramani, José Luis Bustamante y Rivero",
                latitud=-16.4206, longitud=-71.5195,
                descripcion="Parque vecinal con losa deportiva y zona de juegos.", estado="malo",
                necesidades="Recojo de desmonte y plantación de árboles.")
    db.session.add_all([p1, p2, p3, p4, p5])
    db.session.flush()

    r1 = Reporte(usuario_id=ana.id, parque_id=p2.id, tipo="basura", estado="en_revision",
                 descripcion="Hay bolsas de basura acumuladas junto a los arcos de sillar del mirador.")
    r2 = Reporte(usuario_id=luis.id, parque_id=p1.id, tipo="riego", estado="pendiente",
                 descripcion="Los jardines del lado norte están secos desde hace dos semanas.")
    r3 = Reporte(usuario_id=rosa.id, parque_id=p3.id, tipo="poda", estado="atendido",
                 descripcion="Los arbustos tapan el paso de la vereda.",
                 respuesta="Atendido en la jornada de poda.")
    db.session.add_all([r1, r2, r3])
    db.session.flush()

    hoy = date.today()
    j_pasada = Jornada(parque_id=p3.id, lider_id=lider.id, reporte_id=r3.id, titulo="Poda en la Plaza de Armas",
                       descripcion="Poda de arbustos y limpieza de veredas.", fecha=hoy - timedelta(days=7),
                       hora_inicio=time(9), hora_fin=time(10), cupos=10, estado="realizada")
    j1 = Jornada(parque_id=p2.id, lider_id=lider.id, reporte_id=r1.id, titulo="Sábado Verde: limpieza del mirador",
                 descripcion="Recojo de basura y plantación de molles.", fecha=proximo_sabado(hoy),
                 hora_inicio=time(9), hora_fin=time(10), cupos=15)
    j2 = Jornada(parque_id=p1.id, lider_id=lider.id, titulo="Sábado Verde: riego en Selva Alegre",
                 descripcion="Riego de jardines y poda ligera.", fecha=proximo_sabado(hoy, 1),
                 hora_inicio=time(8), hora_fin=time(9), cupos=10)
    db.session.add_all([j_pasada, j1, j2])
    db.session.flush()

    db.session.add_all([
        Inscripcion(jornada_id=j_pasada.id, usuario_id=ana.id, tarea="poda", asistio=True, completada=True),
        Inscripcion(jornada_id=j_pasada.id, usuario_id=rosa.id, tarea="limpieza", asistio=True, completada=True),
        Inscripcion(jornada_id=j_pasada.id, usuario_id=luis.id, tarea="riego", asistio=False),
        Inscripcion(jornada_id=j1.id, usuario_id=ana.id, tarea="limpieza"),
        Inscripcion(jornada_id=j1.id, usuario_id=luis.id, tarea="plantacion"),
        ResultadoJornada(jornada_id=j_pasada.id, nuevo_estado_parque="bueno",
                         resumen="Se podaron 12 arbustos y se limpiaron 200 m de vereda."),
    ])

    h1 = Herramienta(nombre="Rastrillo", tipo="herramienta", cantidad=10)
    h2 = Herramienta(nombre="Tijera de podar", tipo="herramienta", cantidad=6)
    h3 = Herramienta(nombre="Manguera 20 m", tipo="herramienta", cantidad=4)
    h4 = Herramienta(nombre="Bolsas de basura (paquete)", tipo="insumo", cantidad=30)
    h5 = Herramienta(nombre="Plantones de molle", tipo="insumo", cantidad=25)
    db.session.add_all([h1, h2, h3, h4, h5])
    db.session.flush()
    db.session.add(SolicitudHerramienta(jornada_id=j1.id, herramienta_id=h4.id,
                                        solicitante_id=lider.id, cantidad=5))

    for u in (ana, luis, rosa):
        db.session.add(Notificacion(usuario_id=u.id, mensaje=f"Nueva jornada Sábado Verde: {j1.titulo}",
                                    enlace=f"/jornadas/{j1.id}"))
    db.session.commit()


def iniciar_bd_si_vacia():
    """Crea las tablas que falten y, si no hay usuarios, carga los datos de prueba. No borra nada."""
    db.create_all()
    if Usuario.query.count() == 0:
        cargar_datos_prueba()


if __name__ == "__main__":
    with app.app_context():
        db.drop_all()
        db.create_all()
        cargar_datos_prueba()
    print("✔ Tablas creadas y datos de prueba cargados.")
    print("  Entra eligiendo Municipalidad (admin@manosverdes.pe) o Vecino (ana@correo.com).")
