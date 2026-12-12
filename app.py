import os
import pymysql
from flask import Flask, render_template, request, redirect, url_for

app = Flask(__name__)

# ------------------------------------------------------------
# Configuracion de la base de datos (lee variables de entorno)
# ------------------------------------------------------------
DB_CONFIG = {
    "host": os.environ.get("mysql-cc257b3-valeryperdomo48-c9c1.j.aivencloud.com"),
    "port": int(os.environ.get("17059", 3306)),
     "user": os.environ.get("avnadmin"),
    "password": os.environ.get("AVNS_M9niLIWfXDr87GYq-p4"),
    "database": os.environ.get("defaultdb"),
    "ssl": {"ca": "aiven-ca.pem"},
    "cursorclass": pymysql.cursors.DictCursor,
    "charset": "utf8mb4",
}

def get_connection():
    """Crea y devuelve una conexion a MySQL."""
    return pymysql.connect(**DB_CONFIG)

# ------------------------------------------------------------
# Rutas de la aplicacion
# ------------------------------------------------------------
@app.route("/")
def index():
    """Muestra todos los registros guardados."""
    conn = get_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute(
                "SELECT id, nombre, mensaje FROM saludos ORDER BY id DESC"
            )
            datos = cursor.fetchall()
    finally:
        conn.close()
    return render_template("index.html", datos=datos)

@app.route("/guardar", methods=["POST"])
def guardar():
    """Guarda un nuevo registro en la base de datos."""
    nombre = request.form.get("nombre", "").strip()
    mensaje = request.form.get("mensaje", "").strip()

    if nombre and mensaje:
        conn = get_connection()
        try:
            with conn.cursor() as cursor:
                sql = "INSERT INTO saludos (nombre, mensaje) VALUES (%s, %s)"
                cursor.execute(sql, (nombre, mensaje))
            conn.commit()
        finally:
            conn.close()

    return redirect(url_for("index"))

if __name__ == "__main__":
    app.run(debug=True)
