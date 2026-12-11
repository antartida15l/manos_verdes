"""
test_conexion.py - Prueba la conexión con MySQL de XAMPP.
Ejecutar:  python test_conexion.py
Antes: abre el XAMPP Control Panel y pulsa "Start" en MySQL.
"""
import pymysql

from config import DB_HOST, DB_NAME, DB_PASSWORD, DB_PORT, DB_USER

try:
    con = pymysql.connect(host=DB_HOST, port=int(DB_PORT), user=DB_USER,
                          password=DB_PASSWORD, charset="utf8mb4")
    with con.cursor() as cur:
        cur.execute("SELECT VERSION()")
        print("✔ Conectado a MySQL/MariaDB versión:", cur.fetchone()[0])
        cur.execute(f"CREATE DATABASE IF NOT EXISTS {DB_NAME} "
                    "CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci")
        print(f"✔ Base de datos '{DB_NAME}' lista (la verás en phpMyAdmin).")
        cur.execute(f"USE {DB_NAME}")
        cur.execute("SHOW TABLES")
        tablas = [t[0] for t in cur.fetchall()]
        print("  Tablas:", ", ".join(tablas) if tablas else "(aún ninguna: ejecuta python seed.py)")
    con.close()
except pymysql.err.OperationalError as e:
    print("✘ No se pudo conectar:", e)
    print("  Revisa: 1) MySQL está en verde en XAMPP  2) usuario/clave en config.py  3) puerto 3306")
