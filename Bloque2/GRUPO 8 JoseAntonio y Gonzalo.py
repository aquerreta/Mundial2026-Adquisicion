# -*- coding: utf-8 -*-
# PROYECTO MUNDIAL 2026 - BLOQUE 2 (ANÁLISIS 1, 2 y 3)
# Incluye los 8 apartados y conserva los comentarios explicativos del trabajo.
# Para ejecutar: streamlit run bloque2_mundial_completo.py
# Dejar los tres Excel en la misma carpeta que este archivo.

from pathlib import Path
import pandas as pd
import plotly.express as px
import streamlit as st

# La ruta de los Excel se calcula con respecto al propio archivo .py,
# para que la aplicación funcione aunque se abra desde otra carpeta.

partidos = pd.read_excel("partidosWC26.xlsx")
jugadores = pd.read_excel("jugadoresWC2026.xlsx")
eventos = pd.read_excel("eventosWC26.xlsx")

# Normalizamos las rondas en todo el proyecto. En el Excel hay valores
# como "Quarter-finals " con un espacio al final.
partidos["ronda"] = partidos["ronda"].astype(str).str.strip()

st.set_page_config(page_title="Mundial 2026 - Bloque 2", layout="wide")
st.title("Proyecto Mundial 2026 - Bloque 2")


# BLOQUE 2: ANÁLISIS DE DATOS DEL MUNDIAL 2026
# En este bloque realizaremos tres análisis diferentes sobre los datos
# generados en el Bloque 1.

# ANÁLISIS 1: VENTANAS DE PARTIDOS
# Se quiere evaluar en qué minutos se deciden los partidos y dónde
# se concentran los eventos más relevantes.

# APARTADO 1
# Crearemos un gráfico de barras que muestre los eventos que suceden
# en un partido seleccionado por el usuario.
# En el eje horizontal aparecerán los minutos del partido y las barras
# representarán los eventos, diferenciados mediante colores.
# Además, se mostrará el jugador y el minuto asociado a cada evento.


# 1. IMPORTACIÓN DE LIBRERÍAS Y DATOS







# 2. SELECCIÓN DEL PARTIDO

# Queremos que el usuario pueda elegir un partido y que el gráfico
# cambie automáticamente según el encuentro seleccionado.
# Para ello, relacionaremos los partidos y sus eventos mediante
# la columna común "index_partido".

# Creamos una columna que muestre el nombre de los dos equipos.
# Así será más sencillo identificar los encuentros en el selector.
partidos["nombre_partido"] = (
    partidos["seleccion_local"] + " vs " + partidos["seleccion_visitante"]
)

# Añadimos el identificador al nombre para distinguir posibles
# enfrentamientos repetidos entre las mismas selecciones.
partidos["opcion_partido"] = (
    partidos["index_partido"].astype(str) + " - " + partidos["nombre_partido"]
)

# Creamos un desplegable interactivo con Streamlit.
# selectbox permite elegir uno de los partidos disponibles.
partido_elegido = st.selectbox(
    "Selecciona un partido:",
    partidos["opcion_partido"]
)

# Obtenemos el identificador del partido seleccionado.
# loc permite localizar la fila que coincide con la opción elegida.
# iloc[0] extrae el primer valor del resultado.
id_partido = partidos.loc[
    partidos["opcion_partido"] == partido_elegido,
    "index_partido"
].iloc[0]

# Recuperamos el nombre del encuentro para utilizarlo en el título.
nombre_partido = partidos.loc[
    partidos["index_partido"] == id_partido,
    "nombre_partido"
].iloc[0]


# 3. FILTRADO DE LOS EVENTOS

# Conservamos únicamente los eventos pertenecientes al partido elegido.
# Utilizamos index_partido, que identifica cada encuentro.
eventos_partido = eventos[
    eventos["index_partido"] == id_partido
].copy()

# Ordenamos los eventos cronológicamente para facilitar su visualización.
eventos_partido = eventos_partido.sort_values("minuto_evento")


# 4. PREPARACIÓN DE LOS DATOS PARA EL GRÁFICO

# Cada fila del DataFrame representa un único evento.
# Creamos una columna auxiliar con valor 1 para que cada evento
# tenga una altura de una unidad en el gráfico de barras.
# Si varios eventos ocurren en el mismo minuto, podrán apilarse.
eventos_partido["cantidad"] = 1


# 5. CONSTRUCCIÓN DEL GRÁFICO DE BARRAS

# Utilizamos px.bar() de Plotly Express para construir el gráfico.
# Los minutos se representan en el eje X y la cantidad en el eje Y.
# Cada tipo de evento tiene un color diferente.
# Al pasar el ratón por una barra podremos identificar el jugador,
# su selección, el minuto y el tipo de evento.

fig = px.bar(
    eventos_partido,
    x="minuto_evento",             # Minuto del partido (eje horizontal).
    y="cantidad",                 # Altura de cada barra.
    color="tipo_evento",          # Color según el tipo de evento.
    hover_name="nombre_jugador",  # Jugador asociado al evento.
    hover_data={
        "minuto_evento": True,
        "tipo_evento": True,
        "seleccion_evento": True,
        "cantidad": False
    },
    title=f"Eventos del partido: {nombre_partido}",
    labels={
        "minuto_evento": "Minuto del partido",
        "cantidad": "Número de eventos",
        "tipo_evento": "Tipo de evento",
        "seleccion_evento": "Selección"
    }
)

# 6. PERSONALIZACIÓN DEL GRÁFICO

# Cuando varios eventos coinciden en el mismo minuto,
# sus barras se apilan para mostrar todos los acontecimientos.
fig.update_layout(
    barmode="stack",
    xaxis_title="Minuto del partido",
    yaxis_title="Número de eventos",
    legend_title="Tipo de evento"
)

# Establecemos marcas cada 10 minutos en el eje horizontal.
# Así resulta más sencillo localizar cuándo sucede cada evento.
fig.update_xaxes(dtick=10, rangemode="tozero")

# Las barras representan cantidades enteras de eventos.
fig.update_yaxes(dtick=1)


# 7. VISUALIZACIÓN DEL GRÁFICO CON STREAMLIT

# Mostramos un título y el gráfico interactivo.
st.title("Análisis 1: Ventanas de partidos")
st.subheader("Apartado 1: Eventos por partido")

# Mostramos el gráfico adaptado al ancho de la página.
st.plotly_chart(fig, use_container_width=True)





# ANÁLISIS 1: VENTANAS DE PARTIDOS
# APARTADO 2: MAPA DE CALOR DE EVENTOS

# El objetivo es estudiar cómo se distribuyen los eventos a lo largo
# de los partidos del Mundial y determinar en qué momentos se
# concentran los acontecimientos más relevantes.
# El mapa de calor permitirá filtrar por tipo de evento y ronda.

# 1. IMPORTACIÓN DE LIBRERÍAS Y DATOS



# 2. UNIÓN DE LOS DATOS

# Necesitamos conocer la ronda de cada evento, pero esa información
# se encuentra en el DataFrame partidos.
# Por ello, unimos ambos DataFrames mediante index_partido.
# how="left" conserva todos los eventos y añade su ronda.

eventos_completos = eventos.merge(
    partidos[["index_partido", "ronda"]],
    on="index_partido",
    how="left"
)

# Eliminamos posibles espacios sobrantes en los nombres de las rondas.
eventos_completos["ronda"] = eventos_completos["ronda"].str.strip()


# 3. CREACIÓN DE LOS INTERVALOS DE TIEMPO

# Dividimos los 120 minutos de partido y prórroga en intervalos
# de 15 minutos, para estudiar dónde se concentran los eventos.

limites = [0, 15, 30, 45, 60, 75, 90, 105, 120]

intervalos = [
    "1-15", "16-30", "31-45",
    "46-60", "61-75", "76-90",
    "91-105", "106-120"
]

# pd.cut() clasifica cada evento según el intervalo al que pertenece.
# right=True indica que el límite superior está incluido:
# por ejemplo, el minuto 15 pertenece al intervalo 1-15.

eventos_completos["intervalo"] = pd.cut(
    eventos_completos["minuto_evento"],
    bins=limites,
    labels=intervalos,
    right=True
).astype("object")

# En nuestros datos, los eventos de las tandas de penaltis
# están registrados en el minuto 121.
# Los separamos de la prórroga, porque la tanda no forma
# parte del tiempo de juego y no debe alterar el análisis.

es_penalti = eventos_completos["tipo_evento"].isin([
    "Penalty Shootout Goal",
    "Penalty Shootout Miss"
])

eventos_completos.loc[es_penalti, "intervalo"] = "Tanda de penaltis"

# Añadimos la tanda al orden de visualización.
orden_intervalos = intervalos + ["Tanda de penaltis"]


# 4. CREACIÓN DE LOS FILTROS INTERACTIVOS

st.title("Análisis 1: Ventanas de partidos")
st.subheader("Apartado 2: Densidad de eventos")

# Obtenemos las rondas existentes en el Mundial.
rondas = sorted(eventos_completos["ronda"].dropna().unique())

# Permitimos seleccionar todas las rondas o una concreta.
ronda_elegida = st.selectbox(
    "Selecciona una ronda:",
    ["Todas"] + rondas
)

# Obtenemos todos los tipos de eventos disponibles.
tipos_eventos = sorted(eventos_completos["tipo_evento"].dropna().unique())

# multiselect permite seleccionar varios tipos de evento a la vez.
# Por defecto aparecen seleccionados todos.
eventos_elegidos = st.multiselect(
    "Selecciona los tipos de evento:",
    tipos_eventos,
    default=tipos_eventos
)


# 5. FILTRADO DE LOS DATOS

# Creamos una copia para trabajar sin modificar el DataFrame original.
eventos_filtrados = eventos_completos.copy()

# Si se elige una ronda concreta, conservamos únicamente sus eventos.
if ronda_elegida != "Todas":
    eventos_filtrados = eventos_filtrados[
        eventos_filtrados["ronda"] == ronda_elegida
    ]

# Filtramos los tipos de evento seleccionados.
# isin() comprueba si cada evento pertenece a la lista elegida.
eventos_filtrados = eventos_filtrados[
    eventos_filtrados["tipo_evento"].isin(eventos_elegidos)
]

# Si no hay eventos con los filtros seleccionados,
# mostramos un aviso para evitar representar un gráfico vacío.
if eventos_filtrados.empty:
    st.warning("No hay eventos para los filtros seleccionados.")
    st.stop()


# 6. CONSTRUCCIÓN DE LA TABLA DE FRECUENCIAS

# Contamos cuántos eventos de cada tipo se producen en cada intervalo.
# groupby() agrupa por tipo e intervalo.
# size() cuenta el número de filas de cada grupo.
# unstack() transforma los intervalos en columnas.
# fill_value=0 sustituye las combinaciones sin eventos por ceros.

tabla_calor = (
    eventos_filtrados
    .groupby(["tipo_evento", "intervalo"])
    .size()
    .unstack(fill_value=0)
)

# Ordenamos las columnas cronológicamente.
# reindex también garantiza que aparezcan los intervalos
# en los que no se haya registrado ningún evento.
tabla_calor = tabla_calor.reindex(
    columns=orden_intervalos,
    fill_value=0
)


# 7. CREACIÓN DEL MAPA DE CALOR

# px.imshow() representa una matriz de valores mediante colores.
# Cada celda corresponde a un tipo de evento y un intervalo.
# Cuantos más eventos existan, más intenso será el color.

fig_calor = px.imshow(
    tabla_calor,
    x=tabla_calor.columns,
    y=tabla_calor.index,
    color_continuous_scale="YlOrRd",
    text_auto=True,
    aspect="auto",
    title="Densidad de eventos por intervalo de partido",
    labels={
        "x": "Intervalo de tiempo",
        "y": "Tipo de evento",
        "color": "Número de eventos"
    }
)

# Personalizamos el tamaño y la presentación del gráfico.
fig_calor.update_layout(
    xaxis_title="Minutos del partido",
    yaxis_title="Tipo de evento",
    coloraxis_colorbar_title="Eventos",
    height=500
)

# Mostramos el mapa de calor en Streamlit.
st.plotly_chart(fig_calor, use_container_width=True)


# 8. ANÁLISIS DE LOS RESULTADOS

st.subheader("Interpretación de los resultados")

# Calculamos el número total de eventos en cada intervalo.
# Excluimos la tanda de penaltis de las comparaciones entre tiempos.
eventos_tiempo = eventos_filtrados[
    ~eventos_filtrados["intervalo"].eq("Tanda de penaltis")
]

# value_counts() cuenta cuántos eventos hay por intervalo.
conteo_intervalos = eventos_tiempo["intervalo"].dropna().value_counts()

# Identificamos el intervalo con más eventos.
intervalo_max = conteo_intervalos.idxmax() if not conteo_intervalos.empty else "Sin eventos en tiempo de juego"

st.write(
    f"El intervalo con mayor número de eventos es "
    f"**{intervalo_max}**, con "
    f"**{int(conteo_intervalos.max()) if not conteo_intervalos.empty else 0} eventos**."
)

# Identificamos el intervalo con más goles, siempre que los
# goles normales estén incluidos en los filtros seleccionados.
goles = eventos_tiempo[
    eventos_tiempo["tipo_evento"] == "Goal"
]

if not goles.empty:
    goles_intervalo = goles["intervalo"].value_counts()
    intervalo_goles = goles_intervalo.idxmax()

    st.write(
        f"El intervalo con más goles es **{intervalo_goles}**, "
        f"con **{goles_intervalo.max()} goles**."
    )
else:
    st.write(
        "No hay goles disponibles con los filtros seleccionados."
    )


# 9. COMPARACIÓN ENTRE PRIMERA PARTE, SEGUNDA PARTE Y PRÓRROGA

# Sumamos los eventos correspondientes a cada periodo.
primera_parte = eventos_tiempo[
    eventos_tiempo["intervalo"].isin(intervalos[:3])
].shape[0]

segunda_parte = eventos_tiempo[
    eventos_tiempo["intervalo"].isin(intervalos[3:6])
].shape[0]

prorroga = eventos_tiempo[
    eventos_tiempo["intervalo"].isin(intervalos[6:8])
].shape[0]

# Mostramos los resultados mediante tres indicadores de Streamlit.
col1, col2, col3 = st.columns(3)

with col1:
    st.metric("Primera parte", primera_parte)

with col2:
    st.metric("Segunda parte", segunda_parte)

with col3:
    st.metric("Prórroga", prorroga)


# 10. CONCLUSIONES AUTOMÁTICAS

# Comparamos el número de eventos entre las dos partes.
# La comparación se realiza sobre los eventos seleccionados.

if segunda_parte > primera_parte:
    st.write(
        "En los partidos analizados se registran más eventos "
        "durante la segunda parte que durante la primera."
    )
elif primera_parte > segunda_parte:
    st.write(
        "En los partidos analizados se registran más eventos "
        "durante la primera parte que durante la segunda."
    )
else:
    st.write(
        "La primera y la segunda parte presentan el mismo "
        "número de eventos."
    )

# Las prórrogas solo se disputan en determinados partidos.
# Por ello, su total no es directamente comparable con el
# de las partes reglamentarias de todos los encuentros.
st.caption(
    "Nota: la comparación utiliza números absolutos de eventos. "
    "Para valorar la intensidad de las prórrogas sería necesario "
    "tener en cuenta que no todos los partidos llegan a ellas. "
    "Las tandas de penaltis se muestran por separado."
)





# ANÁLISIS 1: VENTANAS DE PARTIDOS
# APARTADO 3: DISTRIBUCIÓN DE EVENTOS POR SELECCIÓN

# El objetivo es representar mediante un gráfico circular todos los
# eventos asociados a una selección durante el Mundial.
# Diferenciaremos los eventos favorables, desfavorables y aquellos
# cuyo resultado no puede determinarse únicamente con los datos.


# 1. IMPORTACIÓN DE LIBRERÍAS Y DATOS



# 2. SELECCIÓN DEL EQUIPO

st.title("Análisis 1: Ventanas de partidos")
st.subheader("Apartado 3: Distribución de eventos por selección")

# Obtenemos las selecciones que aparecen en los partidos.
# Concat unifica las selecciones locales y visitantes.
# unique() elimina las repetidas y sorted() las ordena alfabéticamente.
selecciones = sorted(
    pd.concat([
        partidos["seleccion_local"],
        partidos["seleccion_visitante"]
    ]).dropna().unique()
)

# Creamos un desplegable para seleccionar cualquier equipo.
seleccion_elegida = st.selectbox(
    "Selecciona una selección:",
    selecciones
)


# 3. FILTRADO DE LOS PARTIDOS DE LA SELECCIÓN

# Conservamos los partidos en los que la selección haya participado,
# independientemente de si jugó como local o visitante.
partidos_seleccion = partidos[
    (partidos["seleccion_local"] == seleccion_elegida) |
    (partidos["seleccion_visitante"] == seleccion_elegida)
]

# Obtenemos todos los eventos ocurridos en esos partidos.
# isin() permite comprobar si el identificador del evento
# corresponde a alguno de los partidos de la selección.
eventos_seleccion = eventos[
    eventos["index_partido"].isin(partidos_seleccion["index_partido"])
].copy()


# 4. CLASIFICACIÓN DE LOS EVENTOS

# Debemos diferenciar entre eventos a favor y en contra.
# Para ello, tenemos que considerar tanto el equipo al que
# pertenece el evento como el tipo de acontecimiento.

# Clasificamos cada evento mediante una función.
# La función recibe una fila del DataFrame y devuelve la categoría
# que debe aparecer en nuestro gráfico.

def clasificar_evento(fila):

    tipo = fila["tipo_evento"]
    equipo = fila["seleccion_evento"]

    # Comprobamos si el evento pertenece a nuestra selección.
    propio = equipo == seleccion_elegida

    # GOLES
    if tipo == "Goal":
        return "Goles a favor" if propio else "Goles en contra"

    # ASISTENCIAS
    elif tipo == "Assist":
        return "Asistencias a favor" if propio else "Asistencias en contra"

    # TARJETAS AMARILLAS
    # Si la tarjeta la recibe el rival, beneficia a nuestra selección.
    elif tipo == "Yellow Card":
        return "Amarillas en contra" if propio else "Amarillas a favor"

    # TARJETAS ROJAS
    # Una expulsión del rival se considera favorable.
    elif tipo == "Red Card":
        return "Rojas en contra" if propio else "Rojas a favor"

    # GOLES EN TANDAS DE PENALTIS
    elif tipo == "Penalty Shootout Goal":
        return "Penaltis marcados propios" if propio else "Penaltis marcados rivales"

    # PENALTIS FALLADOS EN TANDAS
    elif tipo == "Penalty Shootout Miss":
        return "Penaltis fallados propios" if propio else "Penaltis fallados rivales"

    # REVISIONES DEL VAR
    # Como no conocemos el resultado de la revisión, no podemos
    # afirmar que haya sido favorable o desfavorable.
    elif tipo == "VAR Review":
        return "VAR selección" if propio else "VAR rival"

    # Si apareciera algún evento no contemplado anteriormente,
    # lo incluimos igualmente para no perder información.
    else:
        return f"{tipo} - " + ("Selección" if propio else "Rival")


# apply() permite aplicar la función a cada fila del DataFrame.
# axis=1 indica que trabajamos por filas y no por columnas.
eventos_seleccion["categoria"] = eventos_seleccion.apply(
    clasificar_evento,
    axis=1
)


# 5. CÁLCULO DE LAS FRECUENCIAS

# Contamos cuántas veces aparece cada categoría.
# value_counts() devuelve la frecuencia de cada valor.
# reset_index() transforma el resultado en un DataFrame.
distribucion = eventos_seleccion["categoria"].value_counts().reset_index()

# Cambiamos los nombres de las columnas para facilitar el gráfico.
distribucion.columns = ["categoria", "cantidad"]

# Definimos el orden de las categorías para que la leyenda
# resulte más fácil de interpretar.
orden_categorias = [
    "Goles a favor",
    "Goles en contra",
    "Asistencias a favor",
    "Asistencias en contra",
    "Amarillas a favor",
    "Amarillas en contra",
    "Rojas a favor",
    "Rojas en contra",
    "Penaltis marcados propios",
    "Penaltis marcados rivales",
    "Penaltis fallados propios",
    "Penaltis fallados rivales",
    "VAR selección",
    "VAR rival"
]

# Ordenamos las categorías existentes según la lista anterior.
# Las categorías no presentes en los datos no se dibujarán.
distribucion["orden"] = distribucion["categoria"].apply(
    lambda x: orden_categorias.index(x)
    if x in orden_categorias else len(orden_categorias)
)

distribucion = distribucion.sort_values("orden")


# 6. CREACIÓN DEL GRÁFICO CIRCULAR

# Construimos un gráfico tipo donut con px.pie().
# names identifica las categorías y values indica su frecuencia.
# hole=0.4 crea el espacio central característico del donut.

fig = px.pie(
    distribucion,
    names="categoria",
    values="cantidad",
    hole=0.4,
    title=f"Distribución de eventos: {seleccion_elegida}",
    color="categoria",
    category_orders={"categoria": orden_categorias}
)

# Mostramos el porcentaje de cada categoría en el gráfico.
# Al pasar el ratón aparecerá también su cantidad exacta.
fig.update_traces(
    textinfo="percent",
    hovertemplate=(
        "<b>%{label}</b><br>"
        "Cantidad: %{value}<br>"
        "Porcentaje: %{percent}<extra></extra>"
    )
)

# Personalizamos la leyenda y el tamaño del gráfico.
fig.update_layout(
    legend_title="Tipo de evento",
    height=650
)

# Mostramos el gráfico en Streamlit.
st.plotly_chart(fig, use_container_width=True)


# 7. TABLA RESUMEN DE LOS EVENTOS

# Además del gráfico, mostramos las cantidades exactas.
# Esto permite distinguir categorías con porcentajes pequeños
# y comprobar claramente cuántos eventos se han producido.

st.subheader("Resumen de eventos")

st.dataframe(
    distribucion[["categoria", "cantidad"]],
    hide_index=True,
    use_container_width=True
)


# 8. RESUMEN DE GOLES Y TARJETAS

# Calculamos los principales indicadores deportivos de la selección.
# Para que una categoría sin eventos tenga valor 0, utilizamos
# un diccionario y el método get().

conteos = distribucion.set_index("categoria")["cantidad"].to_dict()

goles_favor = conteos.get("Goles a favor", 0)
goles_contra = conteos.get("Goles en contra", 0)
amarillas_favor = conteos.get("Amarillas a favor", 0)
amarillas_contra = conteos.get("Amarillas en contra", 0)
rojas_favor = conteos.get("Rojas a favor", 0)
rojas_contra = conteos.get("Rojas en contra", 0)

# Mostramos los indicadores mediante columnas de Streamlit.
col1, col2, col3 = st.columns(3)

with col1:
    st.metric("Goles a favor", goles_favor)
    st.metric("Goles en contra", goles_contra)

with col2:
    st.metric("Amarillas a favor", amarillas_favor)
    st.metric("Amarillas en contra", amarillas_contra)

with col3:
    st.metric("Rojas a favor", rojas_favor)
    st.metric("Rojas en contra", rojas_contra)


# 9. INTERPRETACIÓN DE LOS RESULTADOS

st.subheader("Conclusiones")

# Calculamos el balance goleador de la selección.
diferencia_goles = goles_favor - goles_contra

if diferencia_goles > 0:
    st.write(
        f"**{seleccion_elegida}** presenta un balance goleador "
        f"positivo de **+{diferencia_goles} goles**."
    )

elif diferencia_goles < 0:
    st.write(
        f"**{seleccion_elegida}** presenta un balance goleador "
        f"negativo de **{diferencia_goles} goles**."
    )

else:
    st.write(
        f"**{seleccion_elegida}** presenta un balance goleador "
        "equilibrado."
    )

# Analizamos el comportamiento disciplinario de la selección.
if amarillas_contra > amarillas_favor:
    st.write(
        "La selección ha recibido más tarjetas amarillas "
        "que sus rivales en los enfrentamientos disputados."
    )

elif amarillas_contra < amarillas_favor:
    st.write(
        "Los rivales han recibido más tarjetas amarillas "
        "que la selección analizada."
    )

else:
    st.write(
        "La selección y sus rivales han recibido el mismo "
        "número de tarjetas amarillas."
    )

# Aclaramos la interpretación de los penaltis y del VAR.
st.caption(
    "Los aciertos y fallos de las tandas de penaltis se muestran "
    "por separado y no se incluyen en el balance goleador. "
    "Las revisiones del VAR se atribuyen a la selección implicada, "
    "sin asumir que su resultado haya sido favorable o desfavorable."
)







# BLOQUE 2: ANÁLISIS DE DATOS DEL MUNDIAL 2026

# ANÁLISIS 2: RENDIMIENTO DE JUGADORES CLAVE
# Se quiere estudiar qué jugadores han ofrecido un mejor rendimiento
# durante el Mundial y si las grandes estrellas han cumplido
# las expectativas asociadas a su valor de mercado.

# APARTADO 4: VALOR DE MERCADO VS. CALIFICACIÓN MEDIA
# Crearemos un gráfico de dispersión que enfrente ambas variables,
# considerando únicamente jugadores con al menos 180 minutos jugados.
# El gráfico incorporará filtros por selección, partidos jugados
# y posición. También calcularemos la correlación entre las variables.


# 1. IMPORTACIÓN DE LIBRERÍAS Y DATOS



# 2. FILTRADO INICIAL DE JUGADORES

# El enunciado exige que únicamente participen en el análisis
# aquellos jugadores que hayan disputado al menos 180 minutos.
# Creamos una copia para no modificar el DataFrame original.

jugadores_filtrados = jugadores[
    jugadores["minutos_jugados"] >= 180
].copy()

# Eliminamos posibles valores nulos en las variables que queremos
# analizar, para evitar problemas en el gráfico y la correlación.

jugadores_filtrados = jugadores_filtrados.dropna(
    subset=["valor_mercado", "calificacion_media"]
)


# 3. CREACIÓN DE LOS FILTROS INTERACTIVOS

st.title("Análisis 2: Rendimiento de jugadores clave")
st.subheader("Apartado 4: Valor de mercado vs. Calificación media")

# Obtenemos las selecciones presentes en el DataFrame.
# unique() elimina las repeticiones y sorted() ordena los nombres.

selecciones = sorted(
    jugadores_filtrados["seleccion_nacional"].unique()
)

# Creamos un selector que permita elegir una selección concreta
# o estudiar a todos los jugadores del Mundial.

seleccion_elegida = st.selectbox(
    "Selecciona una selección:",
    ["Todas"] + selecciones,
    key="seleccion_apartado4"
)

# Obtenemos las posiciones existentes en el Excel:
# GK (portero), DEF (defensa), MID (centrocampista), FWD (delantero).

posiciones = sorted(
    jugadores_filtrados["posicion"].unique()
)

# Creamos el filtro por posición.
posicion_elegida = st.selectbox(
    "Selecciona una posición:",
    ["Todas"] + posiciones
)

# Obtenemos los diferentes números de partidos disputados.
# Convertimos los valores a enteros y los ordenamos.

partidos_disponibles = sorted(
    jugadores_filtrados["partidos_jugados"].unique()
)

# Creamos un filtro que permite seleccionar un número concreto
# de partidos jugados o incluir todos los valores.

partidos_elegidos = st.selectbox(
    "Selecciona el número de partidos jugados:",
    ["Todos"] + list(partidos_disponibles)
)


# 4. APLICACIÓN DE LOS FILTROS

# Si se selecciona una selección concreta, conservamos únicamente
# a los jugadores de dicha selección.

if seleccion_elegida != "Todas":
    jugadores_filtrados = jugadores_filtrados[
        jugadores_filtrados["seleccion_nacional"] == seleccion_elegida
    ]

# Aplicamos el filtro por posición, si se ha elegido alguna.

if posicion_elegida != "Todas":
    jugadores_filtrados = jugadores_filtrados[
        jugadores_filtrados["posicion"] == posicion_elegida
    ]

# Filtramos por número de partidos jugados, si corresponde.

if partidos_elegidos != "Todos":
    jugadores_filtrados = jugadores_filtrados[
        jugadores_filtrados["partidos_jugados"] == partidos_elegidos
    ]

# Comprobamos que queden jugadores después de aplicar los filtros.
# Si no hay datos, mostramos un mensaje y detenemos la ejecución.

if jugadores_filtrados.empty:
    st.warning("No hay jugadores que cumplan los filtros seleccionados.")
    st.stop()


# 5. CONSTRUCCIÓN DEL GRÁFICO DE DISPERSIÓN

# Utilizamos px.scatter() para representar la relación
# entre el valor de mercado y la calificación media.
#
# Cada punto representa un jugador.
# El eje X muestra su valor de mercado.
# El eje Y muestra la calificación media obtenida en el Mundial.
# Los colores permiten distinguir las posiciones.

fig = px.scatter(
    jugadores_filtrados,
    x="valor_mercado",
    y="calificacion_media",
    color="posicion",
    hover_name="nombre_jugador",
    hover_data={
        "seleccion_nacional": True,
        "partidos_jugados": True,
        "minutos_jugados": True,
        "valor_mercado": ":.2f",
        "calificacion_media": ":.2f",
        "posicion": False
    },
    title="Relación entre Valor de Mercado y Calificación Media",
    labels={
        "valor_mercado": "Valor de mercado",
        "calificacion_media": "Calificación media",
        "posicion": "Posición",
        "seleccion_nacional": "Selección",
        "partidos_jugados": "Partidos jugados",
        "minutos_jugados": "Minutos jugados"
    }
)

# Personalizamos el tamaño de los puntos para facilitar
# su identificación y mejorar la presentación del gráfico.

fig.update_traces(
    marker=dict(
        size=10,
        opacity=0.75,
        line=dict(width=1, color="white")
    )
)

# Personalizamos el gráfico y los títulos de los ejes.

fig.update_layout(
    xaxis_title="Valor de mercado",
    yaxis_title="Calificación media",
    legend_title="Posición del jugador",
    height=600
)

# Mostramos el gráfico interactivo mediante Streamlit.

st.plotly_chart(fig, use_container_width=True)


# 6. CÁLCULO DE LA CORRELACIÓN

st.subheader("Análisis de correlación")

# Calculamos el coeficiente de correlación de Pearson.
# corr() mide la relación lineal entre dos variables numéricas.
#
# El coeficiente toma valores entre -1 y 1:
#  1: correlación positiva perfecta.
#  0: ausencia de correlación lineal.
# -1: correlación negativa perfecta.
#
# La correlación se calcula sobre los jugadores que cumplen
# los filtros seleccionados.

if (
    len(jugadores_filtrados) >= 2
    and jugadores_filtrados["valor_mercado"].nunique() > 1
    and jugadores_filtrados["calificacion_media"].nunique() > 1
):

    correlacion = jugadores_filtrados[
        "valor_mercado"
    ].corr(
        jugadores_filtrados["calificacion_media"]
    )

    # Mostramos el coeficiente con tres decimales.
    st.metric(
        "Correlación de Pearson",
        f"{correlacion:.3f}"
    )

    # Interpretamos el sentido y la intensidad de la correlación.
    # Utilizamos el valor absoluto para estudiar la intensidad,
    # independientemente de que sea positiva o negativa.

    intensidad = abs(correlacion)

    if intensidad < 0.2:
        interpretacion = "muy débil"
    elif intensidad < 0.4:
        interpretacion = "débil"
    elif intensidad < 0.6:
        interpretacion = "moderada"
    elif intensidad < 0.8:
        interpretacion = "fuerte"
    else:
        interpretacion = "muy fuerte"

    if correlacion > 0:
        sentido = "positiva"
    elif correlacion < 0:
        sentido = "negativa"
    else:
        sentido = "nula"

    st.write(
        f"La correlación entre el valor de mercado y la "
        f"calificación media es **{sentido} y {interpretacion}**, "
        f"con un coeficiente de **{correlacion:.3f}**."
    )

else:
    st.info(
        "No hay suficientes datos o variabilidad para calcular "
        "la correlación con los filtros seleccionados."
    )


# 7. INFORMACIÓN ADICIONAL SOBRE LOS JUGADORES

st.subheader("Resumen de jugadores analizados")

# Contamos cuántos jugadores cumplen las condiciones del análisis.

numero_jugadores = len(jugadores_filtrados)

# Calculamos el valor de mercado y la calificación media
# promedio de los futbolistas seleccionados.

valor_medio = jugadores_filtrados["valor_mercado"].mean()
calificacion_promedio = jugadores_filtrados["calificacion_media"].mean()

# Mostramos las tres estadísticas mediante columnas.

col1, col2, col3 = st.columns(3)

with col1:
    st.metric("Jugadores analizados", numero_jugadores)

with col2:
    st.metric("Valor de mercado medio", f"{valor_medio:.2f}")

with col3:
    st.metric("Calificación media", f"{calificacion_promedio:.2f}")


# 8. IDENTIFICACIÓN DE JUGADORES DESTACADOS

st.subheader("Jugadores destacados")

# Identificamos al jugador con la mayor calificación media.
# idxmax() devuelve el índice del valor máximo de una columna.

mejor_jugador = jugadores_filtrados.loc[
    jugadores_filtrados["calificacion_media"].idxmax()
]

# Identificamos al jugador con el mayor valor de mercado.

jugador_mas_valioso = jugadores_filtrados.loc[
    jugadores_filtrados["valor_mercado"].idxmax()
]

# Mostramos los nombres y sus correspondientes valores.

st.write(
    f"**Jugador con mayor calificación media:** "
    f"{mejor_jugador['nombre_jugador']} "
    f"({mejor_jugador['calificacion_media']:.2f})."
)

st.write(
    f"**Jugador con mayor valor de mercado:** "
    f"{jugador_mas_valioso['nombre_jugador']} "
    f"({jugador_mas_valioso['valor_mercado']:.2f})."
)


# 9. TABLA DE RESULTADOS

# Mostramos una tabla con los datos utilizados en el análisis.
# Ordenamos los futbolistas de mayor a menor calificación media.

tabla_resultados = jugadores_filtrados[
    [
        "nombre_jugador",
        "seleccion_nacional",
        "posicion",
        "partidos_jugados",
        "minutos_jugados",
        "valor_mercado",
        "calificacion_media"
    ]
].sort_values(
    "calificacion_media",
    ascending=False
)

st.dataframe(
    tabla_resultados,
    hide_index=True,
    use_container_width=True
)


# 10. CONCLUSIÓN GENERAL

st.subheader("Conclusión")

st.write(
    "El gráfico permite estudiar si los futbolistas con mayor "
    "valor de mercado obtienen también mejores calificaciones "
    "durante el Mundial. La correlación de Pearson proporciona "
    "una medida de la relación lineal entre ambas variables. "
    "Sin embargo, una correlación elevada no demuestra "
    "causalidad, y una correlación reducida no implica que "
    "el valor de mercado carezca de relación con otros "
    "aspectos del rendimiento deportivo."
)







# ANÁLISIS 2: RENDIMIENTO DE JUGADORES CLAVE
# APARTADO 5: RENDIMIENTO Y MÉTRICAS DE JUGADORES (TOP 15)

# En esta sección, el objetivo principal es calcular diversas métricas de 
# rendimiento por cada minuto que han disputado los futbolistas. 
# Esto nos permitirá estandarizar el rendimiento y no beneficiar únicamente 
# a los jugadores que han llegado a la final y, por tanto, han jugado más.
# Posteriormente, compararemos estas métricas de rendimiento real con el 
# ranking de valor de mercado que tiene cada jugador.

st.subheader("Apartado 5: Top 15 mejores jugadores según métricas")

# 1. CÁLCULO DE MÉTRICAS DE RENDIMIENTO ESTANDARIZADAS POR MINUTO
# Lo primero que debemos hacer es filtrar los datos originales.
# Consideramos jugadores con al menos 180 minutos (y evitamos divisiones por cero).
# Si intentamos dividir entre 0 minutos, Python nos dará un error (ZeroDivisionError)
# o nos devolverá valores infinitos (NaN/Inf) que estropearán el gráfico.
# Utilizamos .copy() para crear un nuevo DataFrame independiente y 
# evitar los avisos de "SettingWithCopyWarning" de Pandas.
jugadores_met = jugadores[
    jugadores["minutos_jugados"] >= 180
].copy()

# A continuación, calculamos las estadísticas individuales por cada minuto jugado.
# Creamos nuevas columnas en nuestro DataFrame con los resultados de las divisiones.

# Métrica 1: Goles por minuto. 
# Dividimos el total de goles entre los minutos disputados.
jugadores_met["goles/minuto"] = jugadores_met["goles"] / jugadores_met["minutos_jugados"]

# Métrica 2: Asistencias por minuto.
# Dividimos el total de asistencias entre los minutos disputados.
jugadores_met["asistencias/minuto"] = jugadores_met["asistencias"] / jugadores_met["minutos_jugados"]

# Métrica 3: Producción ofensiva total (Goles + Asistencias) por minuto.
# Sumamos primero los goles y las asistencias, y luego dividimos por los minutos.
# Es una métrica muy útil para evaluar a los delanteros y mediapuntas.
jugadores_met["goles+asist/minuto"] = (jugadores_met["goles"] + jugadores_met["asistencias"]) / jugadores_met["minutos_jugados"]

# Métrica 4: Goles concedidos por minuto.
# Esta métrica está pensada principalmente para evaluar a los porteros y defensas.
jugadores_met["goles_concedidos/minuto"] = jugadores_met["goles_concedidos"] / jugadores_met["minutos_jugados"]

# Métrica 5: Tarjetas amarillas por minuto.
# Evalúa la agresividad o el rendimiento disciplinario del jugador.
jugadores_met["amarillas/minuto"] = jugadores_met["tarjetas_amarillas"] / jugadores_met["minutos_jugados"]

# Métrica 6: Tarjetas rojas por minuto.
# Indica faltas graves cometidas en proporción al tiempo que ha estado en el campo.
jugadores_met["rojas/minuto"] = jugadores_met["tarjetas_rojas"] / jugadores_met["minutos_jugados"]

# Ahora procedemos a crear una métrica agregada personalizada.
# Esta fórmula matemática pondera el rendimiento general del jugador.
# La lógica de esta ponderación es la siguiente:
# - Se premia fuertemente la producción ofensiva (goles y asistencias) multiplicando por 10.
# - Se penalizan levemente las tarjetas amarillas multiplicando por 2 (y restando).
# - Se penalizan fuertemente las expulsiones (tarjetas rojas) multiplicando por 5 (y restando).
# - Se penalizan los goles encajados multiplicando por 2 (y restando).
jugadores_met["metrica_agregada"] = (
    (jugadores_met["goles+asist/minuto"] * 10) - 
    (jugadores_met["amarillas/minuto"] * 2) - 
    (jugadores_met["rojas/minuto"] * 5) -
    (jugadores_met["goles_concedidos/minuto"] * 2)
)

# 2. CREACIÓN DEL FILTRO INTERACTIVO PARA LA MÉTRICA
# Queremos que la aplicación de Streamlit sea dinámica y permita al usuario
# explorar diferentes aspectos del rendimiento.
# Utilizamos st.selectbox para generar un menú desplegable.
# Le pasamos como opciones los nombres exactos de las columnas que hemos calculado.
metrica_elegida = st.selectbox(
    "Selecciona la métrica a visualizar:",
    ["metrica_agregada", "goles/minuto", "goles+asist/minuto", "asistencias/minuto",
     "goles_concedidos/minuto", "amarillas/minuto", "rojas/minuto"]
)

# 3. OBTENCIÓN DEL TOP 15 DE JUGADORES
# Para responder a la pregunta de si los jugadores rinden acorde a su precio,
# primero calculamos en qué posición del ranking de valor de mercado está cada uno.
# El método rank() de Pandas asigna una posición.
# ascending=False indica que el jugador más caro tendrá el rango 1.
# method="min" significa que, en caso de empate (jugadores que valen lo mismo), 
# se les asignará el mismo número de ranking menor posible.
jugadores_met["ranking_valor"] = jugadores_met["valor_mercado"].rank(
    ascending=False, 
    method="min"
)

# A continuación, extraemos únicamente a los 15 mejores jugadores.
# El método nlargest() de Pandas es muy eficiente para esto.
# Busca los 15 valores más altos basándose en la métrica que el usuario haya
# elegido previamente en el desplegable (metrica_elegida).
# Para goles y asistencias interesa un valor alto; para goles concedidos y
# tarjetas, el mejor rendimiento corresponde a una tasa menor.
metricas_menor_es_mejor = [
    "goles_concedidos/minuto", "amarillas/minuto", "rojas/minuto"
]
if metrica_elegida in metricas_menor_es_mejor:
    top_15 = jugadores_met.nsmallest(15, metrica_elegida).copy()
else:
    top_15 = jugadores_met.nlargest(15, metrica_elegida).copy()

# Preparamos una etiqueta de texto personalizada para mostrarla en el gráfico.
# Convertimos el ranking numérico a tipo entero (int) para quitar los decimales.
# Luego lo convertimos a texto (str) y lo concatenamos con "Rank M€: ".
# De este modo, en el gráfico podremos leer "Rank M€: 1", "Rank M€: 25", etc.
top_15["etiqueta_ranking"] = (
    "Rank M€: " + top_15["ranking_valor"].astype(int).astype(str)
)

# 4. CREACIÓN DEL GRÁFICO DE BARRAS INTERACTIVO
# Construimos un gráfico de barras horizontales utilizando la librería Plotly Express.
# Le pasamos nuestro DataFrame filtrado con los 15 mejores (top_15).
# En el eje X colocamos el valor de la métrica de rendimiento elegida.
# En el eje Y colocamos el nombre de cada jugador.
# orientation="h" especifica que las barras deben dibujarse en horizontal.
# text="etiqueta_ranking" añade nuestra etiqueta de texto al final de cada barra.
# color="valor_mercado" aplica una escala de color que variará dependiendo de lo caro que sea el jugador.
fig_top15 = px.bar(
    top_15,
    x=metrica_elegida,
    y="nombre_jugador",
    orientation="h",
    text="etiqueta_ranking",
    color="valor_mercado",
    title=f"Top 15 Jugadores por {metrica_elegida}",
    labels={
        metrica_elegida: "Valor de la Métrica",
        "nombre_jugador": "Jugador",
        "valor_mercado": "Valor Mercado (M€)"
    }
)

# Actualizamos la configuración del diseño (layout) del gráfico.
# Necesitamos asegurarnos de que las barras se ordenan correctamente en la pantalla.
# categoryorder="total ascending" hace que el jugador con la métrica más alta
# aparezca en la parte superior del gráfico, lo cual es el estándar visual.
# Fijamos la altura del gráfico en 600 píxeles para que se lea cómodamente.
fig_top15.update_layout(
    yaxis={"categoryorder": "total ascending"},
    height=600
)

# Finalmente, renderizamos el gráfico en nuestra aplicación de Streamlit.
# use_container_width=True garantiza que el gráfico se expanda para ocupar
# todo el ancho disponible en la pantalla del navegador del usuario.
st.plotly_chart(fig_top15, use_container_width=True)


# ANÁLISIS 2: RENDIMIENTO DE JUGADORES CLAVE
# APARTADO 6: GRÁFICO DE BURBUJAS DE MINUTOS, CALIFICACIÓN Y VALOR

# En este apartado, vamos a profundizar en el análisis de rendimiento.
# Estudiaremos de forma conjunta tres variables numéricas clave simultáneamente: 
# los minutos jugados, la calificación media obtenida y el valor de mercado.
# Lo haremos mediante un gráfico de burbujas, que nos permite usar el tamaño
# del punto para representar una tercera variable (el valor).
# Además, destacaremos visualmente mediante el color aquellos jugadores que 
# han logrado marcar al menos un gol durante el Mundial.

st.subheader("Apartado 6: Minutos Jugados vs Calificación Media vs Valor")

# 1. CREACIÓN DE LOS FILTROS INTERACTIVOS MULTICOLUMNA
# Para que la interfaz sea limpia y profesional, organizamos los selectores
# de filtrado en dos columnas que se mostrarán una al lado de la otra.
# st.columns(2) crea esas dos distribuciones espaciales.
col1, col2 = st.columns(2)

# En la primera columna colocamos el filtro por Selección Nacional.
with col1:
    # unique() extrae la lista de selecciones sin repeticiones.
    # dropna() elimina posibles valores vacíos que estropearían la lista.
    # sorted() ordena la lista alfabéticamente de la A a la Z.
    # Le añadimos la opción "Todas" al principio de la lista para no obligar a filtrar.
    sel_burbuja = st.selectbox(
        "Filtro por Selección (Burbujas):",
        ["Todas"] + sorted(jugadores["seleccion_nacional"].dropna().unique())
    )

# En la segunda columna colocamos el filtro por Posición en el campo.
with col2:
    # Hacemos exactamente el mismo proceso de extracción, limpieza y ordenación,
    # pero esta vez aplicado a la columna de posiciones (GK, DEF, MID, FWD).
    pos_burbuja = st.selectbox(
        "Filtro por Posición (Burbujas):",
        ["Todas"] + sorted(jugadores["posicion"].dropna().unique())
    )

# 2. FILTRADO Y PREPARACIÓN DE LOS DATOS PARA EL GRÁFICO
# Antes de representar los datos, debemos limpiar el DataFrame.
# El gráfico de burbujas fallaría o mostraría errores si le pasamos
# valores nulos (NaN) en las coordenadas X, Y o en el tamaño.
# Por tanto, utilizamos dropna() limitándolo específicamente a nuestro subconjunto
# de variables objetivo: minutos, calificación y valor de mercado.
jug_burbuja = jugadores.dropna(
    subset=["minutos_jugados", "calificacion_media", "valor_mercado"]
).copy()

# Ahora comprobamos qué ha seleccionado el usuario en la interfaz.
# Si el usuario no ha dejado la opción por defecto ("Todas"),
# sobreescribimos nuestro DataFrame filtrándolo para quedarnos
# únicamente con las filas donde la selección coincide con la elegida.
if sel_burbuja != "Todas":
    jug_burbuja = jug_burbuja[
        jug_burbuja["seleccion_nacional"] == sel_burbuja
    ]

# Repetimos el mismo proceso condicional para el filtro de posición.
if pos_burbuja != "Todas":
    jug_burbuja = jug_burbuja[
        jug_burbuja["posicion"] == pos_burbuja
    ]

# El tamaño de una burbuja no puede ser negativo. Conservamos únicamente
# valores de mercado válidos para representar correctamente su tamaño.
jug_burbuja = jug_burbuja[jug_burbuja["valor_mercado"] >= 0].copy()

# Necesitamos una variable categórica para colorear las burbujas.
# Queremos destacar quiénes han metido gol y quiénes no.
# Para ello, creamos una nueva columna llamada "ha_marcado".
# Usamos el método apply() con una función lambda (una función anónima pequeña).
# La lógica es simple: si la cantidad de goles (x) es mayor que 0, 
# asigna la palabra "Sí". En caso contrario, asigna "No".
jug_burbuja["ha_marcado"] = jug_burbuja["goles"].apply(
    lambda x: "Sí" if x > 0 else "No"
)

# 3. CONSTRUCCIÓN Y RENDERIZADO DEL GRÁFICO DE BURBUJAS
# Antes de dibujar, hacemos una comprobación de seguridad.
# Si el usuario ha aplicado una combinación de filtros demasiado estricta
# (por ejemplo, buscar porteros que sean de una selección que no tiene datos),
# el DataFrame jug_burbuja se quedará completamente vacío.
# Si está vacío (empty), detenemos el gráfico y mostramos un mensaje de aviso amarillo.
if jug_burbuja.empty:
    st.warning("No hay datos para los filtros seleccionados.")
else:
    # Si hay datos, procedemos a construir el gráfico de dispersión.
    # px.scatter() funciona de maravilla como gráfico de burbujas si mapeamos
    # una variable numérica al argumento 'size'.
    # Eje X: Minutos jugados, para ver quién ha tenido más rodaje.
    # Eje Y: Calificación media, para ver quién ha jugado mejor.
    # Tamaño de la burbuja (size): Valor de mercado. Burbujas grandes = jugadores caros.
    # Color de la burbuja: Basado en nuestra columna "ha_marcado".
    # Utilizando color_discrete_map forzamos a que el "Sí" sea verde (éxito)
    # y el "No" sea rojo, para que el gráfico sea muy intuitivo.
    fig_burbujas = px.scatter(
        jug_burbuja,
        x="minutos_jugados",
        y="calificacion_media",
        size="valor_mercado",
        color="ha_marcado",
        color_discrete_map={"Sí": "green", "No": "red"},
        hover_name="nombre_jugador",
        title="Rendimiento y Valor (Verde: Ha marcado gol)",
        labels={
            "minutos_jugados": "Minutos Jugados",
            "calificacion_media": "Calificación Media",
            "ha_marcado": "¿Ha marcado?"
        },
        size_max=40 # Ampliamos el tamaño máximo para que las diferencias sean notorias.
    )

    # Finalmente, volcamos el gráfico en la interfaz de Streamlit
    # aprovechando todo el ancho del contenedor.
    st.plotly_chart(fig_burbujas, use_container_width=True)


# BLOQUE 2: ANÁLISIS DE DATOS DEL MUNDIAL 2026
# ANÁLISIS 3: IMPACTO ARBITRAL

# En este tercer bloque de análisis vamos a estudiar el impacto del cuerpo arbitral.
# Se quiere analizar minuciosamente si existen patrones diferenciados en el
# criterio de los colegiados a lo largo del transcurso del Mundial.
# Específicamente, buscaremos entender si se muestran más tarjetas según 
# se avanza hacia las fases finales del torneo.

st.title("Análisis 3: Impacto Arbitral")


# APARTADO 7: DISTRIBUCIÓN DE TARJETAS POR PARTIDO EN CADA RONDA

# Para este apartado, la herramienta analítica ideal es un diagrama de caja (box plot).
# Nos permitirá observar no solo la media o mediana de tarjetas por ronda,
# sino también la dispersión de los datos (el rango intercuartílico) y 
# detectar posibles valores atípicos (partidos extremadamente violentos).

st.subheader("Apartado 7: Distribución de tarjetas por ronda")

# 1. AISLAMIENTO Y PREPARACIÓN DE LOS DATOS DE TARJETAS
# Nos dirigimos a nuestro DataFrame general de eventos.
# Conservamos únicamente las filas cuyo tipo de evento corresponda a amonestaciones.
# Usamos el método isin() para filtrar tanto las tarjetas amarillas (Yellow Card)
# como las expulsiones directas o por doble amarilla (Red Card).
# Se descartan por completo los goles, asistencias, o revisiones del VAR.
tarjetas_eventos = eventos[
    eventos["tipo_evento"].isin(["Yellow Card", "Red Card"])
]

# Ahora necesitamos saber cuántas tarjetas hubo agrupadas por partido.
# Agrupamos por la columna 'index_partido' usando groupby().
# size() nos devuelve el conteo total de filas (es decir, total de tarjetas) por cada grupo.
# reset_index() convierte la Serie resultante de vuelta a un DataFrame manejable,
# y aprovechamos para darle el nombre "total_tarjetas" a la nueva columna contadora.
tarjetas_por_partido = (
    tarjetas_eventos.groupby("index_partido")
    .size()
    .reset_index(name="total_tarjetas")
)

# Para poder agrupar por rondas, necesitamos cruzar estos datos con la tabla de partidos.
# Realizamos un LEFT JOIN usando la función merge() de Pandas.
# La clave de cruce (on) será 'index_partido'.
# Usamos how="left" para conservar todos los partidos registrados originalmente.
partidos_tarjetas = partidos.merge(
    tarjetas_por_partido,
    on="index_partido",
    how="left"
)

# IMPORTANTE: Al hacer el cruce anterior (merge), si en un partido no hubo NINGUNA tarjeta,
# el conteo no existe, por lo que Pandas rellenará esa celda con un valor nulo (NaN).
# Tenemos que corregir esto para que el análisis estadístico del boxplot sea real.
# Utilizamos fillna(0) para sustituir esos vacíos por un cero numérico.
partidos_tarjetas["total_tarjetas"] = (
    partidos_tarjetas["total_tarjetas"].fillna(0)
)

# Para mejorar la experiencia interactiva del gráfico, vamos a crear un texto descriptivo.
# Concatenamos la selección local, la palabra "vs" y la selección visitante.
# Así, al pasar el ratón, el usuario leerá "Spain vs Germany" en lugar de ver solo IDs.
partidos_tarjetas["nombre_enfrentamiento"] = (
    partidos_tarjetas["seleccion_local"] + " vs " + partidos_tarjetas["seleccion_visitante"]
)

# 2. CONFIGURACIÓN Y CREACIÓN DEL DIAGRAMA DE CAJA (BOX PLOT)
# Si no ordenamos las rondas manualmente, Plotly las dibujará en orden alfabético.
# Esto destrozaría la narrativa temporal del análisis (Fase de grupos -> Final).
# Definimos una lista explícita con el orden cronológico estricto del torneo.
orden_rondas = [
    "Group Stage", "Round of 32", "Round of 16",
    "Quarter-finals", "Semi-finals", "Third-place match", "Final"
]

# Construimos el diagrama de caja utilizando px.box().
# En el eje X colocamos la ronda del torneo (variable categórica temporal).
# En el eje Y colocamos el total de tarjetas calculado (variable numérica continua).
# El parámetro fundamental aquí es points="all". Esto instruye a Plotly a que,
# además de dibujar la caja estadística, dibuje un punto por cada partido individual
# superpuesto al lado de la caja. Esto permite identificar partidos concretos.
fig_box = px.box(
    partidos_tarjetas,
    x="ronda",
    y="total_tarjetas",
    points="all",
    hover_data=["nombre_enfrentamiento", "arbitro_partido"],
    title="Distribución de Tarjetas por Ronda",
    labels={
        "ronda": "Ronda del Torneo",
        "total_tarjetas": "Número total de tarjetas"
    },
    category_orders={"ronda": orden_rondas} # Aplicamos aquí nuestra ordenación manual.
)

# Mandamos a renderizar el gráfico a la aplicación web.
st.plotly_chart(fig_box, use_container_width=True)


# ANÁLISIS 3: IMPACTO ARBITRAL
# APARTADO 8: ÍNDICE DE INTERVENCIÓN ARBITRAL

# En este último apartado, vamos a intentar medir estadísticamente el grado
# de protagonismo que tiene cada árbitro en los partidos que dirige.
# Calcularemos un "Índice de Intervención" que sumará puntos en función
# de las decisiones arbitrales tomadas durante el tiempo reglamentario.
# Finalmente, representaremos cada partido y la media de cada colegiado.

st.subheader("Apartado 8: Índice de Intervención Arbitral")

# 1. CONSTRUCCIÓN DE LA LÓGICA DE PUNTUACIÓN (ÍNDICE ARBITRAL)
# Definimos una función personalizada de Python para asignar los puntos.
# Las reglas de ponderación vienen dadas por los requerimientos del enunciado:
# - Tarjeta amarilla: suma 1 punto.
# - Tarjeta roja: suma 3 puntos (es una decisión de gran impacto).
# - Revisión de VAR: suma 1 punto (interrumpe el flujo normal).
# - Gol: suma 0.2 puntos (es un evento del juego, pero el árbitro lo convalida).
def calcular_puntos_arbitro(tipo):
    if tipo == "Yellow Card":
        return 1.0
    elif tipo == "Red Card":
        return 3.0
    elif tipo == "VAR Review":
        return 1.0
    elif tipo == "Goal":
        return 0.2
    
    # Cualquier otro tipo de evento no especificado en las reglas (ej. sustituciones)
    # no suma puntos al índice de intervención arbitral.
    return 0.0

# Mapeamos la función sobre toda la columna 'tipo_evento' del DataFrame de eventos.
# El método apply() ejecutará nuestra función fila por fila de forma iterativa.
# Guardamos los resultados calculados en una nueva columna llamada "puntos_arbitro".
eventos["puntos_arbitro"] = eventos["tipo_evento"].apply(
    calcular_puntos_arbitro
)

# Ahora procedemos a agregar y sumarcar los datos por partido.
# Agrupamos los eventos bajo su 'index_partido' correspondiente.
# Seleccionamos nuestra nueva columna de puntos y le aplicamos la función sum().
# reset_index() transformará esto de nuevo en un DataFrame bidimensional.
indice_por_partido = (
    eventos.groupby("index_partido")["puntos_arbitro"]
    .sum()
    .reset_index(name="indice_partido")
)

# Cruzamos los resultados matemáticos con los datos nominales de los partidos
# para saber qué árbitro corresponde a cada índice calculado.
partidos_indice = partidos.merge(
    indice_por_partido,
    on="index_partido",
    how="left"
)

# Limpieza de datos: si un partido fue tan aburrido que no tuvo ningún evento
# de los puntuables, su índice en el merge será nulo. Lo rellenamos con 0.
partidos_indice["indice_partido"] = partidos_indice["indice_partido"].fillna(0)

# Preparamos el texto de enfrentamiento que usaremos en la herramienta interactiva (hover).
partidos_indice["nombre_enfrentamiento"] = (
    partidos_indice["seleccion_local"] + " vs " + partidos_indice["seleccion_visitante"]
)

# 2. ARQUITECTURA DE LA INTERFAZ DE FILTROS PARA EL USUARIO
# Creamos dos columnas simétricas para colocar los controles de mando de la aplicación.
col3, col4 = st.columns(2)

with col3:
    # Selector de rondas. Extraemos los valores únicos, los ordenamos
    # y los metemos en un selectbox añadiendo la opción global "Todas".
    ronda_arb = st.selectbox(
        "Filtra por Ronda (Arbitraje):",
        ["Todas"] + sorted(partidos_indice["ronda"].astype(str).unique())
    )
    
with col4:
    # Para el selector de selecciones hay una complicación técnica:
    # Un país puede haber jugado como local o como visitante.
    # Para obtener la lista completa y sin duplicados de todos los países participantes,
    # extraemos los valores únicos de local, los extraemos de visitante,
    # convertimos ambas listas en conjuntos (set) y calculamos su unión lógica (|).
    # Finalmente lo convertimos a lista plana y lo ordenamos alfabéticamente.
    selecciones_arb = sorted(list(
        set(partidos_indice["seleccion_local"].dropna()) | 
        set(partidos_indice["seleccion_visitante"].dropna())
    ))
    
    # Renderizamos el selector.
    sel_arb = st.selectbox(
        "Filtra por Selección (Arbitraje):",
        ["Todas"] + selecciones_arb
    )

# 3. EJECUCIÓN DEL FILTRADO EN MEMORIA
# Realizamos una copia profunda del DataFrame para aplicar los filtros
# sin corromper los datos originales que podríamos necesitar después.
partidos_filtrados_arb = partidos_indice.copy()

# Si se ha seleccionado una ronda específica, machacamos el DataFrame 
# filtrando por dicha ronda.
if ronda_arb != "Todas":
    partidos_filtrados_arb = partidos_filtrados_arb[
        partidos_filtrados_arb["ronda"] == ronda_arb
    ]
    
# Si se ha seleccionado un país específico, tenemos que comprobar si
# ese país jugó en la columna de locales o en la de visitantes.
# Utilizamos el operador lógico OR (|) dentro de los corchetes de Pandas.
if sel_arb != "Todas":
    partidos_filtrados_arb = partidos_filtrados_arb[
        (partidos_filtrados_arb["seleccion_local"] == sel_arb) | 
        (partidos_filtrados_arb["seleccion_visitante"] == sel_arb)
    ]

# 4. CÁLCULOS FINALES Y RENDERIZADO DEL GRÁFICO DE DISPERSIÓN
# Prevenimos el colapso de la aplicación si el filtrado resulta en un DataFrame vacío.
if partidos_filtrados_arb.empty:
    st.warning("No hay partidos con esos filtros. Por favor, prueba otra combinación.")
else:
    # Necesitamos calcular la media de intervención de cada árbitro.
    # Atención: lo hacemos DESPUÉS de aplicar los filtros del usuario,
    # de forma que la media se recalcule dinámicamente si filtramos por "Cuartos de final".
    media_arbitros = (
        partidos_filtrados_arb.groupby("arbitro_partido")["indice_partido"]
        .mean()
        .reset_index(name="indice_medio")
    )
    
    # Anexamos este nuevo cálculo de la media al DataFrame principal 
    # utilizando el nombre del árbitro como clave de cruce (on).
    # Lo utilizaremos para darle color a los puntos del gráfico posteriormente.
    partidos_filtrados_arb = partidos_filtrados_arb.merge(
        media_arbitros,
        on="arbitro_partido"
    )

    # Ordenamos el DataFrame entero basándonos en la media que acabamos de calcular.
    # Al ordenar de forma descendente (ascending=False), garantizamos que, en el gráfico,
    # el árbitro más tarjetero o intervencionista aparezca en lo más alto del eje vertical.
    partidos_filtrados_arb = partidos_filtrados_arb.sort_values(
        "indice_medio",
        ascending=False
    )

    # Construimos un gráfico de dispersión (scatter plot) muy particular.
    # En lugar de enfrentar dos variables continuas, enfrentamos el Índice (continuo)
    # contra el Nombre del Árbitro (categórico). Esto creará un "dot plot".
    # Cada punto representado en la pantalla es un único partido.
    # El color ("indice_medio") sirve como un mapa de calor visual: los árbitros
    # con mayor media tendrán colores más cálidos o intensos.
    fig_arbitros = px.scatter(
        partidos_filtrados_arb,
        x="indice_partido",
        y="arbitro_partido",
        color="indice_medio",
        hover_data=["nombre_enfrentamiento", "ronda"],
        title="Índice de Intervención por Árbitro y Partido",
        labels={
            "indice_partido": "Índice del Partido (Puntos de intervención)",
            "arbitro_partido": "Nombre del Colegiado",
            "indice_medio": "Media de Intervención"
        }
    )
    
    # Personalización fina de las trazas del gráfico.
    # Aumentamos el tamaño estático del punto (size=12) porque no lo estamos
    # utilizando para mapear ninguna otra variable. 
    # Reducimos un poco la opacidad (0.8) para que, si un árbitro ha pitado dos
    # partidos con el mismo índice, se vea la superposición.
    # Añadimos un borde gris oscuro (DarkSlateGrey) a cada punto para definir sus contornos.
    fig_arbitros.update_traces(
        marker=dict(size=12, opacity=0.8, line=dict(width=1, color="DarkSlateGrey"))
    )
    
    # Fijamos la altura del lienzo (canvas) en 600 píxeles para asegurar 
    # de que haya espacio suficiente si la lista de colegiados es muy larga.
    fig_arbitros.update_layout(height=600)
    
    # Último paso: imprimir la figura en la aplicación web del usuario.
    st.plotly_chart(fig_arbitros, use_container_width=True)