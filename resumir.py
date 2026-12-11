import sqlite3
import requests

SECTORES = ["Educación", "Medio ambiente", "Cultura", "Deporte", "Social",
            "Empleo", "Empresa", "Investigación", "Agricultura", "Salud", "Otros"]

PROMPT_RESUMEN = """Resume en español, en una frase corta y clara, de qué trata esta subvención.
Usa SOLO datos que aparezcan en el texto. No inventes destinatarios, importes ni fechas.
Si el texto está en catalán, gallego, valenciano o euskera, tradúcelo.

Ejemplo:
Texto: SUBV. NOM. AYTO ELGASTOR - FERIA 2026
Organismo: DIPUTACIÓN PROV. DE CÁDIZ
Resumen: Ayuda directa de la Diputación de Cádiz al Ayuntamiento de Elgastor para su feria de 2026.

Ahora tú:
Texto: {texto}
Organismo: {organismo}
Resumen:"""

PROMPT_SECTOR = """Clasifica esta subvención en UNO de estos sectores: {lista}.
Responde solo con el nombre del sector, nada más.
Pistas: Social = discapacidad, mayores, inclusión, familias. Educación = colegios, alumnos, becas de estudio. Investigación = universidades, ciencia, I+D

Texto: {texto}"""

def preguntar_ia(prompt):
    r = requests.post("http://localhost:11434/api/generate", json={
        "model": "llama3.2",
        "prompt": prompt,
        "stream": False,
        "options": {"temperature": 0}
    })
    return r.json()["response"].strip()

conexion = sqlite3.connect("subvenciones.db")
for columna in ["resumen", "sector"]:
    try:
        conexion.execute(f"ALTER TABLE convocatorias ADD COLUMN {columna} TEXT")
    except sqlite3.OperationalError:
        pass

filas = conexion.execute(
    "SELECT id, descripcion, organismo FROM convocatorias WHERE resumen IS NULL LIMIT 300"
).fetchall()

for id_ayuda, descripcion, organismo in filas:
    resumen = preguntar_ia(PROMPT_RESUMEN.format(texto=descripcion, organismo=organismo))
    resumen = resumen.split("Resumen:")[-1].strip()
    sector = preguntar_ia(PROMPT_SECTOR.format(lista=", ".join(SECTORES), texto=descripcion))
    if sector not in SECTORES:
        sector = "Otros"
    conexion.execute("UPDATE convocatorias SET resumen = ?, sector = ? WHERE id = ?",
                     (resumen, sector, id_ayuda))
    conexion.commit()
    print("ORIGINAL:", descripcion)
    print("RESUMEN: ", resumen)
    print("SECTOR:  ", sector)
    print("-" * 50)

conexion.close()
