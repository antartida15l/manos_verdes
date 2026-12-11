# Manos Verdes – Sistema de Gestión y Participación Vecinal

Python (Flask) + MySQL de XAMPP, programado en VS Code.

## Pasos rápidos (Windows)

1. Instala **Python 3.11+** (marca "Add python.exe to PATH") y **XAMPP**.
2. Abre **XAMPP Control Panel** y pulsa **Start** en **Apache** y **MySQL** (deben quedar en verde).
3. Descomprime esta carpeta y ábrela en VS Code: `Archivo > Abrir carpeta…`.
4. Abre la terminal: menú `Terminal > Nueva terminal` (o `Ctrl + ñ` / ``Ctrl + ` ``).
5. En la terminal, ejecuta uno por uno:

```powershell
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python test_conexion.py
python seed.py
python app.py
```

6. Abre http://127.0.0.1:5000 en el navegador.

Si PowerShell bloquea `activate`, ejecuta una vez:
`Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` y responde `S`.

## Usuarios de prueba (contraseña 123456)

| Rol | Correo |
|---|---|
| Administrador municipal | admin@manosverdes.pe |
| Líder vecinal | lider@manosverdes.pe |
| Vecino | ana@correo.com, luis@correo.com, rosa@correo.com |

## Archivos

| Archivo | Qué hace |
|---|---|
| `config.py` | Conexión a MySQL de XAMPP (usuario `root`, sin clave, puerto 3306) |
| `models.py` | Tablas de la base de datos |
| `app.py` | Rutas: login, parques, jornadas, reportes, herramientas, estadísticas |
| `seed.py` | Crea las tablas y carga datos de prueba (borra lo anterior) |
| `test_conexion.py` | Prueba la conexión y crea la base `manos_verdes` |
| `database.sql` | Script SQL para importar en phpMyAdmin (opcional) |
| `templates/` | Pantallas HTML (Bootstrap 5) |
| `static/uploads/` | Fotografías subidas |
| `wsgi.py` | Punto de entrada para publicar en PythonAnywhere (usa SQLite) |
| `api/index.py`, `vercel.json` | Publicación en Vercel (base de datos Postgres en Neon) |

## Problemas comunes

- **Can't connect to MySQL server**: MySQL no está en verde en XAMPP.
- **Access denied for user 'root'**: pusiste clave a root; escríbela en `DB_PASSWORD` de `config.py`.
- **Puerto 3306 ocupado**: cambia el puerto en XAMPP (Config > my.ini) y en `DB_PORT` de `config.py`.
- **'python' no se reconoce**: reinstala Python marcando "Add to PATH", o usa `py` en lugar de `python`.

## Publicar en PythonAnywhere (link público gratis)

El link será `https://USUARIO.pythonanywhere.com`. Cambia `USUARIO` por tu usuario de PythonAnywhere.

**1. Consola Bash** (pestaña *Consoles* → *Bash*):

```bash
git clone https://github.com/fresitahappy/manos-verdes.git
cd manos-verdes
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
export DATABASE_URL=sqlite:////home/USUARIO/manos-verdes/manos_verdes.db
python seed.py
python3 --version
```

**2. Pestaña Web** → *Add a new web app* → *Manual configuration* → misma versión de Python.

- **Virtualenv:** `/home/USUARIO/manos-verdes/venv`
- **Static files:** URL `/static/` → Directory `/home/USUARIO/manos-verdes/static`
- **WSGI configuration file:** borra todo y pega:

```python
import sys
sys.path.insert(0, '/home/USUARIO/manos-verdes')
from wsgi import application
```

**3.** Pulsa **Reload** y abre `https://USUARIO.pythonanywhere.com`.
Para entrar: elige *Municipalidad* o *Vecino* y escribe un correo (por ejemplo `admin@manosverdes.pe` o `ana@correo.com`); no se pide contraseña.

**Actualizar la web** después de un `git push`: en la consola Bash de PythonAnywhere ejecuta
`cd ~/manos-verdes && git pull` y pulsa **Reload** en la pestaña Web.
Si sale *Something went wrong*, revisa el **Error log** en la pestaña Web.

## Publicar en Vercel (con GitHub)

1. Entra a **vercel.com** → *Sign up* → **Continue with GitHub** (cuenta `fresitahappy`).
2. **Add New… → Project** → elige el repositorio **manos-verdes** → *Import*.
   Framework Preset: **Other**. No cambies nada más y pulsa **Deploy**.
3. Crea la base de datos: en el proyecto entra a **Storage → Create Database → Neon (Postgres)** →
   plan gratis → *Create* → **Connect** al proyecto (marca Production, Preview y Development).
   Esto agrega solo la variable `DATABASE_URL`.
4. En **Settings → Environment Variables** agrega `SECRET_KEY` con cualquier texto largo.
5. **Deployments** → en el último, menú **⋯ → Redeploy**.

Tu link será `https://manos-verdes-XXXX.vercel.app` (aparece en *Domains*).
La primera visita crea las tablas y carga los datos de prueba solita.
Cada `git push` a GitHub vuelve a publicar la web automáticamente.

> Las fotos se guardan dentro de la base de datos (tabla `fotos_subidas`), por eso no se pierden.
> En Vercel cada foto debe pesar menos de 4.5 MB.
