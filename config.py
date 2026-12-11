"""
config.py - Configuración de MANOS VERDES
Aquí se define la conexión con MySQL de XAMPP.

XAMPP por defecto:
    servidor: localhost (127.0.0.1)
    puerto:   3306
    usuario:  root
    clave:    (vacía)
"""
import os

BASE_DIR = os.path.abspath(os.path.dirname(__file__))

# ---- Datos de conexión a MySQL (XAMPP) ----
DB_USER = os.getenv("DB_USER", "root")
DB_PASSWORD = os.getenv("DB_PASSWORD", "")          # en XAMPP root no tiene clave
DB_HOST = os.getenv("DB_HOST", "127.0.0.1")
DB_PORT = os.getenv("DB_PORT", "3306")
DB_NAME = os.getenv("DB_NAME", "manos_verdes")


class Config:
    SECRET_KEY = os.getenv("SECRET_KEY", "cambia-esta-clave-secreta-manos-verdes")

    # mysql+pymysql://usuario:clave@servidor:puerto/base_de_datos
    SQLALCHEMY_DATABASE_URI = os.getenv(
        "DATABASE_URL",
        f"mysql+pymysql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}?charset=utf8mb4",
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ENGINE_OPTIONS = {"pool_pre_ping": True, "pool_recycle": 280}

    # ---- Fotografías ----
    UPLOAD_FOLDER = os.path.join(BASE_DIR, "static", "uploads")
    MAX_CONTENT_LENGTH = 5 * 1024 * 1024          # 5 MB por archivo
    ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "gif", "webp"}

    # ---- Correo (opcional). Si EMAIL_ACTIVO es False, solo se usan avisos internos ----
    EMAIL_ACTIVO = os.getenv("EMAIL_ACTIVO", "false").lower() == "true"
    SMTP_SERVIDOR = os.getenv("SMTP_SERVIDOR", "smtp.gmail.com")
    SMTP_PUERTO = int(os.getenv("SMTP_PUERTO", "587"))
    SMTP_USUARIO = os.getenv("SMTP_USUARIO", "")
    SMTP_CLAVE = os.getenv("SMTP_CLAVE", "")
