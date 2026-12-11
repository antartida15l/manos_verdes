"""
wsgi.py - Punto de entrada para publicar Manos Verdes en PythonAnywhere.

En PythonAnywhere el archivo WSGI (/var/www/USUARIO_pythonanywhere_com_wsgi.py)
solo necesita estas 3 líneas (cambia USUARIO por tu usuario):

    import sys
    sys.path.insert(0, '/home/USUARIO/manos-verdes')
    from wsgi import application

Si no se define DATABASE_URL, se usa una base SQLite (manos_verdes.db)
dentro de esta misma carpeta, así no hace falta MySQL.
"""
import os
import sys

CARPETA = os.path.dirname(os.path.abspath(__file__))
if CARPETA not in sys.path:
    sys.path.insert(0, CARPETA)

os.environ.setdefault("DATABASE_URL", "sqlite:///" + os.path.join(CARPETA, "manos_verdes.db"))
os.environ.setdefault("SECRET_KEY", "manos-verdes-sabado-verde-2026-clave")

from app import app as application  # noqa: E402
from seed import iniciar_bd_si_vacia  # noqa: E402

# Crea las tablas y los datos de prueba si la base está vacía (no borra datos existentes)
with application.app_context():
    iniciar_bd_si_vacia()
