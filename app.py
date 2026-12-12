import os
import pymysql
from flask import Flask, render_template, request, redirect, url_for

app = Flask(__name__)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CERT_PATH = os.path.join(BASE_DIR, "aiven-ca.pem")


def get_connection():
   """Crea y devuelve una conexion SSL a MySQL."""
   if not os.path.exists(CERT_PATH):
       raise FileNotFoundError(f"No se encontro el certificado SSL en: {CERT_PATH}")

   port_raw = os.environ.get("17059", "3306").strip()
   return pymysql.connect(
       host=os.environ.get("mysql-cc257b3-valeryperdomo48-c9c1.j.aivencloud.com", "").strip(),
       port=int(port_raw) if port_raw.isdigit() else 3306,
       user=os.environ.get("avnadmin", "").strip(),
       password=os.environ.get("AVNS_M9niLIWfXDr87GYq-p4", "").strip(),
       database=os.environ.get("defaultdb", "defaultdb").strip() or "defaultdb",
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
   except (FileNotFoundError, pymysql.MySQLError) as error:
       return f"<h2>Error de conexion o consulta MySQL</h2><p>{error}</p>", 500


@app.route("/guardar", methods=["POST"])
def guardar():
   """Guarda un nuevo registro en la base de datos."""
   nombre = request.form.get("nombre", "").strip()
   mensaje = request.form.get("mensaje", "").strip()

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
       except (FileNotFoundError, pymysql.MySQLError) as error:
           return f"<h2>Error al guardar en MySQL</h2><p>{error}</p>", 500

   return redirect(url_for("index"))


if __name__ == "__main__":
   app.run(debug=True)
