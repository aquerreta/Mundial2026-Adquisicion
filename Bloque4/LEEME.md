# Bloque 4 — APIs y visualización del Mundial 2026

El notebook `Bloque4_Proyecto_Mundial2026.ipynb` reúne los siete apartados. Conservamos también el notebook original de los apartados 1–3 y los cuadernos de los apartados 4–6 para facilitar la revisión de cada parte.

## Instalación y ejecución

Desde la raíz del repositorio:

```bash
python -m pip install -r requirements.txt
jupyter notebook Bloque4/Bloque4_Proyecto_Mundial2026.ipynb
```

Para realizar la consulta de las cinco ligas a football-data.org, se utiliza la variable de entorno `FOOTBALL_DATA_TOKEN` o un archivo `Bloque4/token.txt` que contenga únicamente el token personal. No se publica el token. Sin credenciales, el análisis se reproduce con la referencia histórica de clubes incluida en `clubes_referencia_2025_26.csv` (no se presenta como respuesta de la API). La consulta, cuando se realiza, guarda su listado de clubes en `clubes_api_2025_26.csv`. El apartado 3 utiliza los datos de las consultas anteriores y descarga la tabla pública de plantillas de FIFA.

El apartado 4 cruza los clubes de la temporada 2025/26 con los convocados del Excel del Bloque 1; no utiliza plantillas actuales para reconstruir retrospectivamente las de junio de 2026. La referencia de contraste procede de las páginas de resultados de las cinco ligas de 2025/26, identificadas por URL en el CSV. La documentación de la API está disponible en https://www.football-data.org/documentation/quickstart y https://docs.football-data.org/general/v4/policies.html.

El apartado 6 puede ejecutarse como script independiente:

```bash
python Bloque4/obtener_coordenadas.py
python Bloque4/obtener_coordenadas.py --actualizar
```

La primera orden reutiliza las coordenadas disponibles para evitar peticiones innecesarias. La segunda solicita nuevamente las coordenadas. Se puede especificar otro Excel mediante `--entrada` y otro fichero de salida mediante `--salida`. La política de uso de Nominatim exige identificar el cliente, limitar las consultas a una por segundo y reutilizar las respuestas: https://operations.osmfoundation.org/policies/nominatim/. Datos geográficos © OpenStreetMap contributors (ODbL): https://www.openstreetmap.org/copyright.

Para abrir el dashboard del apartado 7:

```bash
python -m streamlit run Bloque4/dashboard_estadios.py
```

El mapa utiliza las coordenadas del apartado 6 y el Excel de partidos. Las burbujas representan los partidos y los goles (sin tandas de penaltis); el selector modifica las métricas y el mapa por ronda.
