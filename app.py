import os
import pymysql
from flask import Flask, render_template, request, redirect, url_for

app = Flask(__name__)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CERT_PATH = os.path.join(BASE_DIR, "aiven-ca.pem")


def get_connection():
   """Crea y devuelve una conexion SSL a MySQL."""
   host = os.environ.get("MYSQL_HOST", "mysql-cc257b3-valeryperdomo48-c9c1.j.aivencloud.com").strip()
   user = os.environ.get("MYSQL_USER", "avnadmin").strip()
   password = os.environ.get("MYSQL_PASSWORD", "AVNS_M9niLIWfXDr87GYq-p4").strip()
   database = os.environ.get("MYSQL_DB", "defaultdb").strip() or "defaultdb"
   port_raw = os.environ.get("MYSQL_PORT", "17059").strip()

   if not all([host, user, password]):
       raise ValueError(
           "Faltan variables de entorno en Render: MYSQL_HOST, MYSQL_USER o MYSQL_PASSWORD."
       )

   if not os.path.exists(CERT_PATH):
       raise FileNotFoundError(
           f"No se encontro el certificado SSL en: {CERT_PATH}"
       )

   return pymysql.connect(
       host=host,
       port=int(port_raw) if port_raw.isdigit() else 3306,
       user=user,
       password=password,
       database=database,
       ssl={"ca": CERT_PATH},
       cursorclass=pymysql.cursors.DictCursor,
       charset="utf8mb4",
       connect_timeout=10,
   )


@app.route("/")
def index():
   """Muestra todos los registros guardados."""
   try:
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
   except Exception as error:
       return (
           f"<h2>Diagnostico de Error ({type(error).__name__})</h2>"
           f"<p>{error}</p>"
       ), 500


@app.route("/guardar", methods=["POST"])
def guardar():
   """Guarda un nuevo registro en la base de datos."""
   nombre = request.form.get("nombre", "").strip()[:100]
   mensaje = request.form.get("mensaje", "").strip()[:5000]

   if nombre and mensaje:
       try:
           conn = get_connection()
           try:
               with conn.cursor() as cursor:
                   sql = "INSERT INTO saludos (nombre, mensaje) VALUES (%s, %s)"
                   cursor.execute(sql, (nombre, mensaje))
               conn.commit()
           finally:
               conn.close()
       except Exception as error:
           return (
               f"<h2>Diagnostico de Error ({type(error).__name__})</h2>"
               f"<p>{error}</p>"
           ), 500

   return redirect(url_for("index"))


if __name__ == "__main__":
   app.run(debug=True)
