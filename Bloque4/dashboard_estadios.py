"""Apartado 7. Cuadro de mando de los estadios del Mundial 2026."""
from pathlib import Path
import pandas as pd
import plotly.express as px

CARPETA = Path(__file__).resolve().parent
RONDAS = {'Todas': 'Todas las rondas', 'Group Stage': 'Fase de grupos',
          'Round of 32': 'Dieciseisavos de final', 'Round of 16': 'Octavos de final',
          'Quarter-finals': 'Cuartos de final', 'Semi-finals': 'Semifinales',
          'Third-place match': 'Tercer y cuarto puesto', 'Final': 'Final'}


def cargar_datos():
    partidos = pd.read_excel(CARPETA.parent / 'Bloque1' / 'partidosWC26.xlsx')
    coords = pd.read_excel(CARPETA / 'estadios_coordenadas.xlsx')
    partidos['ronda'] = partidos['ronda'].str.strip()
    partidos['goles'] = partidos['marcador_local'] + partidos['marcador_visitante']
    if partidos['index_partido'].duplicated().any() or coords['estadio'].duplicated().any():
        raise ValueError('Hay partidos o estadios duplicados.')
    return partidos, coords


def resumir(partidos, coords, ronda='Todas'):
    if ronda != 'Todas':
        partidos = partidos[partidos['ronda'] == ronda]
    resumen = partidos.groupby('estadio').agg(num_partidos=('index_partido', 'size'), goles=('goles', 'sum')).reset_index()
    resumen = resumen.merge(coords[['estadio', 'ciudad_partido', 'lat', 'lon']], on='estadio', how='left', validate='one_to_one')
    if resumen[['lat', 'lon']].isna().any().any():
        raise ValueError('Faltan coordenadas de algún estadio.')
    return resumen


def mapa_estadios(resumen, max_partidos=None, max_goles=None):
    figura = px.scatter_map(resumen, lat='lat', lon='lon', size='num_partidos', color='goles',
                            color_continuous_scale='Tealgrn', range_color=[0, max(1, max_goles or resumen.goles.max())],
                            hover_name='estadio', hover_data={'ciudad_partido': True, 'num_partidos': True,
                                                           'goles': True, 'lat': False, 'lon': False},
                            labels={'num_partidos': 'Partidos', 'goles': 'Goles', 'ciudad_partido': 'Ciudad'},
                            size_max=42, zoom=2.5, center={'lat': 35, 'lon': -99}, height=580,
                            map_style='open-street-map')
    if max_partidos:
        figura.update_traces(marker_sizeref=2 * max_partidos / 42**2, marker_sizemin=6)
    figura.update_layout(margin=dict(l=0, r=0, t=0, b=0), coloraxis_colorbar=dict(title='Goles'))
    return figura


def ejecutar_dashboard():
    import streamlit as st
    st.set_page_config(page_title='Estadios | Mundial 2026', layout='wide')
    st.title('Estadios del Mundial 2026')
    st.caption('Grupo 8 · Adquisición y Visualización de Datos · Bloque 4')
    try:
        partidos, coords = cargar_datos()
        total = resumir(partidos, coords)
        ronda = st.sidebar.selectbox('Selecciona una ronda', list(RONDAS), format_func=RONDAS.get)
        resumen = resumir(partidos, coords, ronda)
    except (OSError, ValueError, KeyError) as error:
        st.error(f'No se han podido preparar los datos: {error}')
        return
    st.subheader(RONDAS[ronda])
    a, b, c, d = st.columns(4)
    a.metric('Partidos', int(resumen.num_partidos.sum()))
    b.metric('Goles', int(resumen.goles.sum()))
    c.metric('Estadios activos', len(resumen))
    d.metric('Goles por partido', f'{resumen.goles.sum()/resumen.num_partidos.sum():.2f}')
    st.caption('Tamaño de la burbuja: partidos disputados · Color: goles marcados. Escalas comunes a todas las rondas.')
    st.plotly_chart(mapa_estadios(resumen, total.num_partidos.max(), total.goles.max()), use_container_width=True)
    st.caption('Datos geográficos © OpenStreetMap contributors (ODbL) · Nominatim. No se incluyen los goles de la tanda de penaltis.')
    st.subheader('Actividad por estadio')
    tabla = resumen.sort_values(['num_partidos', 'goles'], ascending=False)[['estadio', 'ciudad_partido', 'num_partidos', 'goles']]
    st.dataframe(tabla.rename(columns={'estadio':'Estadio','ciudad_partido':'Ciudad','num_partidos':'Partidos','goles':'Goles'}), hide_index=True, use_container_width=True)


if __name__ == '__main__':
    ejecutar_dashboard()
