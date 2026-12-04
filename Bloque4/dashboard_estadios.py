from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

CARPETA = Path(__file__).parent

st.set_page_config(page_title="Estadios Mundial 2026", layout="wide")
st.title("Estadios del Mundial 2026")

# Datos de partida: partidos (Bloque 1) y coordenadas de los estadios (apartado 6)
partidos = pd.read_excel(CARPETA.parent / "Bloque1" / "partidosWC26.xlsx")
coords = pd.read_excel(CARPETA / "estadios_coordenadas.xlsx")

# Limpio el espacio sobrante de la ronda y calculo los goles de cada partido
partidos["ronda"] = partidos["ronda"].astype(str).str.strip()
partidos["goles"] = partidos["marcador_local"] + partidos["marcador_visitante"]

# Selector de ronda en la barra lateral
orden_rondas = ["Group Stage", "Round of 32", "Round of 16", "Quarter-finals",
                "Semi-finals", "Third-place match", "Final"]
rondas = [r for r in orden_rondas if r in partidos["ronda"].unique()]
ronda = st.sidebar.selectbox("Ronda", ["Todas"] + rondas)

if ronda != "Todas":
    partidos = partidos[partidos["ronda"] == ronda]

# Partidos y goles por estadio, solo de la ronda elegida
resumen = (partidos.groupby("estadio")
           .agg(num_partidos=("goles", "count"), goles=("goles", "sum"))
           .reset_index())
resumen = resumen.merge(coords[["estadio", "ciudad_partido", "lat", "lon"]],
                        on="estadio", how="left")

col1, col2 = st.columns(2)
col1.metric("Partidos", int(resumen["num_partidos"].sum()))
col2.metric("Goles", int(resumen["goles"].sum()))

# Mapa: el tamaño de la burbuja es el número de partidos y el color los goles
fig = px.scatter_map(resumen, lat="lat", lon="lon",
                     size="num_partidos", color="goles",
                     hover_name="estadio",
                     hover_data=["ciudad_partido", "num_partidos", "goles"],
                     size_max=40, zoom=2,
                     center={"lat": 37, "lon": -100},
                     height=650,
                     map_style="open-street-map")
st.plotly_chart(fig)

st.dataframe(resumen[["estadio", "ciudad_partido", "num_partidos", "goles"]])