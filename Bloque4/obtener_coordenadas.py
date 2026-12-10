"""Apartado 6. Geocodificación de estadios con Nominatim (OpenStreetMap)."""
import argparse
from pathlib import Path
import re
import time
import pandas as pd
import requests

CARPETA = Path(__file__).resolve().parent
ENTRADA = CARPETA.parent / 'Bloque1' / 'partidosWC26.xlsx'
SALIDA = CARPETA / 'estadios_coordenadas.xlsx'
URL = 'https://nominatim.openstreetmap.org/search'
PAISES = {'USA': ('United States', 'us'), 'MEX': ('Mexico', 'mx'), 'CAN': ('Canada', 'ca')}


def obtener_estadios(entrada=ENTRADA):
    datos = pd.read_excel(entrada)
    if 'estadio' not in datos:
        raise ValueError('El Excel debe contener una columna estadio.')
    columnas = [c for c in ('estadio', 'ciudad_partido', 'pais_partido') if c in datos]
    estadios = datos[columnas].dropna(subset=['estadio']).drop_duplicates().reset_index(drop=True)
    if estadios['estadio'].duplicated().any():
        raise ValueError('Hay nombres de estadios repetidos con distinta ciudad o país.')
    for c in ('ciudad_partido', 'pais_partido'):
        if c not in estadios:
            estadios[c] = ''
    return estadios


def geocodificar(entrada=ENTRADA, salida=SALIDA, actualizar=False):
    estadios = obtener_estadios(entrada)
    salida = Path(salida)
    cache = pd.read_excel(salida) if salida.exists() else pd.DataFrame()
    if not cache.empty and cache.estadio.duplicated().any():
        raise ValueError('El Excel de coordenadas contiene duplicados.')
    guardados = {} if actualizar or cache.empty else cache.set_index('estadio').to_dict('index')
    filas = []
    ultima_peticion = 0
    for fila in estadios.to_dict('records'):
        estadio = fila['estadio']
        nombre = re.search(r'\((.*?)\)', estadio)
        real = nombre.group(1) if nombre else estadio
        pais, codigo = PAISES.get(fila['pais_partido'], ('', ''))
        consulta = ', '.join(str(v) for v in (real, fila['ciudad_partido'], pais) if pd.notna(v) and v)
        previo = guardados.get(estadio, {})
        if pd.notna(previo.get('lat')) and pd.notna(previo.get('lon')) and previo.get('consulta') == consulta:
            filas.append({'estadio': estadio, **previo})
            continue
        params = {'q': consulta, 'format': 'jsonv2', 'limit': 5, 'addressdetails': 1}
        if codigo:
            params['countrycodes'] = codigo
        time.sleep(max(0, 1.1 - (time.monotonic() - ultima_peticion)))
        ultima_peticion = time.monotonic()
        r = requests.get(URL, params=params, headers={'User-Agent': 'ICAI-Mundial2026-Grupo8/1.0'}, timeout=30)
        r.raise_for_status()
        candidatos = [x for x in r.json() if x.get('type') == 'stadium' and
                      (not codigo or x.get('address', {}).get('country_code') == codigo)]
        # No elegimos edificios o comercios con nombres parecidos al estadio.
        encontrado = candidatos[0] if candidatos else None
        filas.append({**fila, 'nombre_real': real, 'pais': pais, 'consulta': consulta,
                      'lat': float(encontrado['lat']) if encontrado else None,
                      'lon': float(encontrado['lon']) if encontrado else None,
                      'encontrado': encontrado['display_name'] if encontrado else None})
    resultado = pd.DataFrame(filas)
    if not resultado.lat.dropna().between(-90, 90).all() or not resultado.lon.dropna().between(-180, 180).all():
        raise ValueError('Coordenadas fuera de rango.')
    resultado.to_excel(salida, index=False)
    return resultado


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--entrada', type=Path, default=ENTRADA)
    parser.add_argument('--salida', type=Path, default=SALIDA)
    parser.add_argument('--actualizar', action='store_true', help='Vuelve a consultar Nominatim para todos los estadios.')
    args = parser.parse_args()
    resultado = geocodificar(args.entrada, args.salida, args.actualizar)
    print(resultado[['estadio', 'lat', 'lon']].to_string(index=False))
    print(f'Coordenadas disponibles: {resultado.lat.notna().sum()} de {len(resultado)}')
