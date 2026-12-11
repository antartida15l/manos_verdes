"""
app.py - MANOS VERDES: Sistema de Gestión y Participación Vecinal
Ejecutar:  python app.py   ->  abrir http://127.0.0.1:5000
"""
import mimetypes
import os
import smtplib
import uuid
from datetime import date, datetime
from email.mime.text import MIMEText
from functools import wraps

from flask import (Flask, Response, abort, flash, redirect, render_template,
                   request, send_from_directory, url_for)
from flask_login import (LoginManager, current_user, login_required,
                         login_user, logout_user)
from sqlalchemy import false, func
from werkzeug.utils import secure_filename

from config import Config
from models import (ESTADOS_JORNADA, ESTADOS_PARQUE, ESTADOS_REPORTE,
                    ESTADOS_SOLICITUD, ROLES, TAREAS, TIPOS_REPORTE,
                    Foto, Herramienta, Inscripcion, Jornada, Notificacion, Parque,
                    Reporte, ResultadoJornada, SolicitudHerramienta, Usuario,
                    db)

app = Flask(__name__)
app.config.from_object(Config)
try:
    os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)
except OSError:  # en Vercel el disco es de solo lectura
    pass
db.init_app(app)

login_manager = LoginManager(app)
login_manager.login_view = "login"
login_manager.login_message = "Inicia sesión para continuar."
login_manager.login_message_category = "warning"


@login_manager.user_loader
def cargar_usuario(user_id):
    return db.session.get(Usuario, int(user_id))


# Diccionarios disponibles en todas las plantillas
@app.context_processor
def datos_globales():
    no_leidas = 0
    if current_user.is_authenticated:
        no_leidas = Notificacion.query.filter_by(usuario_id=current_user.id, leida=False).count()
    return dict(ROLES=ROLES, TAREAS=TAREAS, ESTADOS_PARQUE=ESTADOS_PARQUE,
                ESTADOS_REPORTE=ESTADOS_REPORTE, TIPOS_REPORTE=TIPOS_REPORTE,
                ESTADOS_JORNADA=ESTADOS_JORNADA, ESTADOS_SOLICITUD=ESTADOS_SOLICITUD,
                no_leidas=no_leidas, hoy=date.today())


# ------------------------------------------------------------------ utilidades
def rol_requerido(*roles):
    """Permite el acceso solo a los roles indicados."""
    def decorador(f):
        @wraps(f)
        @login_required
        def envoltura(*args, **kwargs):
            if current_user.rol not in roles:
                abort(403)
            return f(*args, **kwargs)
        return envoltura
    return decorador


def guardar_foto(archivo):
    """Guarda la foto en la base de datos y devuelve su nombre (se ve en /fotos/<nombre>)."""
    if not archivo or archivo.filename == "":
        return None
    ext = archivo.filename.rsplit(".", 1)[-1].lower() if "." in archivo.filename else ""
    if ext not in app.config["ALLOWED_EXTENSIONS"]:
        flash("Formato de imagen no permitido (usa jpg, png, gif o webp).", "danger")
        return None
    nombre = f"{uuid.uuid4().hex}_{secure_filename(archivo.filename)}"
    mime = archivo.mimetype or mimetypes.guess_type(nombre)[0] or "application/octet-stream"
    db.session.add(Foto(nombre=nombre, mime=mime, datos=archivo.read()))
    return nombre


@app.route("/fotos/<path:nombre>")
def ver_foto(nombre):
    """Muestra una foto guardada en la base de datos (o una antigua de static/uploads)."""
    f = Foto.query.filter_by(nombre=nombre).first()
    if f:
        return Response(f.datos, mimetype=f.mime, headers={"Cache-Control": "public, max-age=86400"})
    return send_from_directory(app.config["UPLOAD_FOLDER"], nombre)


def enviar_correo(destino, asunto, texto):
    """Correo opcional: solo se envía si EMAIL_ACTIVO=true en config."""
    if not app.config["EMAIL_ACTIVO"] or not destino:
        return
    try:
        msg = MIMEText(texto, "plain", "utf-8")
        msg["Subject"], msg["From"], msg["To"] = asunto, app.config["SMTP_USUARIO"], destino
        with smtplib.SMTP(app.config["SMTP_SERVIDOR"], app.config["SMTP_PUERTO"]) as s:
            s.starttls()
            s.login(app.config["SMTP_USUARIO"], app.config["SMTP_CLAVE"])
            s.send_message(msg)
    except Exception as e:  # el sistema sigue funcionando aunque falle el correo
        app.logger.warning(f"No se pudo enviar correo: {e}")


def notificar(usuarios, mensaje, enlace=None):
    """Crea un aviso interno para cada usuario (y correo si está activo)."""
    for u in usuarios:
        db.session.add(Notificacion(usuario_id=u.id, mensaje=mensaje, enlace=enlace))
        enviar_correo(u.email, "Manos Verdes", mensaje)


def parse_fecha(texto):
    return datetime.strptime(texto, "%Y-%m-%d").date()


def parse_hora(texto):
    return datetime.strptime(texto, "%H:%M").time()


def a_float(valor):
    try:
        return float(valor) if valor not in (None, "") else None
    except ValueError:
        return None


@app.errorhandler(403)
def prohibido(e):
    return render_template("error.html", codigo=403, mensaje="No tienes permiso para ver esta página."), 403


@app.errorhandler(404)
def no_encontrado(e):
    return render_template("error.html", codigo=404, mensaje="La página no existe."), 404


@app.errorhandler(413)
def muy_grande(e):
    return render_template("error.html", codigo=413, mensaje="La foto supera los 5 MB."), 413


# ------------------------------------------------------------------ autenticación
@app.route("/")
def inicio():
    if current_user.is_authenticated:
        return redirect(url_for("panel"))
    proximas = (Jornada.query.filter(Jornada.fecha >= date.today(), Jornada.estado == "programada")
                .order_by(Jornada.fecha).limit(3).all())
    return render_template("inicio.html", proximas=proximas)


@app.route("/registro", methods=["GET", "POST"])
def registro():
    if request.method == "POST":
        nombre = request.form.get("nombre", "").strip()
        email = request.form.get("email", "").strip().lower()
        telefono = request.form.get("telefono", "").strip()
        clave = request.form.get("clave", "")
        clave2 = request.form.get("clave2", "")
        errores = []
        if len(nombre) < 3:
            errores.append("El nombre debe tener al menos 3 caracteres.")
        if "@" not in email or "." not in email:
            errores.append("Ingresa un correo válido.")
        if len(clave) < 6:
            errores.append("La contraseña debe tener al menos 6 caracteres.")
        if clave != clave2:
            errores.append("Las contraseñas no coinciden.")
        if Usuario.query.filter_by(email=email).first():
            errores.append("Ese correo ya está registrado.")
        if errores:
            for e in errores:
                flash(e, "danger")
            return render_template("registro.html", form=request.form)
        u = Usuario(nombre=nombre, email=email, telefono=telefono, rol="vecino")
        u.set_password(clave)
        db.session.add(u)
        db.session.commit()
        flash("Cuenta creada. Ya puedes iniciar sesión.", "success")
        return redirect(url_for("login"))
    return render_template("registro.html", form={})


@app.route("/login", methods=["GET", "POST"])
def login():
    # Ingreso libre con correo (sin contraseña): se elige "Municipalidad" o "Vecino"
    if request.method == "POST":
        rol = request.form.get("rol")
        email = request.form.get("email", "").strip().lower()
        if rol not in ("admin", "vecino"):
            abort(400)
        if "@" not in email or "." not in email.split("@")[-1]:
            flash("Escribe un correo válido.", "danger")
            return render_template("login.html", email=email, rol=rol)
        u = Usuario.query.filter_by(email=email).first()
        if u and not u.activo:
            flash("Esa cuenta está desactivada.", "danger")
            return render_template("login.html", email=email, rol=rol)
        if not u:  # correo nuevo: se crea la cuenta con el rol elegido
            nombre = email.split("@")[0].replace(".", " ").replace("_", " ").title()
            u = Usuario(nombre=nombre, email=email, rol=rol)
            u.set_password(os.urandom(16).hex())
            db.session.add(u)
            db.session.commit()
        elif u.rol != rol:
            flash(f"Ese correo pertenece a una cuenta de {u.rol_nombre}; ingresaste con ese rol.", "info")
        login_user(u)
        flash(f"Bienvenido, {u.nombre}.", "success")
        return redirect(request.args.get("next") or url_for("panel"))
    return render_template("login.html")


@app.route("/logout")
@login_required
def logout():
    logout_user()
    flash("Sesión cerrada.", "info")
    return redirect(url_for("inicio"))


# ------------------------------------------------------------------ paneles por rol
@app.route("/panel")
@login_required
def panel():
    proximas = (Jornada.query.filter(Jornada.fecha >= date.today(), Jornada.estado == "programada")
                .order_by(Jornada.fecha, Jornada.hora_inicio).limit(5).all())
    if current_user.rol == "vecino":
        mis_insc = (Inscripcion.query.join(Jornada).filter(Inscripcion.usuario_id == current_user.id)
                    .order_by(Jornada.fecha.desc()).all())
        mis_rep = Reporte.query.filter_by(usuario_id=current_user.id).order_by(Reporte.creado.desc()).limit(5).all()
        # Parques que necesitan cuidado (primero los de estado "malo")
        cuidado = (Parque.query.filter(Parque.estado.in_(["malo", "regular"]))
                   .order_by(db.case((Parque.estado == "malo", 0), else_=1), Parque.nombre).all())
        puntos = [dict(id=p.id, nombre=p.nombre, lat=p.latitud, lng=p.longitud, estado=p.estado,
                       necesidades=p.necesidades or "", url=url_for("parque_detalle", id=p.id))
                  for p in cuidado if p.latitud is not None and p.longitud is not None]
        return render_template("panel_vecino.html", proximas=proximas, mis_insc=mis_insc, mis_rep=mis_rep,
                               cuidado=cuidado, puntos=puntos)
    if current_user.rol == "lider":
        mias = Jornada.query.filter_by(lider_id=current_user.id).order_by(Jornada.fecha.desc()).all()
        pendientes = Reporte.query.filter(Reporte.estado != "atendido").order_by(Reporte.creado.desc()).limit(5).all()
        return render_template("panel_lider.html", mias=mias, pendientes=pendientes)
    # admin
    return render_template("panel_admin.html", stats=calcular_estadisticas(),
                           pendientes=Reporte.query.filter_by(estado="pendiente").count(),
                           solicitudes=SolicitudHerramienta.query.filter_by(estado="pendiente").count())


# ------------------------------------------------------------------ parques
@app.route("/parques")
@login_required
def parques():
    lista = Parque.query.order_by(Parque.nombre).all()
    puntos = [dict(id=p.id, nombre=p.nombre, lat=p.latitud, lng=p.longitud,
                   estado=ESTADOS_PARQUE.get(p.estado), url=url_for("parque_detalle", id=p.id))
              for p in lista if p.latitud is not None and p.longitud is not None]
    return render_template("parques.html", parques=lista, puntos=puntos)


@app.route("/parques/<int:id>")
@login_required
def parque_detalle(id):
    p = db.get_or_404(Parque, id)
    jornadas = Jornada.query.filter_by(parque_id=id).order_by(Jornada.fecha.desc()).all()
    reportes = Reporte.query.filter_by(parque_id=id).order_by(Reporte.creado.desc()).all()
    return render_template("parque_detalle.html", p=p, jornadas=jornadas, reportes=reportes)


@app.route("/parques/nuevo", methods=["GET", "POST"])
@app.route("/parques/<int:id>/editar", methods=["GET", "POST"])
@rol_requerido("admin")
def parque_form(id=None):
    p = db.get_or_404(Parque, id) if id else Parque()
    if request.method == "POST":
        nombre = request.form.get("nombre", "").strip()
        if not nombre:
            flash("El nombre es obligatorio.", "danger")
            return render_template("parque_form.html", p=p)
        p.nombre = nombre
        p.direccion = request.form.get("direccion", "").strip()
        p.descripcion = request.form.get("descripcion", "").strip()
        p.necesidades = request.form.get("necesidades", "").strip()
        p.estado = request.form.get("estado", "regular")
        p.latitud = a_float(request.form.get("latitud"))
        p.longitud = a_float(request.form.get("longitud"))
        foto = guardar_foto(request.files.get("foto"))
        if foto:
            p.foto = foto
        if not id:
            db.session.add(p)
        db.session.commit()
        flash("Parque guardado.", "success")
        return redirect(url_for("parque_detalle", id=p.id))
    return render_template("parque_form.html", p=p)


@app.route("/parques/<int:id>/eliminar", methods=["POST"])
@rol_requerido("admin")
def parque_eliminar(id):
    p = db.get_or_404(Parque, id)
    if p.jornadas or p.reportes:
        flash("No se puede eliminar: el parque tiene jornadas o reportes registrados.", "warning")
        return redirect(url_for("parque_detalle", id=id))
    db.session.delete(p)
    db.session.commit()
    flash("Parque eliminado.", "info")
    return redirect(url_for("parques"))


# ------------------------------------------------------------------ jornadas Sábado Verde
@app.route("/jornadas")
@login_required
def jornadas():
    filtro = request.args.get("ver", "proximas")
    q = Jornada.query
    if filtro == "proximas":
        q = q.filter(Jornada.fecha >= date.today(), Jornada.estado == "programada").order_by(Jornada.fecha)
    else:
        q = q.order_by(Jornada.fecha.desc())
    lista = q.all()
    eventos = [dict(title=j.titulo, start=f"{j.fecha}T{j.hora_inicio.strftime('%H:%M')}",
                    url=url_for("jornada_detalle", id=j.id),
                    color="#2e7d32" if j.estado == "programada" else "#9e9e9e")
               for j in Jornada.query.all()]
    return render_template("jornadas.html", jornadas=lista, filtro=filtro, eventos=eventos)


@app.route("/jornadas/<int:id>")
@login_required
def jornada_detalle(id):
    j = db.get_or_404(Jornada, id)
    mi_insc = Inscripcion.query.filter_by(jornada_id=id, usuario_id=current_user.id).first()
    conteo = {t: sum(1 for i in j.inscripciones if i.tarea == t) for t in TAREAS}
    herramientas = Herramienta.query.order_by(Herramienta.nombre).all()
    puede_gestionar = current_user.rol == "admin" or j.lider_id == current_user.id
    return render_template("jornada_detalle.html", j=j, mi_insc=mi_insc, conteo=conteo,
                           herramientas=herramientas, puede_gestionar=puede_gestionar)


@app.route("/jornadas/nueva", methods=["GET", "POST"])
@app.route("/jornadas/<int:id>/editar", methods=["GET", "POST"])
@rol_requerido("lider", "admin")
def jornada_form(id=None):
    j = db.get_or_404(Jornada, id) if id else Jornada()
    if id and current_user.rol != "admin" and j.lider_id != current_user.id:
        abort(403)
    parques_lista = Parque.query.order_by(Parque.nombre).all()
    reportes_abiertos = Reporte.query.filter(Reporte.estado != "atendido").all()
    if request.method == "POST":
        try:
            fecha = parse_fecha(request.form["fecha"])
            h_ini = parse_hora(request.form["hora_inicio"])
            h_fin = parse_hora(request.form["hora_fin"])
            cupos = int(request.form.get("cupos", 0))
        except (KeyError, ValueError):
            flash("Revisa la fecha, las horas y los cupos.", "danger")
            return render_template("jornada_form.html", j=j, parques=parques_lista, reportes=reportes_abiertos)
        errores = []
        if not request.form.get("titulo", "").strip():
            errores.append("El título es obligatorio.")
        if not id and fecha < date.today():
            errores.append("La fecha no puede ser pasada.")
        if h_fin <= h_ini:
            errores.append("La hora de fin debe ser mayor que la de inicio.")
        if cupos < 1:
            errores.append("Los cupos deben ser al menos 1.")
        if id and cupos < len(j.inscripciones):
            errores.append(f"Ya hay {len(j.inscripciones)} inscritos; no puedes poner menos cupos.")
        if errores:
            for e in errores:
                flash(e, "danger")
            return render_template("jornada_form.html", j=j, parques=parques_lista, reportes=reportes_abiertos)

        cambio_horario = bool(id) and (j.fecha != fecha or j.hora_inicio != h_ini or j.hora_fin != h_fin)
        j.titulo = request.form["titulo"].strip()
        j.descripcion = request.form.get("descripcion", "").strip()
        j.parque_id = int(request.form["parque_id"])
        rep = request.form.get("reporte_id")
        j.reporte_id = int(rep) if rep else None
        j.fecha, j.hora_inicio, j.hora_fin, j.cupos = fecha, h_ini, h_fin, cupos
        if not id:
            j.lider_id = current_user.id
            db.session.add(j)
            db.session.flush()
            vecinos = Usuario.query.filter(Usuario.rol == "vecino", Usuario.activo.is_(True)).all()
            notificar(vecinos, f"Nueva jornada Sábado Verde: {j.titulo} el {j.fecha:%d/%m/%Y}",
                      url_for("jornada_detalle", id=j.id))
            if j.reporte and j.reporte.estado == "pendiente":
                j.reporte.estado = "en_revision"
                notificar([j.reporte.usuario], f"Tu reporte #{j.reporte.id} está en revisión: se programó una jornada.",
                          url_for("reporte_detalle", id=j.reporte.id))
        elif cambio_horario:
            notificar([i.usuario for i in j.inscripciones],
                      f"Cambio de horario en '{j.titulo}': {j.fecha:%d/%m/%Y} {j.hora_inicio:%H:%M}-{j.hora_fin:%H:%M}",
                      url_for("jornada_detalle", id=j.id))
        db.session.commit()
        flash("Jornada guardada.", "success")
        return redirect(url_for("jornada_detalle", id=j.id))
    return render_template("jornada_form.html", j=j, parques=parques_lista, reportes=reportes_abiertos)


@app.route("/jornadas/<int:id>/cancelar", methods=["POST"])
@rol_requerido("lider", "admin")
def jornada_cancelar(id):
    j = db.get_or_404(Jornada, id)
    if current_user.rol != "admin" and j.lider_id != current_user.id:
        abort(403)
    j.estado = "cancelada"
    notificar([i.usuario for i in j.inscripciones], f"La jornada '{j.titulo}' fue cancelada.",
              url_for("jornada_detalle", id=j.id))
    db.session.commit()
    flash("Jornada cancelada y vecinos avisados.", "info")
    return redirect(url_for("jornada_detalle", id=id))


@app.route("/jornadas/<int:id>/inscribirse", methods=["POST"])
@login_required
def jornada_inscribirse(id):
    j = db.get_or_404(Jornada, id)
    tarea = request.form.get("tarea")
    if j.estado != "programada" or j.fecha < date.today():
        flash("Esta jornada ya no acepta inscripciones.", "warning")
    elif tarea not in TAREAS:
        flash("Elige una tarea válida.", "danger")
    elif Inscripcion.query.filter_by(jornada_id=id, usuario_id=current_user.id).first():
        flash("Ya estás inscrito en esta jornada.", "info")
    elif j.cupos_disponibles <= 0:
        flash("No quedan cupos disponibles.", "warning")
    else:
        db.session.add(Inscripcion(jornada_id=id, usuario_id=current_user.id, tarea=tarea))
        notificar([current_user], f"Inscripción confirmada: {j.titulo} ({TAREAS[tarea]}) el {j.fecha:%d/%m/%Y}.",
                  url_for("jornada_detalle", id=id))
        db.session.commit()
        flash("¡Te inscribiste correctamente!", "success")
    return redirect(url_for("jornada_detalle", id=id))


@app.route("/jornadas/<int:id>/retirarse", methods=["POST"])
@login_required
def jornada_retirarse(id):
    insc = Inscripcion.query.filter_by(jornada_id=id, usuario_id=current_user.id).first_or_404()
    if insc.jornada.estado != "programada":
        flash("No puedes retirarte de una jornada cerrada.", "warning")
    else:
        db.session.delete(insc)
        db.session.commit()
        flash("Te retiraste de la jornada.", "info")
    return redirect(url_for("jornada_detalle", id=id))


@app.route("/inscripciones/<int:id>/tarea", methods=["POST"])
@rol_requerido("lider", "admin")
def inscripcion_tarea(id):
    """El líder asigna o cambia la tarea de un vecino y marca asistencia."""
    insc = db.get_or_404(Inscripcion, id)
    j = insc.jornada
    if current_user.rol != "admin" and j.lider_id != current_user.id:
        abort(403)
    tarea = request.form.get("tarea")
    if tarea in TAREAS and tarea != insc.tarea:
        insc.tarea = tarea
        notificar([insc.usuario], f"Te asignaron la tarea {TAREAS[tarea]} en '{j.titulo}'.",
                  url_for("jornada_detalle", id=j.id))
    insc.asistio = bool(request.form.get("asistio"))
    insc.completada = bool(request.form.get("completada"))
    db.session.commit()
    flash(f"Actualizado: {insc.usuario.nombre}.", "success")
    return redirect(url_for("jornada_detalle", id=j.id))


@app.route("/jornadas/<int:id>/resultado", methods=["GET", "POST"])
@rol_requerido("lider", "admin")
def jornada_resultado(id):
    j = db.get_or_404(Jornada, id)
    if current_user.rol != "admin" and j.lider_id != current_user.id:
        abort(403)
    if request.method == "POST":
        resumen = request.form.get("resumen", "").strip()
        if not resumen:
            flash("Describe las tareas realizadas.", "danger")
            return render_template("jornada_resultado.html", j=j)
        r = j.resultado or ResultadoJornada(jornada_id=j.id)
        r.resumen = resumen
        r.nuevo_estado_parque = request.form.get("estado_parque", j.parque.estado)
        antes = guardar_foto(request.files.get("foto_antes"))
        despues = guardar_foto(request.files.get("foto_despues"))
        if antes:
            r.foto_antes = antes
        if despues:
            r.foto_despues = despues
        db.session.add(r)
        # Cierra la jornada y actualiza parque, tareas y reporte vinculado
        j.estado = "realizada"
        j.parque.estado = r.nuevo_estado_parque
        for i in j.inscripciones:
            if i.asistio:
                i.completada = True
        if j.reporte and j.reporte.estado != "atendido":
            j.reporte.estado = "atendido"
            j.reporte.respuesta = f"Atendido en la jornada '{j.titulo}' del {j.fecha:%d/%m/%Y}."
            notificar([j.reporte.usuario], f"Tu reporte #{j.reporte.id} fue atendido.",
                      url_for("reporte_detalle", id=j.reporte.id))
        notificar([i.usuario for i in j.inscripciones], f"¡Gracias por participar en '{j.titulo}'! Ya están los resultados.",
                  url_for("jornada_detalle", id=j.id))
        db.session.commit()
        flash("Resultados registrados. Se actualizó el estado del parque.", "success")
        return redirect(url_for("jornada_detalle", id=j.id))
    return render_template("jornada_resultado.html", j=j)


# ------------------------------------------------------------------ reportes ciudadanos
@app.route("/reportes")
@login_required
def reportes():
    estado = request.args.get("estado", "")
    q = Reporte.query
    if current_user.rol == "vecino":
        q = q.filter_by(usuario_id=current_user.id)
    if estado in ESTADOS_REPORTE:
        q = q.filter_by(estado=estado)
    return render_template("reportes.html", reportes=q.order_by(Reporte.creado.desc()).all(), estado=estado)


@app.route("/reportes/nuevo", methods=["GET", "POST"])
@login_required
def reporte_nuevo():
    parques_lista = Parque.query.order_by(Parque.nombre).all()
    if request.method == "POST":
        tipo = request.form.get("tipo")
        descripcion = request.form.get("descripcion", "").strip()
        parque_id = request.form.get("parque_id", type=int)
        if tipo not in TIPOS_REPORTE or not parque_id or len(descripcion) < 10:
            flash("Elige el parque y el tipo, y describe el problema (mínimo 10 caracteres).", "danger")
            return render_template("reporte_form.html", parques=parques_lista, form=request.form)
        r = Reporte(usuario_id=current_user.id, parque_id=parque_id, tipo=tipo, descripcion=descripcion,
                    latitud=a_float(request.form.get("latitud")), longitud=a_float(request.form.get("longitud")),
                    foto=guardar_foto(request.files.get("foto")))
        db.session.add(r)
        db.session.flush()
        responsables = Usuario.query.filter(Usuario.rol.in_(["lider", "admin"])).all()
        notificar(responsables, f"Nuevo reporte: {TIPOS_REPORTE[tipo]} en {db.session.get(Parque, parque_id).nombre}",
                  url_for("reporte_detalle", id=r.id))
        db.session.commit()
        flash("Reporte enviado. Te avisaremos cuando cambie su estado.", "success")
        return redirect(url_for("reporte_detalle", id=r.id))
    return render_template("reporte_form.html", parques=parques_lista,
                           form={"parque_id": request.args.get("parque", "")})


@app.route("/reportes/<int:id>", methods=["GET", "POST"])
@login_required
def reporte_detalle(id):
    r = db.get_or_404(Reporte, id)
    if current_user.rol == "vecino" and r.usuario_id != current_user.id:
        abort(403)
    if request.method == "POST":
        if current_user.rol not in ("lider", "admin"):
            abort(403)
        nuevo = request.form.get("estado")
        if nuevo in ESTADOS_REPORTE:
            r.estado = nuevo
            r.respuesta = request.form.get("respuesta", "").strip() or r.respuesta
            notificar([r.usuario], f"Tu reporte #{r.id} cambió a: {ESTADOS_REPORTE[nuevo]}.",
                      url_for("reporte_detalle", id=r.id))
            db.session.commit()
            flash("Estado del reporte actualizado.", "success")
        return redirect(url_for("reporte_detalle", id=id))
    return render_template("reporte_detalle.html", r=r)


# ------------------------------------------------------------------ herramientas e insumos
@app.route("/herramientas", methods=["GET", "POST"])
@login_required
def herramientas():
    if request.method == "POST":
        if current_user.rol != "admin":
            abort(403)
        nombre = request.form.get("nombre", "").strip()
        cantidad = request.form.get("cantidad", type=int)
        if not nombre or cantidad is None or cantidad < 0:
            flash("Nombre y cantidad (0 o más) son obligatorios.", "danger")
        else:
            hid = request.form.get("id", type=int)
            h = db.session.get(Herramienta, hid) if hid else Herramienta()
            h.nombre, h.cantidad = nombre, cantidad
            h.tipo = request.form.get("tipo", "herramienta")
            h.descripcion = request.form.get("descripcion", "").strip()
            if not hid:
                db.session.add(h)
            db.session.commit()
            flash("Inventario actualizado.", "success")
        return redirect(url_for("herramientas"))
    lista = Herramienta.query.order_by(Herramienta.tipo, Herramienta.nombre).all()
    q = SolicitudHerramienta.query
    if current_user.rol == "lider":
        q = q.filter_by(solicitante_id=current_user.id)
    elif current_user.rol == "vecino":
        q = q.filter(false())
    return render_template("herramientas.html", herramientas=lista,
                           solicitudes=q.order_by(SolicitudHerramienta.creado.desc()).all())


@app.route("/jornadas/<int:id>/solicitar", methods=["POST"])
@rol_requerido("lider", "admin")
def solicitar_herramienta(id):
    j = db.get_or_404(Jornada, id)
    h = db.session.get(Herramienta, request.form.get("herramienta_id", type=int))
    cantidad = request.form.get("cantidad", type=int) or 0
    if not h or cantidad < 1:
        flash("Elige una herramienta y una cantidad válida.", "danger")
    else:
        db.session.add(SolicitudHerramienta(jornada_id=j.id, herramienta_id=h.id,
                                            solicitante_id=current_user.id, cantidad=cantidad))
        notificar(Usuario.query.filter_by(rol="admin").all(),
                  f"Solicitud de {cantidad} x {h.nombre} para '{j.titulo}'.", url_for("herramientas"))
        db.session.commit()
        flash("Solicitud enviada a la municipalidad.", "success")
    return redirect(url_for("jornada_detalle", id=id))


@app.route("/solicitudes/<int:id>/<accion>", methods=["POST"])
@rol_requerido("admin")
def solicitud_responder(id, accion):
    s = db.get_or_404(SolicitudHerramienta, id)
    if s.estado != "pendiente" or accion not in ("aprobar", "rechazar"):
        abort(400)
    if accion == "aprobar":
        if s.herramienta.cantidad < s.cantidad:
            flash("No hay stock suficiente para aprobar.", "warning")
            return redirect(url_for("herramientas"))
        s.herramienta.cantidad -= s.cantidad
        s.estado = "aprobada"
    else:
        s.estado = "rechazada"
    notificar([s.solicitante], f"Tu solicitud de {s.herramienta.nombre} fue {ESTADOS_SOLICITUD[s.estado].lower()}.",
              url_for("herramientas"))
    db.session.commit()
    flash("Solicitud respondida.", "success")
    return redirect(url_for("herramientas"))


# ------------------------------------------------------------------ estadísticas
def calcular_estadisticas():
    return dict(
        jornadas_realizadas=Jornada.query.filter_by(estado="realizada").count(),
        jornadas_programadas=Jornada.query.filter_by(estado="programada").count(),
        vecinos_participantes=db.session.query(func.count(func.distinct(Inscripcion.usuario_id)))
        .filter(Inscripcion.asistio.is_(True)).scalar() or 0,
        tareas_completadas=Inscripcion.query.filter_by(completada=True).count(),
        reportes_pendientes=Reporte.query.filter(Reporte.estado != "atendido").count(),
        reportes_atendidos=Reporte.query.filter_by(estado="atendido").count(),
        parques_atendidos=db.session.query(func.count(func.distinct(Jornada.parque_id)))
        .filter(Jornada.estado == "realizada").scalar() or 0,
        total_parques=Parque.query.count(),
        total_vecinos=Usuario.query.filter_by(rol="vecino").count(),
    )


@app.route("/estadisticas")
@login_required
def estadisticas():
    s = calcular_estadisticas()
    por_tarea = dict(db.session.query(Inscripcion.tarea, func.count(Inscripcion.id))
                     .filter(Inscripcion.completada.is_(True)).group_by(Inscripcion.tarea).all())
    por_estado = dict(db.session.query(Reporte.estado, func.count(Reporte.id)).group_by(Reporte.estado).all())
    ranking = (db.session.query(Usuario.nombre, func.count(Inscripcion.id).label("n"))
               .join(Inscripcion, Inscripcion.usuario_id == Usuario.id).filter(Inscripcion.asistio.is_(True))
               .group_by(Usuario.id, Usuario.nombre).order_by(func.count(Inscripcion.id).desc()).limit(5).all())
    parques_lista = Parque.query.order_by(Parque.nombre).all()
    return render_template("estadisticas.html", s=s, por_tarea=por_tarea, por_estado=por_estado,
                           ranking=ranking, parques=parques_lista)


# ------------------------------------------------------------------ notificaciones y usuarios
@app.route("/notificaciones")
@login_required
def notificaciones():
    lista = (Notificacion.query.filter_by(usuario_id=current_user.id)
             .order_by(Notificacion.creado.desc()).limit(50).all())
    html = render_template("notificaciones.html", notificaciones=lista)
    Notificacion.query.filter_by(usuario_id=current_user.id, leida=False).update({"leida": True})
    db.session.commit()
    return html


@app.route("/usuarios", methods=["GET", "POST"])
@rol_requerido("admin")
def usuarios():
    if request.method == "POST":
        u = db.get_or_404(Usuario, request.form.get("id", type=int))
        rol = request.form.get("rol")
        if u.id == current_user.id:
            flash("No puedes cambiar tu propio rol.", "warning")
        elif rol in ROLES:
            u.rol = rol
            u.activo = bool(request.form.get("activo"))
            db.session.commit()
            flash(f"Usuario {u.nombre} actualizado.", "success")
        return redirect(url_for("usuarios"))
    return render_template("usuarios.html", usuarios=Usuario.query.order_by(Usuario.rol, Usuario.nombre).all())


if __name__ == "__main__":
    with app.app_context():
        db.create_all()     # crea las tablas si no existen
    app.run(debug=True)
