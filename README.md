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

## Publicar en PythonAnywhere (recomendado, gratis)

Link final: `https://USUARIO.pythonanywhere.com` (cambia `USUARIO` por tu usuario).
Usa SQLite (archivo que no se borra) y guarda las fotos dentro de la base. No necesita MySQL.

1. Crea la cuenta en **pythonanywhere.com** → *Pricing & signup* → **Create a Beginner account**.
2. **Consoles → Bash** y ejecuta:
   ```bash
   git clone https://github.com/fresitahappy/manos-verdes.git manos-verdes
   python3.12 -m pip install --user flask flask-sqlalchemy flask-login
   ```
3. **Web → Add a new web app → Next → Manual configuration → Python 3.12 → Next.**
   (Si 3.12 no aparece, elige otra versión y usa ese mismo número en el paso 2: `python3.11 -m pip ...`.)
4. En la pestaña **Web**:
   - **Static files:** URL `/static/` → Directory `/home/USUARIO/manos-verdes/static`
   - **WSGI configuration file:** borra todo y pega:
     ```python
     import sys
     sys.path.insert(0, '/home/USUARIO/manos-verdes')
     from wsgi import application
     ```
5. Pulsa **Reload** y abre el link. La primera visita crea las tablas y los datos de prueba.
6. **Cada mes** entra a la pestaña Web y pulsa **"Run until 1 month from today"** (si no, la web se apaga).

**Actualizar** después de un `git push`: en Bash `cd ~/manos-verdes && git pull`, luego **Reload**.
La base (`manos_verdes.db`), la clave (`secret_key.txt`) y las fotos no se tocan.
Si sale *Something went wrong*: pestaña Web → **Error log**.

## Correr en tu PC sin XAMPP

Si MySQL no está encendido, el sistema usa SQLite automáticamente (archivo `manos_verdes.db`).
Para forzarlo aunque XAMPP esté encendido: `BD=sqlite python app.py` (Git Bash) o
`$env:BD="sqlite"; python app.py` (PowerShell).

## Publicar en Vercel (alternativa, requiere base Neon)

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
