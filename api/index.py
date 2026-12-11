"""
api/index.py - Punto de entrada para Vercel.
Vercel ejecuta este archivo como función de Python y le envía todas las visitas
(ver vercel.json). La base de datos se toma de DATABASE_URL / POSTGRES_URL (Neon).
"""
import os
import sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if RAIZ not in sys.path:
    sys.path.insert(0, RAIZ)

from app import app  # noqa: E402
from seed import iniciar_bd_si_vacia  # noqa: E402

# Crea las tablas y los datos de prueba la primera vez (no borra nada)
with app.app_context():
    iniciar_bd_si_vacia()
