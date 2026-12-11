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

## Problemas comunes

- **Can't connect to MySQL server**: MySQL no está en verde en XAMPP.
- **Access denied for user 'root'**: pusiste clave a root; escríbela en `DB_PASSWORD` de `config.py`.
- **Puerto 3306 ocupado**: cambia el puerto en XAMPP (Config > my.ini) y en `DB_PORT` de `config.py`.
- **'python' no se reconoce**: reinstala Python marcando "Add to PATH", o usa `py` en lugar de `python`.
