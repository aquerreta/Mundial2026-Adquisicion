import pandas as pd
import numpy as np
import re
import matplotlib.pyplot as plt
from sklearn.linear_model import LinearRegression


# Lo primero que hacemos es importar todos los ficheros y guardarlos en variables que utilizaremos más tarde.

df_2001eurocopa_fem_stats = pd.read_csv("2001eurocopa_fem_stats.csv")
df_2026match_lineups = pd.read_csv("2026match_lineups.csv", sep=";")
df_2026match_register = pd.read_csv("2026match_register.csv", sep=";")
df_2026nationalteams = pd.read_csv("2026nationalteams.csv")
df_2026player_stats = pd.read_csv("2026player_stats.csv", sep=";")
df_2026squads_and_players = pd.read_csv("2026squads_and_players.csv", sep=";")
df_index_referees = pd.read_csv("index_referees.csv", sep=";")
df_matches_mundial202 = pd.read_csv("matches_mundial202.csv")
df_matches_mundial2026 = pd.read_csv("matches_mundial2026.csv", sep=";")
df_tournament_stages = pd.read_csv("tournament_stages.csv")
df_worldcup_venues = pd.read_csv("worldcup_venues.csv", sep=";")


nombres_ficheros = ["2001eurocopa_fem_stats", "2026match_lineups", "2026match_register", "2026nationalteams", "2026player_stats", "2026squads_and_players", "index_referees", "matches_mundial202", "matches_mundial2026", "tournament_stages", "worldcup_venues"]

ficheros = [df_2001eurocopa_fem_stats, df_2026match_lineups, df_2026match_register, df_2026nationalteams, df_2026player_stats, df_2026squads_and_players, df_index_referees, df_matches_mundial202, df_matches_mundial2026, df_tournament_stages, df_worldcup_venues]


contador = 0

for fichero in nombres_ficheros:
    print(f"Los datos del fichero {fichero} son los siguientes.")
    print("------------------------------")
    print(ficheros[contador].head(10))
    print("------------------------------")
    ficheros[contador].info()
    print("------------------------------")
    print(ficheros[contador].describe())
    print("------------------------------")
    print(ficheros[contador].shape)
    print("<><><><><><><><><><><><><><><><>")

    contador += 1


# Partimos del DataFrame de partidos.
partidos = df_matches_mundial2026.copy()


# Añadimos la ronda.
partidos = pd.merge(
    partidos,
    df_tournament_stages[["stage_id", "stage_name"]],
    on="stage_id",
    how="left"
)


# Añadimos el estadio.
partidos = pd.merge(
    partidos,
    df_worldcup_venues[["venue_id", "stadium_name"]],
    on="venue_id",
    how="left"
)


# Añadimos la ciudad del partido.
partidos = pd.merge(
    partidos,
    df_worldcup_venues[["venue_id", "city"]],
    on="venue_id",
    how="left"
)


# Añadimos el país del partido.
partidos = pd.merge(
    partidos,
    df_worldcup_venues[["venue_id", "country"]],
    on="venue_id",
    how="left"
)


# Añadimos la selección local.
partidos = pd.merge(
    partidos,
    df_2026nationalteams[["team_id", "team_name"]],
    left_on="home_team_id",
    right_on="team_id",
    how="left"
)

partidos.rename(
    columns={"team_name": "seleccion_local"},
    inplace=True
)

partidos.drop(columns=["team_id"], inplace=True)


# Añadimos la selección visitante.
partidos = pd.merge(
    partidos,
    df_2026nationalteams[["team_id", "team_name"]],
    left_on="away_team_id",
    right_on="team_id",
    how="left"
)

partidos.rename(
    columns={"team_name": "seleccion_visitante"},
    inplace=True
)

partidos.drop(columns=["team_id"], inplace=True)


# Añadimos el árbitro.
partidos = pd.merge(
    partidos,
    df_index_referees[["referee_id", "name"]],
    on="referee_id",
    how="left"
)


# Renombramos las columnas que ya tenemos.
partidos.rename(columns={
    "date": "fecha_partido",
    "stage_name": "ronda",
    "stadium_name": "estadio",
    "city": "ciudad_partido",
    "country": "pais_partido",
    "home_score": "marcador_local",
    "away_score": "marcador_visitante",
    "home_penalty_score": "penalty_local",
    "away_penalty_score": "penalty_visitante",
    "name": "arbitro_partido"
}, inplace=True)


# Creamos la columna prórroga.
partidos["prorroga"] = partidos["result_type"].apply(
    lambda x: "SI" if x in ["AET", "Penalties"] else "NO"
)


# Si no hay penaltis, ponemos 0.
partidos["penalty_local"] = partidos["penalty_local"].fillna(0)
partidos["penalty_visitante"] = partidos["penalty_visitante"].fillna(0)


# Nos quedamos solo con las columnas que nos piden.
columnas_buenas = [
    "match_id",
    "fecha_partido",
    "ronda",
    "estadio",
    "ciudad_partido",
    "pais_partido",
    "seleccion_local",
    "seleccion_visitante",
    "marcador_local",
    "marcador_visitante",
    "prorroga",
    "penalty_local",
    "penalty_visitante",
    "arbitro_partido"
]

partidos = partidos[columnas_buenas]


# Antes de acabar, nos piden que index_partido funcione como índice, por lo que hacemos lo siguiente.
partidos.rename(columns={"match_id": "index_partido"}, inplace=True)
partidos.set_index("index_partido", inplace=True)


### Hasta aquí hemos creado el DataFrame partidos con toda la información necesaria, siguiendo los nombres requeridos.


# Ahora hacemos el segundo DataFrame: eventos.
# En el DataFrame de eventos nos piden las siguientes 5 columnas.
# Las columnas son minuto_evento, index_partido, nombre_jugador, tipo_evento y seleccion_evento.
# El fichero CSV que más información contiene al respecto es match_register, por lo que utilizaremos una copia de este.

eventos = df_2026match_register.copy()

# Nos fijamos en las columnas del fichero y vemos que tenemos que hacer 2 merge: uno utilizando player_id y otro utilizando team_id.
eventos = pd.merge(eventos, df_2026squads_and_players[["player_id", "player_name"]], on="player_id", how="left")
eventos = pd.merge(eventos, df_2026nationalteams[["team_id", "team_name"]], on="team_id", how="left")

eventos.rename(columns={
    "minute": "minuto_evento",
    "match_id": "index_partido",
    "player_name": "nombre_jugador",
    "event_type": "tipo_evento",
    "team_name": "seleccion_evento"
}, inplace=True)


columnas_usar = ["event_id", "minuto_evento", "index_partido", "nombre_jugador", "tipo_evento", "seleccion_evento"]

eventos = eventos[columnas_usar]

eventos.rename(columns={"event_id": "index_evento"}, inplace=True)
eventos.set_index("index_evento", inplace=True)


# Ahora vamos a crear el DataFrame jugadores. En este caso, tenemos que tener las siguientes columnas.
# Las columnas son seleccion_nacional, club_jugador, partidos_seleccion, posicion, valor_mercado y partidos_jugados.
# También necesitamos minutos_jugados, goles, asistencias, tiros, tarjetas_amarillas, tarjetas_rojas, paradas, goles_concedidos y calificacion_media.
# Para ello, vamos a utilizar 2 ficheros, los dos que tratan datos referentes a futbolistas de forma individual.

jugadores = df_2026player_stats.copy()

# Lo primero es ver que los nombres en este DataFrame están mal, así que quitamos esa columna y llevamos los nombres correctos desde el otro DataFrame.
jugadores = jugadores.drop(columns=["player_name"])

# Añadimos los nombres de los jugadores.
jugadores = pd.merge(jugadores, df_2026squads_and_players[["player_id", "player_name"]],on="player_id", how="left")


# Comprobamos los nombres anómalos que aparecen únicamente como "Mc".
print(jugadores[jugadores["player_name"] == "Mc"][["player_id", "player_name"]])

# Corregimos manualmente esos nombres utilizando el player_id.
jugadores.loc[jugadores["player_id"] == 290, "player_name"] = "Scott McTominay"
jugadores.loc[jugadores["player_id"] == 293, "player_name"] = "John McGuinn"
jugadores.loc[jugadores["player_id"] == 309, "player_name"] = "Kenny McLean"
jugadores.loc[jugadores["player_id"] == 312, "player_name"] = "Scott McKenna"
jugadores.loc[jugadores["player_id"] == 320, "player_name"] = "Weston McKennie"
jugadores.loc[jugadores["player_id"] == 334, "player_name"] = "Mark McKenzie"
jugadores.loc[jugadores["player_id"] == 722, "player_name"] = "Callum McCowatt"


# Añadimos la selección nacional.
jugadores = pd.merge(jugadores, df_2026nationalteams[["team_id", "team_name"]], on="team_id", how="left")

# Añadimos el club del jugador.
jugadores = pd.merge(jugadores, df_2026squads_and_players[["player_id", "club_team"]],on="player_id", how="left")

# Añadimos los partidos disputados con la selección.
jugadores = pd.merge(jugadores, df_2026squads_and_players[["player_id", "caps"]],on="player_id", how="left")

# Añadimos el valor de mercado.
jugadores = pd.merge(jugadores, df_2026squads_and_players[["player_id", "market_value_eur"]],on="player_id", how="left")


jugadores.rename(columns={
    "player_name": "nombre_jugador",
    "team_name": "seleccion_nacional",
    "club_team": "club_jugador",
    "caps": "partidos_seleccion",
    "position": "posicion",
    "market_value_eur": "valor_mercado",
    "matches_played": "partidos_jugados",
    "minutes_played": "minutos_jugados",
    "goals": "goles",
    "assists": "asistencias",
    "shots": "tiros",
    "yellow_cards": "tarjetas_amarillas",
    "red_cards": "tarjetas_rojas",
    "saves": "paradas",
    "goals_conceded": "goles_concedidos",
    "average_rating": "calificacion_media"
}, inplace=True)

columnas_finales = ["nombre_jugador", "seleccion_nacional", "club_jugador", "partidos_seleccion",
                    "posicion", "valor_mercado", "partidos_jugados", "minutos_jugados", "goles",
                    "asistencias", "tiros", "tarjetas_amarillas", "tarjetas_rojas", "paradas",
                    "goles_concedidos", "calificacion_media"]

jugadores = jugadores[columnas_finales]

jugadores.set_index("nombre_jugador", inplace=True)


# Empezamos con el DataFrame partidos.

partidos.info()


print(partidos["penalty_local"])

# Como se puede observar, las columnas de los penaltis tienen tipo float64 y necesitamos que sean enteras.
# Como los valores nulos de estas columnas ya se han sustituido por 0, podemos convertirlas a Int64.

partidos["penalty_local"] = partidos["penalty_local"].astype("Int64")
partidos["penalty_visitante"] = partidos["penalty_visitante"].astype("Int64")


eventos.info()

eventos["minuto_evento"]  # Convertir a Int64.
eventos["index_partido"]  # Convertir a Int64.

eventos["minuto_evento"] = eventos["minuto_evento"].astype("Int64")
eventos["index_partido"] = eventos["index_partido"].astype("Int64")

eventos.info()


jugadores.info()

print("""Aquí tenemos que estar pendientes de cambiar únicamente algunos tipos. Se nos dice que, a excepción de la calificación media, todos
son valores numéricos, por lo que las columnas estadísticas que deben contener números enteros las convertiremos en tipo Int64.""")


columnas_formatear = ["goles", "asistencias", "tiros", "tarjetas_amarillas", "tarjetas_rojas", "paradas", "goles_concedidos"]

for c in columnas_formatear:
    jugadores[c] = jugadores[c].astype("Int64")


jugadores.info()


# Generamos los histogramas del DataFrame partidos.

columnas_para_histograma = partidos.select_dtypes(include="number")

for c in columnas_para_histograma:
    plt.hist(partidos[c], bins="auto")
    plt.title(f"Histograma de {c}")
    plt.xlabel(f"{c}")
    plt.ylabel("Valores obtenidos")
    plt.show()


print("Ahora hacemos lo mismo, pero con el DataFrame eventos.")

col_eventos_hist = eventos.select_dtypes(include="number")

for c in col_eventos_hist:
    plt.hist(eventos[c], bins="auto")
    plt.title(f"Histograma de {c}")
    plt.xlabel(f"{c}")
    plt.ylabel("Valores obtenidos")
    plt.show()


print("Finalmente, lo hacemos con el DataFrame jugadores.")

col_jugadores_hist = jugadores.select_dtypes(include="number")

for c in col_jugadores_hist:
    plt.hist(jugadores[c], bins="auto")
    plt.title(f"Histograma de {c}")
    plt.xlabel(f"{c}")
    plt.ylabel("Valores obtenidos")
    plt.show()


print(partidos.describe())
print(eventos.describe())
print(jugadores.describe())


# Primero analizamos el DataFrame partidos.

# Miramos si tiene duplicados.
partidos.duplicated().sum()

# En caso de tenerlos, los eliminaremos.
partidos.drop_duplicates(inplace=True)


# Miramos ahora el tratamiento de los nulos.
partidos.isnull().sum()


# Podemos observar que la única columna que posee valores nulos es arbitro_partido.
# Esto indica que falta el nombre del árbitro, por lo que lo sustituiremos por "Desconocido".

partidos["arbitro_partido"] = partidos["arbitro_partido"].fillna("Desconocido")


print("""En cuanto a los datos anómalos, podemos destacar lo siguiente.
En las columnas numéricas encontramos valores de penalty_local y penalty_visitante como 20, 30 o 40, que no son normales como número de penaltis anotados.

En cuanto a las columnas categóricas, utilizaremos un bucle for para analizar si tienen lugar inconsistencias en los datos, como palabras mal escritas o una misma categoría escrita de formas distintas.""")

for columna in partidos.select_dtypes(include=["object", "string"]).columns:
    print("\n", columna)
    print(partidos[columna].value_counts())


print("""Hemos podido observar que nos encontramos ante dos situaciones distintas.
- Distintas formas de escribir la fecha. Esto será tratado más adelante, ya que hay un apartado dedicado a ello.
- Distintas formas de nombrar el país USA. Esto lo tratamos ahora.""")

partidos["pais_partido"] = partidos["pais_partido"].replace("usa", "USA")


print("""Analizando más a fondo los valores de los penaltis, nos fijamos en que estos datos se dan en casos en los que ha habido una tanda de penaltis.
Valores como 20, 30 o 40 no quieren decir que se hayan anotado veinte, treinta o cuarenta penaltis. Lo lógico es que los datos estén multiplicados por 10.
Por tanto, cogeremos los valores superiores o iguales a 10 y los dividiremos entre 10, de forma que recuperemos valores como 2, 3 o 4.""")


partidos.loc[partidos["penalty_local"] >= 10, "penalty_local"] = partidos.loc[partidos["penalty_local"] >= 10, "penalty_local"] // 10
partidos.loc[partidos["penalty_visitante"] >= 10, "penalty_visitante"] = partidos.loc[partidos["penalty_visitante"] >= 10, "penalty_visitante"] // 10

# Aquí lo que decimos es que, dentro de partidos, cogemos las filas donde penalty_local o penalty_visitante sea mayor o igual que 10.
# Dentro de esas filas, seleccionamos la columna correspondiente y dividimos su valor entre 10.


# Ahora analizamos el DataFrame eventos.

# Miramos si tiene duplicados.
eventos.reset_index().duplicated().sum()

eventos = eventos.reset_index().drop_duplicates().set_index("index_evento")

# Esto es súper importante. Esto tiene su porqué. Nuestro código no tiene en cuenta index_evento porque es el índice. Esto puede hacer que pandas considere iguales
# dos eventos que tienen datos idénticos, pero index_evento diferente. 

eventos.isna().sum()

print("""Podemos observar que tenemos valores nulos en minuto_evento y también algunos registros con index_partido, nombre_jugador o tipo_evento nulos.
Tenemos que ver cómo tratamos cada uno de estos casos.""")

eventos.isnull()


print("""Aquí tenemos que hacer varias cosas distintas.
Los nulos de minuto_evento se mantienen, porque el enunciado indica que debemos imputarlos más adelante mediante interpolación.
En los ficheros originales también aparecen algunos registros incompletos que no tienen partido, jugador o tipo de evento asociado.
Como esos registros no contienen la información mínima necesaria para identificar un evento, los eliminamos.
Es importante darse cuenta de que no estamos eliminando los eventos cuyo único problema es minuto_evento. Esos se conservan para imputarlos posteriormente.""")

# Eliminamos únicamente los registros a los que les faltan datos esenciales del evento.
eventos = eventos.dropna(subset=["index_partido", "nombre_jugador", "tipo_evento"])


# Ahora analizamos los valores anómalos.
print("""Podemos observar casos en los que minuto_evento toma valores como 301, 350, 420, 500 o 999, que son completamente imposibles.
El propio enunciado reserva un apartado específico para tratar estos minutos anómalos, por lo que los eliminaremos en el siguiente apartado.""")

for columna in eventos.columns:
    print("\n")
    print(eventos[columna].value_counts())


print("También encontramos una doble escritura del mismo tipo de evento: VAR Review y Review VAR.")


# Ahora utilizamos el DataFrame jugadores.

# Miramos si tiene duplicados.
jugadores.duplicated().sum()

# En caso de tenerlos, los eliminamos.
jugadores.drop_duplicates(inplace=True)

jugadores.duplicated().sum()


# Ahora miramos los nulos.
jugadores.isnull().sum()

print("""Como se puede observar, hay 3 tipos de nulos distintos.
- Valor de mercado. Estos no los tocamos todavía, ya que posteriormente los imputaremos mediante la media de la selección.
- Calificación media. Estos tampoco los tocamos todavía, ya que posteriormente los imputaremos mediante regresión.
- Variables estadísticas. En estos casos, los valores ausentes representan que no se ha registrado esa acción para el jugador, por lo que los sustituiremos por 0.""")


jugadores["goles"] = jugadores["goles"].fillna(0)
jugadores["asistencias"] = jugadores["asistencias"].fillna(0)
jugadores["tiros"] = jugadores["tiros"].fillna(0)
jugadores["tarjetas_amarillas"] = jugadores["tarjetas_amarillas"].fillna(0)
jugadores["tarjetas_rojas"] = jugadores["tarjetas_rojas"].fillna(0)
jugadores["paradas"] = jugadores["paradas"].fillna(0)
jugadores["goles_concedidos"] = jugadores["goles_concedidos"].fillna(0)


# Analizamos los datos anómalos.

for columna in jugadores.columns:
    print("\n")
    print(jugadores[columna].value_counts())


print("""Aquí nos encontramos con situaciones delicadas. Tenemos dos casos claros de anomalías en columnas de texto.
Primero, encontramos algunos nombres de jugadores mal escritos. En segundo lugar, encontramos algunos nombres de clubes mal escritos.
Corregiremos aquellos casos en los que podemos identificar con seguridad el valor correcto.""")

# Cambiamos los clubes que conocemos.
jugadores["club_jugador"] = jugadores["club_jugador"].replace({
    "Be ş ikta ş  JK": "Beşiktaş JK",
    "Pogo ń  Szczecin": "Pogoń Szczecin"
})

# Cambiamos el nombre que conocemos.
jugadores.rename(index={"RAMOSGonçalo Goncalo": "Gonçalo Ramos"}, inplace=True)


# Primeramente, eliminamos los minutos anómalos.

columna_minuto_evento = eventos["minuto_evento"]

for minuto in columna_minuto_evento.dropna():
    if 121 < minuto or minuto < 0:
        eventos.drop(eventos[eventos["minuto_evento"] == minuto].index, inplace=True)
print(eventos["minuto_evento"].isnull().sum())

# Aquí lo que estamos haciendo es que, para cada minuto en la columna buscada, si es mayor que 121 o menor que 0, lo quitamos.
# En el drop hacemos que mire todos los minutos y los compare con minuto. Esto es necesario para poder seleccionar filas.
# Lo que hace es coger la fila que tiene ese minuto y quitarle el índice, eliminándolo de raíz.


# Por otra parte, vamos a sintetizar el nombre de VAR Review y Review VAR.

eventos["tipo_evento"] = eventos["tipo_evento"].replace("Review VAR", "VAR Review")

# Aquí no usamos rename porque queremos cambiar datos almacenados en las filas, no etiquetas de columnas.


# A la hora de analizar las fechas, nos tenemos que dar cuenta de que no hay una sola forma de escribirlas, sino que encontramos más de ocho formatos distintos.
# Por tanto, lo ideal es identificar los patrones que sigue cada una de ellas.
# La mejor forma de empezar es analizar la columna fecha_partido para observar todos los estilos.

print(partidos["fecha_partido"].to_string())


# Ejemplo de fecha con barras en formato día/mes/año: 11/06/2026.
patron1 = r"^\d{2}/\d{2}/\d{4}$"

# Ejemplo de fecha con el mes completo en inglés: 12 June 2026.
patron2 = r"^\d{1,2}\s\w+\s\d{4}$"

# Ejemplo de fecha con el mes al principio: June 13, 2026.
patron3 = r"^\w+\s\d{1,2},\s\d{4}$"

# Ejemplo de fecha con mes abreviado y año de dos cifras: 13-jun-26.
patron4 = r"^\d{1,2}-\w+-\d{2}$"

# Ejemplo de fecha con hora en formato ISO: 2026-06-13T19:00:00Z.
patron5 = r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z$"

# Ejemplo de fecha separada mediante puntos: 14.06.2026.
patron6 = r"^\d{2}\.\d{2}\.\d{4}$"

# Ejemplo de fecha con mes abreviado al principio: Jun 14 2026.
patron7 = r"^\w+\s\d{1,2}\s\d{4}$"

# Ejemplo de fecha con los ocho dígitos unidos: 20260614.
patron8 = r"^\d{8}$"

# Ejemplo de fecha escrita en español: 14 de junio de 2026.
patron9 = r"^\d{1,2}\s\w{2}\s\w{1,12}\s\w{2}\s\d{4}$"

# Ejemplo de fecha en formato mes-día-año: 06-15-2026.
patron10 = r"^\d{2}-\d{2}-\d{4}$"


# Como sabemos que vamos a tener que transformar las palabras a números, lo más cómodo es crear un diccionario que nos permita hacerlo rápidamente.
meses = {
    "january": "01",
    "february": "02",
    "march": "03",
    "april": "04",
    "may": "05",
    "june": "06",
    "july": "07",
    "august": "08",
    "september": "09",
    "october": "10",
    "november": "11",
    "december": "12",

    "jan": "01",
    "feb": "02",
    "mar": "03",
    "apr": "04",
    "jun": "06",
    "jul": "07",
    "aug": "08",
    "sep": "09",
    "oct": "10",
    "nov": "11",
    "dec": "12",

    "enero": "01",
    "febrero": "02",
    "marzo": "03",
    "abril": "04",
    "mayo": "05",
    "junio": "06",
    "julio": "07",
    "agosto": "08",
    "septiembre": "09",
    "octubre": "10",
    "noviembre": "11",
    "diciembre": "12"
}

fechas_nuevas = []

for fecha in partidos["fecha_partido"]:
    if fecha == "06/12/2026":
        fecha = "12/06/2026"

    elif fecha == "07/04/2026":
        fecha = "04/07/2026"

    elif fecha == "07/11/2026":
        fecha = "11/07/2026"

    elif re.fullmatch(patron1, fecha):
        print("Ya cumple el patrón deseado.")

    elif re.fullmatch(patron2, fecha):
        fecha = re.sub(r"\s", r"/", fecha)
        palabra = re.search(r"[A-Za-z]+", fecha).group()  # El método group nos da la palabra concreta encontrada.
        fecha = re.sub(palabra, meses[palabra.lower()], fecha)

    elif re.fullmatch(patron3, fecha):
        fecha = re.sub(r",", r"", fecha)
        fecha = re.sub(r"\s", r"/", fecha)
        palabra = re.search(r"[A-Za-z]+", fecha).group()
        fecha = re.sub(palabra, meses[palabra.lower()], fecha)
        fecha = re.sub(r"(\d{2})/(\d{2})/(\d{4})", r"\2/\1/\3", fecha)

    elif re.fullmatch(patron4, fecha):
        fecha = re.sub(r"-", r"/", fecha)
        palabra = re.search(r"[A-Za-z]+", fecha).group()
        fecha = re.sub(palabra, meses[palabra.lower()], fecha)
        fecha = re.sub(r"/(\d{2})$", r"/20\1", fecha)

    elif re.fullmatch(patron5, fecha):
        fecha = re.sub(r"T.*", r"", fecha)
        fecha = re.sub(r"-", r"/", fecha)
        fecha = re.sub(r"(\d{4})/(\d{2})/(\d{2})", r"\3/\2/\1", fecha)

    elif re.fullmatch(patron6, fecha):
        fecha = re.sub(r"\.", r"/", fecha)

    elif re.fullmatch(patron7, fecha):
        fecha = re.sub(r"\s", r"/", fecha)
        palabra = re.search(r"[A-Za-z]+", fecha).group()
        fecha = re.sub(palabra, meses[palabra.lower()], fecha)
        fecha = re.sub(r"(\d{2})/(\d{2})/(\d{4})", r"\2/\1/\3", fecha)

    elif re.fullmatch(patron8, fecha):
        fecha = re.sub(r"(\d{4})(\d{2})(\d{2})", r"\3/\2/\1", fecha)

    elif re.fullmatch(patron9, fecha):
        fecha = re.sub("de", r"", fecha)
        fecha = re.sub(r"\s+", r"/", fecha)
        palabra = re.search(r"[A-Za-z]+", fecha).group()
        fecha = re.sub(palabra, meses[palabra.lower()], fecha)

    elif re.fullmatch(patron10, fecha):
        fecha = re.sub(r"-", r"/", fecha)
        fecha = re.sub(r"(\d{2})/(\d{2})/(\d{4})", r"\2/\1/\3", fecha)

    else:
        print(f"Formato no reconocido: {fecha}.")

    fechas_nuevas.append(fecha)


partidos["fecha_partido"] = fechas_nuevas
partidos["fecha_partido"] = pd.to_datetime(partidos["fecha_partido"], format="%d/%m/%Y")
# Esto le dice a pandas: estas cadenas están bien formateadas. Guárdalas como fechas de verdad.

print(fechas_nuevas)


# Lo que vamos a hacer es utilizar el método groupby. Como ya sabemos, este método agrupa filas que tienen algo en común.

media_por_seleccion = jugadores.groupby("seleccion_nacional")["valor_mercado"].mean()
print(media_por_seleccion)

# Ahora que ya tenemos la media de cada selección, rellenamos los nulos con la media concreta de la selección nacional del jugador.
jugadores["valor_mercado"] = jugadores["valor_mercado"].fillna(jugadores["seleccion_nacional"].map(media_por_seleccion))

# Esta línea mira la selección de cada jugador y le asigna su media correspondiente únicamente cuando valor_mercado es nulo.
jugadores["valor_mercado"].isnull().sum()


# Ahora es el turno de la imputación por regresión.

print("""Lo primero que tenemos que hacer es, como bien dice el enunciado, separar a los porteros de los jugadores de campo.""")

porteros = jugadores[jugadores["posicion"] == "GK"].copy()
jugadores_campo = jugadores[jugadores["posicion"] != "GK"].copy()

# Comprobamos cuántos jugadores tenemos en cada grupo.
print(porteros.shape)
print(jugadores_campo.shape)

# Observamos cuántos valores nulos tenemos en cada grupo. Estos son los que deberemos imputar más adelante.
print(porteros["calificacion_media"].isnull().sum())
print(jugadores_campo["calificacion_media"].isnull().sum())

print("""Ahora, para cada uno de los grupos tenemos que mirar estadísticas diferentes.
Como podemos observar, tenemos que tratar por separado los porteros con valores nulos y los jugadores de campo con valores nulos.
Por ello, definimos las características que vamos a evaluar en cada caso.""")

valores_campo = ["goles", "asistencias", "tarjetas_amarillas", "tarjetas_rojas"]
valores_portero = ["paradas", "goles_concedidos", "tarjetas_amarillas", "tarjetas_rojas"]
objetivo = "calificacion_media"


# Ahora separamos los jugadores de campo con calificación de los que tienen un valor nulo. Hacemos lo mismo con los porteros.
campo_con_calificacion = jugadores_campo[jugadores_campo[objetivo].notnull()].copy()
campo_sin_calificacion = jugadores_campo[jugadores_campo[objetivo].isnull()].copy()

porteros_con_calificacion = porteros[porteros[objetivo].notnull()].copy()
porteros_sin_calificacion = porteros[porteros[objetivo].isnull()].copy()


print("""Estamos en la parte más delicada. Tenemos que crear las variables que la regresión va a utilizar para aprender.
Por ello, vamos a separar las variables en dos: X e y. X contiene las estadísticas que utilizaremos para hallar la calificación media.
La variable y contiene la calificación media que el modelo aprenderá a predecir.""")

X_campo = campo_con_calificacion[valores_campo]
y_campo = campo_con_calificacion[objetivo]

X_porteros = porteros_con_calificacion[valores_portero]
y_porteros = porteros_con_calificacion[objetivo]

# Ahora creamos y entrenamos las regresiones.
modelo_campo = LinearRegression()  # Con esto creamos el modelo.
modelo_campo.fit(X_campo, y_campo)  # El modelo aprende la relación entre las estadísticas X y las calificaciones reales y.

modelo_portero = LinearRegression()
modelo_portero.fit(X_porteros, y_porteros)


# Llega el punto en el que debemos usar la regresión, pero necesitamos las variables de los jugadores cuya calificación queremos predecir.
X_campo_sin_calificacion = campo_sin_calificacion[valores_campo]
X_portero_sin_calificacion = porteros_sin_calificacion[valores_portero]


# Ahora hacemos la predicción.
predicciones_campo = modelo_campo.predict(X_campo_sin_calificacion)
predicciones_portero = modelo_portero.predict(X_portero_sin_calificacion)


# Creamos las condiciones que identifican en el DataFrame original las filas que debemos completar.
condicion_campo = ((jugadores["posicion"] != "GK") & (jugadores["calificacion_media"].isnull()))

jugadores.loc[condicion_campo, "calificacion_media"] = predicciones_campo  # Loc indica en qué filas y columna debemos introducir las predicciones.

condicion_portero = ((jugadores["posicion"] == "GK") & (jugadores["calificacion_media"].isnull()))
jugadores.loc[condicion_portero, "calificacion_media"] = predicciones_portero


print(jugadores["calificacion_media"].isnull().sum())

jugadores["calificacion_media"].describe()


### Ahora nos toca acabar con la imputación por interpolación.

print("""Lo importante de la imputación por interpolación es comprender la lógica. Lo que vamos a hacer es, dentro de cada partido, mirar el
evento anterior y el posterior, de forma que podamos estimar el minuto que falta entre ambos. El enunciado nos pone una condición clave: no
podemos mezclar partidos. Es decir, no queremos que el último evento del partido 1 sirva para calcular el primero del partido 2.""")


# Antes de hacer la interpolación, tenemos que corregir una cosa de la limpieza anterior.
# Había eventos que aparecían dos veces porque uno de ellos tenía un minuto correcto o nulo y otro tenía un minuto anómalo, como 301.
# Queremos eliminar los minutos imposibles, pero mantener los valores nulos, ya que precisamente son los que vamos a imputar.

eventos = eventos[
    eventos["minuto_evento"].isnull() |
    eventos["minuto_evento"].between(0, 121)
].copy()


# Comprobamos que, una vez eliminados los minutos anómalos, no tenemos index_evento repetidos.
print(f"Índices duplicados: {eventos.index.duplicated().sum()}.")

# Primero calculamos el número de nulos que tenemos antes de la interpolación.
print(f"Nulos antes de la interpolación: {eventos['minuto_evento'].isnull().sum()}.")

# Miramos si los eventos están en orden.
eventos.head(20)

# Ordenamos los eventos por su índice para asegurarnos de que la interpolación utiliza realmente el evento anterior y el posterior.
eventos = eventos.sort_index()

# Utilizamos groupby para separar los eventos por partido.
# Creamos una copia para realizar la imputación sin modificar directamente el DataFrame original.
eventos_imputados = eventos.copy()

# En cada vuelta del for, grupo contiene únicamente los eventos correspondientes a un mismo partido.
# De esta forma nos aseguramos de que nunca utilizamos eventos de partidos distintos para realizar la interpolación.
# Convertimos temporalmente minuto_evento a float porque la interpolación puede generar valores decimales.
eventos_imputados["minuto_evento"] = eventos_imputados["minuto_evento"].astype(float)

for index_partido, grupo in eventos_imputados.groupby("index_partido"):

    eventos_imputados.loc[grupo.index, "minuto_evento"] = (
        grupo["minuto_evento"].interpolate("linear").bfill()
    )

# El método bfill se utiliza únicamente cuando el primer evento de un partido es nulo y no existe un evento anterior con el que interpolar.
# En ese caso, se completa el valor con el siguiente minuto válido del mismo partido.

# Comprobamos cuántos valores nulos quedan después de realizar la interpolación.
print(f"Nulos después de la interpolación: {eventos_imputados['minuto_evento'].isnull().sum()}.")

# Como los minutos de los eventos deben ser números enteros, redondeamos los posibles valores decimales obtenidos durante la interpolación.
# Después volvemos a establecer el tipo Int64.
eventos_imputados["minuto_evento"] = (
    eventos_imputados["minuto_evento"].round().astype("Int64")
)

# Una vez comprobado que la imputación se ha realizado correctamente, sustituimos eventos por el DataFrame ya imputado.
eventos = eventos_imputados.copy()


# Realizamos una comprobación final de los tres DataFrames antes de exportarlos.

print("Comprobación final del DataFrame partidos.")
partidos.info()
print(partidos.isnull().sum())

print("Comprobación final del DataFrame eventos.")
eventos.info()
print(eventos.isnull().sum())

print("Comprobación final del DataFrame jugadores.")
jugadores.info()
print(jugadores.isnull().sum())


# Exportamos los tres DataFrames a los archivos Excel solicitados en el enunciado.

partidos.to_excel("partidosWC26.xlsx")
eventos.to_excel("eventosWC26.xlsx")
jugadores.to_excel("jugadoresWC2026.xlsx")

print("Los tres DataFrames se han exportado correctamente a Excel.")


