import time
import sqlite3
from datetime import date, timedelta
import requests

URL = "https://www.infosubvenciones.es/bdnstrans/api/convocatorias/busqueda"
DESDE = (date.today() - timedelta(days=2)).isoformat()

conexion = sqlite3.connect("subvenciones.db")
conexion.execute("""CREATE TABLE IF NOT EXISTS convocatorias (
    id INTEGER PRIMARY KEY, numero TEXT, descripcion TEXT,
    fecha TEXT, nivel1 TEXT, organismo TEXT)""")

antes = conexion.execute("SELECT COUNT(*) FROM convocatorias").fetchone()[0]

pagina = 0
seguir = True
while seguir and pagina < 20:
    parametros = {"page": pagina, "pageSize": 50, "vpd": "GE"}
    ayudas = requests.get(URL, params=parametros, timeout=30).json()["content"]
    if not ayudas:
        break
    for a in ayudas:
        if a["fechaRecepcion"] < DESDE:
            seguir = False
            continue
        conexion.execute(
            "INSERT OR IGNORE INTO convocatorias (id, numero, descripcion, fecha, nivel1, organismo) "
            "VALUES (?, ?, ?, ?, ?, ?)",
            (a["id"], a["numeroConvocatoria"], a["descripcion"],
             a["fechaRecepcion"], a["nivel1"], a["nivel2"]))
    conexion.commit()
    pagina += 1
    time.sleep(1)

total = conexion.execute("SELECT COUNT(*) FROM convocatorias").fetchone()[0]
print("Nuevas añadidas hoy:", total - antes)
print("Ayudas guardadas en total:", total)
conexion.close()
