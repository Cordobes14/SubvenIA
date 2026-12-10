# ============================================================
# panel.py  -  SubvenIA
# Panel que resume y clasifica subvenciones públicas con un
# modelo de IA local (llama3.2). Pensado para que lo vean empresas.
# Se ejecuta con:  streamlit run panel.py
# ============================================================

# --- BLOQUE 1: librerías (todas ya instaladas) ---
import sqlite3
import html
import pandas as pd
import streamlit as st


# --- BLOQUE 2: configuración de la página (siempre lo primero) ---
st.set_page_config(page_title="SubvenIA", page_icon="✳️", layout="wide")


# --- BLOQUE 3: colores de cada sector (letra, fondo) ---
COLORES_SECTOR = {
    "Educación":      ("#1d4ed8", "#dbeafe"),
    "Medio ambiente": ("#15803d", "#dcfce7"),
    "Cultura":        ("#7e22ce", "#f3e8ff"),
    "Deporte":        ("#c2410c", "#ffedd5"),
    "Social":         ("#be185d", "#fce7f3"),
    "Empleo":         ("#0e7490", "#cffafe"),
    "Empresa":        ("#0b3c49", "#cfe6ea"),
    "Investigación":  ("#4338ca", "#e0e7ff"),
    "Agricultura":    ("#4d7c0f", "#ecfccb"),
    "Salud":          ("#b91c1c", "#fee2e2"),
    "Otros":          ("#57534e", "#eeeceb"),
}
NOMBRES_NIVEL = {"LOCAL": "Local", "AUTONOMICA": "Autonómica", "ESTADO": "Estatal", "OTROS": "Otros"}
COLORES_NIVEL = {"Local": "#ff5a3c", "Autonómica": "#f2a541", "Estatal": "#7fc8d3", "Otros": "#c9d4d6"}


# --- BLOQUE 4: el "diseño" (CSS). Aquí está el aspecto de toda la web ---
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;600;800&display=swap');
    html, body, [class*="css"], .stMarkdown, button, input {font-family:'Plus Jakarta Sans', sans-serif;}
    #MainMenu, footer {visibility:hidden;}                 /* oculta el menú y el pie de Streamlit */
    .block-container {padding-top:1.5rem; max-width:1240px;}

    /* Cabecera grande de color */
    .hero {background:#0b3c49; color:#fff; border-radius:22px; padding:34px 38px 30px; border:1px solid #145566;}
    .marca {font-weight:800; font-size:2.6rem; line-height:1; letter-spacing:-.01em;}
    .marca span {color:#ff5a3c;}
    .hero h1 {color:#fff; font-weight:800; font-size:2.6rem; line-height:1.08; margin:14px 0 8px; max-width:18em;}
    .hero p {color:#c9dde1; font-size:1.05rem; margin:0 0 26px; max-width:40em;}
    .kpis {display:grid; grid-template-columns:repeat(4,minmax(0,1fr)); gap:14px;}
    .kpi {background:rgba(255,255,255,.09); border-radius:14px; padding:14px 16px;}
    .kpi b {display:block; font-size:2.3rem; line-height:1.1; font-weight:800; color:#fff;}
    .kpi small {color:#c9dde1; font-size:.85rem;}

    /* Títulos de sección */
    .seccion {font-weight:800; font-size:1.35rem; margin:30px 0 12px; color:#ffffff;}

    /* Mosaico de sectores */
    .mosaico {display:grid; grid-template-columns:repeat(auto-fill,minmax(150px,1fr)); gap:10px;}
    .tesela {border-radius:14px; padding:14px 16px;}
    .tesela b {display:block; font-size:2rem; font-weight:800; line-height:1.1;}
    .tesela span {font-size:.9rem; font-weight:600;}

    /* Barras por administración */
    .fila {display:grid; grid-template-columns:7.5em minmax(0,1fr) 2.2em; gap:10px; align-items:center; margin:9px 0; font-size:.92rem;}
    .pista {height:14px; background:#12505f; border-radius:99px; overflow:hidden;}
    .barra {height:100%; border-radius:99px;}

    /* Tarjetas */
    div[data-testid="stVerticalBlockBorderWrapper"] {background:#0e4655; border-color:#1b6273 !important; border-radius:16px;}
    .etiqueta {display:inline-block; padding:3px 11px; border-radius:99px; font-size:.78rem; font-weight:700; margin:0 6px 4px 0;}
    .nueva {background:#ff5a3c; color:#fff;}
    .titulo-tarjeta {font-size:1.05rem; font-weight:700; line-height:1.35; margin:8px 0 6px; color:#ffffff;}
    .dato {color:#a9c3c8; font-size:.88rem; margin:0;}

    .pie {color:#a9c3c8; font-size:.82rem; border-top:1px solid #1b6273; margin-top:36px; padding-top:14px;}
    .pie a {color:#ffb3a3;}
    @media (max-width:800px) {.kpis {grid-template-columns:repeat(2,minmax(0,1fr));} .hero h1 {font-size:1.9rem;}}
    </style>
    """,
    unsafe_allow_html=True,
)


# --- BLOQUE 5: leer la base de datos (se guarda en caché 10 minutos) ---
@st.cache_data(ttl=600)
def cargar_datos():
    conexion = sqlite3.connect("subvenciones.db")
    tabla = pd.read_sql_query(
        "SELECT id, numero, descripcion, fecha, nivel1, organismo, resumen, sector "
        "FROM convocatorias ORDER BY fecha DESC",
        conexion,
    )
    conexion.close()
    tabla["sector"] = tabla["sector"].fillna("Otros")
    tabla["resumen"] = tabla["resumen"].fillna("")
    tabla["descripcion"] = tabla["descripcion"].fillna("")
    tabla["organismo"] = tabla["organismo"].fillna("No especificado")
    tabla["administracion"] = tabla["nivel1"].map(NOMBRES_NIVEL).fillna("Otros")
    return tabla


datos = cargar_datos()
e = html.escape  # nombre corto para "escapar" textos antes de meterlos en HTML


# --- BLOQUE 6: filtros en la barra lateral ---
st.sidebar.markdown("### Filtrar")
sectores = st.sidebar.multiselect("Sector", sorted(datos["sector"].unique()), placeholder="Todos los sectores")
administraciones = st.sidebar.multiselect(
    "Administración", sorted(datos["administracion"].unique()), placeholder="Todas las administraciones"
)
solo_nuevas = st.sidebar.toggle("Solo las del último día")
st.sidebar.caption("Si no eliges nada en un filtro, se muestran todas.")


# --- BLOQUE 7: cabecera grande con las cifras clave ---
ultima_fecha = datos["fecha"].max() if len(datos) else None


def cabecera(tabla):
    if len(tabla):
        ultima = pd.to_datetime(tabla["fecha"]).max().strftime("%d/%m/%Y")
    else:
        ultima = "—"
    st.markdown(
        f"""
        <div class="hero">
          <div class="marca">Subven<span>IA</span></div>
          <h1>Las ayudas públicas de hoy, resumidas para tu empresa.</h1>
          <p>Leemos cada día la Base de Datos Nacional de Subvenciones y una IA local resume y
             clasifica cada convocatoria por sector. Siempre con el enlace al texto oficial.</p>
          <div class="kpis">
            <div class="kpi"><b>{len(tabla)}</b><small>convocatorias</small></div>
            <div class="kpi"><b>{tabla["organismo"].nunique()}</b><small>organismos convocantes</small></div>
            <div class="kpi"><b>{tabla["sector"].nunique()}</b><small>sectores</small></div>
            <div class="kpi"><b>{ultima}</b><small>última publicación</small></div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


# --- BLOQUE 8: buscador y aplicar filtros ---
hueco_cabecera = st.empty()  # reservamos el sitio de arriba; lo llenamos cuando sepamos el resultado
busqueda = st.text_input("Buscar", placeholder="🔎  Busca por palabra: hostelería, I+D, discapacidad, feria…",
                         label_visibility="collapsed")

filtrado = datos.copy()
if sectores:
    filtrado = filtrado[filtrado["sector"].isin(sectores)]
if administraciones:
    filtrado = filtrado[filtrado["administracion"].isin(administraciones)]
if solo_nuevas and ultima_fecha:
    filtrado = filtrado[filtrado["fecha"] == ultima_fecha]
if busqueda:
    texto = filtrado["resumen"] + " " + filtrado["descripcion"] + " " + filtrado["organismo"]
    filtrado = filtrado[texto.str.contains(busqueda, case=False, regex=False, na=False)]

with hueco_cabecera.container():
    cabecera(filtrado)


# --- BLOQUE 9: mosaico de sectores y barras por administración ---
if len(filtrado):
    izq, der = st.columns([3, 2], gap="large")
    with izq:
        st.markdown('<div class="seccion">Qué se convoca, por sector</div>', unsafe_allow_html=True)
        teselas = ""
        for sector, n in filtrado["sector"].value_counts().items():
            letra, fondo = COLORES_SECTOR.get(sector, COLORES_SECTOR["Otros"])
            teselas += f'<div class="tesela" style="background:{fondo};color:{letra}"><b>{n}</b><span>{e(sector)}</span></div>'
        st.markdown(f'<div class="mosaico">{teselas}</div>', unsafe_allow_html=True)
    with der:
        st.markdown('<div class="seccion">Quién convoca</div>', unsafe_allow_html=True)
        conteo = filtrado["administracion"].value_counts()
        filas = ""
        for nivel, n in conteo.items():
            ancho = n / conteo.max() * 100
            color = COLORES_NIVEL.get(nivel, "#9aa6ad")
            filas += (f'<div class="fila"><span>{e(nivel)}</span><div class="pista">'
                      f'<div class="barra" style="width:{ancho:.0f}%;background:{color}"></div></div><b>{n}</b></div>')
        st.markdown(filas, unsafe_allow_html=True)


# --- BLOQUE 10: tarjetas de convocatorias en 2 columnas ---
st.markdown(f'<div class="seccion">Convocatorias ({len(filtrado)})</div>', unsafe_allow_html=True)
if len(filtrado) == 0:
    st.info("No hay convocatorias con esos filtros. Prueba a quitar alguno.")

columnas = st.columns(2, gap="medium")
for posicion, (_, fila) in enumerate(filtrado.iterrows()):
    with columnas[posicion % 2]:
        with st.container(border=True):
            letra, fondo = COLORES_SECTOR.get(fila["sector"], COLORES_SECTOR["Otros"])
            fecha = pd.to_datetime(fila["fecha"]).strftime("%d/%m/%Y")
            titulo = fila["resumen"] or fila["descripcion"]
            nueva = '<span class="etiqueta nueva">Nueva</span>' if fila["fecha"] == ultima_fecha else ""
            st.markdown(
                f'{nueva}<span class="etiqueta" style="color:{letra};background:{fondo}">{e(fila["sector"])}</span>'
                f'<span class="etiqueta" style="color:#0d1b1e;background:#dfeaec">{e(fila["administracion"])}</span>'
                f'<p class="titulo-tarjeta">{e(titulo)}</p>'
                f'<p class="dato">{e(fila["organismo"])}</p>'
                f'<p class="dato">Publicada el {fecha} · Nº BDNS {e(str(fila["numero"]))}</p>',
                unsafe_allow_html=True,
            )
            with st.expander("Ver texto oficial"):
                st.write(fila["descripcion"])
            st.link_button(
                "Ver convocatoria oficial ↗",
                f"https://www.infosubvenciones.es/bdnstrans/GE/es/convocatorias/{fila['numero']}",
                use_container_width=True,
            )


# --- BLOQUE 11: pie legal (obligatorio) ---
st.markdown(
    '<div class="pie"><b>Origen de los datos:</b> Base de Datos Nacional de Subvenciones (Ministerio de Hacienda), '
    '<a href="https://www.infosubvenciones.es" target="_blank">infosubvenciones.es</a>. '
    "Los resúmenes y sectores se generan automáticamente con IA (llama3.2, en local) y pueden contener errores: "
    "consulta siempre el texto oficial antes de solicitar una ayuda. Plazos e importes, solo en la fuente oficial. "
    "SubvenIA es un proyecto personal y no tiene relación con el Ministerio de Hacienda.</div>",
    unsafe_allow_html=True,
)
