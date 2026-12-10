import requests
import sqlite3

# 1. Descargar 50 ayudas de la API oficial
url = "https://www.infosubvenciones.es/bdnstrans/api/convocatorias/busqueda"
parametros = {"page": 0, "pageSize": 50, "vpd": "GE"}
datos = requests.get(url, params=parametros).json()
ayudas = datos["content"]

# 2. Abrir (o crear) la base de datos
conexion = sqlite3.connect("subvenciones.db")
conexion.execute("""
    CREATE TABLE IF NOT EXISTS convocatorias (
        id INTEGER PRIMARY KEY,
        numero TEXT,
        descripcion TEXT,
        fecha TEXT,
        nivel1 TEXT,
        organismo TEXT
    )
""")

# 3. Guardar cada ayuda, sin repetir
for a in ayudas:
    conexion.execute(
        "INSERT OR IGNORE INTO convocatorias VALUES (?, ?, ?, ?, ?, ?)",
        (a["id"], a["numeroConvocatoria"], a["descripcion"],
         a["fechaRecepcion"], a["nivel1"], a["nivel2"])
    )

conexion.commit()
total = conexion.execute("SELECT COUNT(*) FROM convocatorias").fetchone()[0]
print("Ayudas guardadas en total:", total)
conexion.close()