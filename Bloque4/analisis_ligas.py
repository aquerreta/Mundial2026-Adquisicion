"""Apartado 4. Distribución de los convocados por liga de su club (2025/26)."""
from pathlib import Path
import os
import re
import time
import unicodedata
import pandas as pd
import requests
import plotly.express as px

CARPETA = Path(__file__).resolve().parent
LIGAS = {'PL': 'Premier League', 'PD': 'La Liga', 'SA': 'Serie A',
         'BL1': 'Bundesliga', 'FL1': 'Ligue 1'}
ORDEN = ['Premier League', 'Bundesliga', 'La Liga', 'Ligue 1', 'Serie A', 'Otra liga']
COLORES = dict(zip(ORDEN, ['#3856A5', '#C7473E', '#E49B25', '#328B94', '#2D805D', '#B6BDC8']))
CANTIDADES = {'Premier League': 20, 'La Liga': 20, 'Serie A': 20, 'Bundesliga': 18, 'Ligue 1': 18}


def normalizar(nombre):
    texto = unicodedata.normalize('NFKD', str(nombre)).encode('ascii', 'ignore').decode().lower()
    return ' '.join(re.findall(r'[a-z0-9]+', texto))


def leer_token():
    archivo = CARPETA / 'token.txt'
    return os.getenv('FOOTBALL_DATA_TOKEN', '').strip() or (archivo.read_text().strip() if archivo.exists() else '')


def descargar_clubes(token):
    """Consulta las cinco competiciones de la temporada que precede al Mundial."""
    filas = []
    for i, (codigo, liga) in enumerate(LIGAS.items()):
        if i:
            time.sleep(7)
        r = requests.get(f'https://api.football-data.org/v4/competitions/{codigo}/teams',
                         headers={'X-Auth-Token': token}, params={'season': 2025}, timeout=30)
        r.raise_for_status()
        equipos = r.json()['teams']
        if len(equipos) != CANTIDADES[liga]:
            raise ValueError(f'{liga}: se esperaban {CANTIDADES[liga]} clubes, recibidos {len(equipos)}')
        for equipo in equipos:
            filas.append({'liga': liga, 'id': equipo['id'], 'club_api': equipo['name'],
                          'nombre_corto': equipo.get('shortName') or equipo['name']})
    tabla = pd.DataFrame(filas)
    if tabla['id'].duplicated().any():
        raise ValueError('Hay clubes repetidos entre competiciones.')
    tabla.to_csv(CARPETA / 'clubes_api_2025_26.csv', index=False)
    return tabla


def analizar(actualizar_api=None):
    """Cruza el club del Excel del Mundial con el listado de clubes de cada liga.

    La referencia externa permite revisar las equivalencias de nombres y reproducir
    el cálculo sin credenciales. No es una respuesta de la API.
    """
    jugadores = pd.read_excel(CARPETA.parent / 'Bloque1' / 'jugadoresWC2026.xlsx')
    referencia = pd.read_csv(CARPETA / 'clubes_referencia_2025_26.csv')
    if referencia.groupby('liga').size().to_dict() != CANTIDADES:
        raise ValueError('La referencia de clubes está incompleta.')
    if len(jugadores) != 1248 or jugadores['seleccion_nacional'].nunique() != 48:
        raise ValueError('El Excel no contiene las 48 plantillas esperadas.')
    if jugadores['club_jugador'].isna().any():
        raise ValueError('Hay jugadores sin club; no deben clasificarse como Otra liga.')
    mapa_ref = dict(zip(referencia['club'].map(normalizar), referencia['liga']))
    token = leer_token()
    if actualizar_api is None:
        actualizar_api = bool(token)
    cache = CARPETA / 'clubes_api_2025_26.csv'
    if actualizar_api:
        if not token:
            raise ValueError('Se necesita un token de football-data.org para consultar la API.')
        api = descargar_clubes(token)
        fuente = 'Consulta de football-data.org (2025/26) contrastada con la referencia histórica'
    elif cache.exists():
        api = pd.read_csv(cache)
        fuente = 'Copia local de la consulta de football-data.org, contrastada con la referencia histórica'
    else:
        api = None
        fuente = 'Referencia histórica de clubes (sin consulta a la API en esta ejecución)'
    mapa_api = {}
    if api is not None:
        if api.groupby('liga').size().to_dict() != CANTIDADES:
            raise ValueError('La tabla de la API está incompleta.')
        for _, fila in api.iterrows():
            for nombre in [fila['club_api'], fila['nombre_corto']]:
                clave = normalizar(nombre)
                if clave in mapa_api and mapa_api[clave] != fila['liga']:
                    raise ValueError(f'Nombre de club ambiguo: {nombre}')
                mapa_api[clave] = fila['liga']
    claves = jugadores['club_jugador'].map(normalizar)
    ref = claves.map(mapa_ref)
    api_liga = claves.map(mapa_api)
    conflicto = ref.notna() & api_liga.notna() & ref.ne(api_liga)
    if conflicto.any():
        raise ValueError('La API y la referencia discrepan: ' + ', '.join(jugadores.loc[conflicto, 'club_jugador'].unique()))
    jugadores['liga'] = api_liga.fillna(ref).fillna('Otra liga')
    jugadores['metodo_clasificacion'] = 'Fuera de las cinco grandes ligas según la referencia'
    jugadores.loc[ref.notna(), 'metodo_clasificacion'] = 'Referencia histórica / equivalencia de nombre'
    jugadores.loc[api_liga.notna(), 'metodo_clasificacion'] = 'Coincidencia directa con la API'
    jugadores['en_grandes'] = jugadores['liga'].ne('Otra liga')
    por_liga = jugadores['liga'].value_counts().reindex(ORDEN, fill_value=0).rename_axis('liga').reset_index(name='jugadores')
    por_sel = pd.crosstab(jugadores['seleccion_nacional'], jugadores['liga']).reindex(columns=ORDEN, fill_value=0)
    por_sel['Total grandes ligas'] = por_sel[ORDEN[:-1]].sum(axis=1)
    por_sel = por_sel.sort_values('Total grandes ligas', ascending=False, kind='stable')
    assert (por_sel[ORDEN].sum(axis=1) == 26).all()
    comparacion = pd.DataFrame({'mundial': ['2018', '2022', '2026'],
                              'jugadores_totales': [736, 831, len(jugadores)],
                              'jugadores_5_ligas': [385, 417, int(jugadores['en_grandes'].sum())]})
    comparacion['porcentaje'] = 100 * comparacion['jugadores_5_ligas'] / comparacion['jugadores_totales']
    return jugadores, por_liga, por_sel, comparacion, fuente


def graficos(por_liga, por_sel, comparacion):
    barras = px.bar(por_liga.sort_values('jugadores', ascending=False), x='liga', y='jugadores',
                    color='liga', color_discrete_map=COLORES, text='jugadores',
                    title='Distribución de los convocados por liga del club',
                    labels={'liga': 'Liga', 'jugadores': 'Jugadores'})
    barras.update_layout(showlegend=False, template='plotly_white')
    barras.update_traces(textposition='outside', cliponaxis=False)
    reparto = por_sel[ORDEN].reset_index().melt(id_vars='seleccion_nacional', var_name='liga', value_name='jugadores')
    selecciones = px.bar(reparto, y='seleccion_nacional', x='jugadores', color='liga', orientation='h',
                         category_orders={'liga': ORDEN, 'seleccion_nacional': por_sel.index.tolist()},
                         color_discrete_map=COLORES, title='Composición de las 48 selecciones por liga', height=1280,
                         labels={'seleccion_nacional': 'Selección', 'jugadores': 'Jugadores', 'liga': 'Liga'})
    selecciones.update_yaxes(autorange='reversed')
    selecciones.update_xaxes(range=[0, 26], dtick=5)
    selecciones.update_layout(template='plotly_white', legend=dict(orientation='h', y=1.02))
    historico = px.bar(comparacion, x='mundial', y='porcentaje', text='porcentaje',
                       hover_data=['jugadores_totales', 'jugadores_5_ligas'], title='Peso de las cinco grandes ligas',
                       labels={'mundial': 'Mundial', 'porcentaje': 'Porcentaje de convocados'}, template='plotly_white')
    historico.update_traces(texttemplate='%{y:.1f} %', textposition='outside', marker_color='#3856A5')
    historico.update_yaxes(range=[0, 65], ticksuffix=' %')
    return barras, selecciones, historico


def conclusiones(por_liga, por_sel, comparacion):
    a, b, c = comparacion.itertuples(index=False)
    ligas = por_liga[por_liga.liga != 'Otra liga'].sort_values('jugadores', ascending=False)
    detalle = ', '.join(f'{r.liga}: {r.jugadores}' for r in ligas.itertuples())
    primeras = ', '.join(f'{s} ({n})' for s, n in por_sel['Total grandes ligas'].head(6).items())
    ceros = ', '.join(por_sel.index[por_sel['Total grandes ligas'].eq(0)])
    return (f'De los {c.jugadores_totales:,} convocados de 2026, {c.jugadores_5_ligas} '
            f'({c.porcentaje:.1f} %) pertenecen a clubes de las cinco grandes ligas; '
            f'{c.jugadores_totales-c.jugadores_5_ligas} pertenecen a otras. Recuento: {detalle}.\n\n'
            f'Las selecciones con mayor presencia son {primeras}. Ningún convocado de {ceros} '
            'pertenece a esas ligas según el club registrado.\n\n'
            f'El peso relativo disminuye del {a.porcentaje:.1f} % (2018) y {b.porcentaje:.1f} % (2022) '
            f'al {c.porcentaje:.1f} % (2026): {b.porcentaje-c.porcentaje:.1f} puntos porcentuales menos que en 2022. '
            f'En valores absolutos aumenta de {a.jugadores_5_ligas} a {b.jugadores_5_ligas} y {c.jugadores_5_ligas}. '
            f'Entre 2022 y 2026 hay {c.jugadores_totales-b.jugadores_totales} convocados adicionales, de los que '
            f'{c.jugadores_5_ligas-b.jugadores_5_ligas} son el incremento neto de las grandes ligas. '
            'El patrón es compatible con la ampliación a 48 selecciones y una representación más diversa de ligas, '
            'pero la comparación agregada no demuestra por sí sola una relación causal.\n\n'
            'La unidad de análisis es el convocado, no sus minutos de juego. La liga corresponde al club registrado '
            'en el Excel del Bloque 1 y a la temporada 2025/26, no a posibles fichajes posteriores.')


if __name__ == '__main__':
    jugadores, por_liga, por_sel, comparacion, fuente = analizar()
    print(fuente)
    print(por_liga.to_string(index=False))
    print(conclusiones(por_liga, por_sel, comparacion))
    for fig in graficos(por_liga, por_sel, comparacion):
        fig.show()
