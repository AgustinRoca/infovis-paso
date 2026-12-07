# infovis-paso

Visualizaciones de las PASO 2021 de Argentina, hechas para Visualización de la Información (ITBA, segundo cuatrimestre
de 2021): mapas por provincia de la tercera fuerza, la participación y qué tan pareja fue la elección, y los datos para
un notebook de Observable.

Autores: Agustín Roca ([@AgustinRoca](https://github.com/AgustinRoca)), [@JoacoGDR](https://github.com/JoacoGDR) y
[@gbarbieripederiva](https://github.com/gbarbieripederiva).

**Estado:** trabajo práctico terminado, sin mantenimiento.

## Estructura

| Ruta | Contenido |
| --- | --- |
| `csv/` | Resultados por mesa de cada provincia (separados por `;`, unos 900 MB; Buenos Aires está partida en varios archivos) |
| `geojson/ProvinciasArgentina.geojson` | Límites de las provincias |
| `main.py` | Abre en el navegador dos mapas con Plotly: el porcentaje de la tercera fuerza (la agrupación más votada fuera de Juntos por el Cambio y el Frente de Todos y sus nombres provinciales, sumando todos los cargos) y la participación en diputados nacionales (todos los votos emitidos, también en blanco y nulos, sobre los electores) |
| `csv_for_r.py` | Genera `positions.csv` (puesto de la tercera fuerza, desde 1) y `parejo.csv` (qué tan parejos quedaron los tres primeros), con la columna `ID` que usan los scripts de R para unirlos con el GeoJSON |
| `positions.r`, `parejo.r` | Mapas en R a partir de esos CSV |
| `generate_json.py` | Genera `observableData.json` (votos, nulos y ganador por provincia, y si ganó un partido distinto del que gobierna según `partidosInCharge.json`) |
| `tests/test_paso.py` | Verifica los tres scripts con Catamarca, San Luis y Neuquén contra cuentas hechas con el módulo `csv` |

En San Luis el Frente de Todos se presentó como Fuerza San Luis, y en Neuquén Juntos por el Cambio como Cambia
Neuquén.

En GitHub Actions, `CI` corre `tests/test_paso.py`, y `Regenerate outputs` vuelve a generar `positions.csv`,
`parejo.csv` y `observableData.json` con todos los datos y falla si no coinciden con los versionados.

## Requisitos

- Python 3.11 o superior
- Para los mapas en R: R con los paquetes `ggplot2`, `sf`, `geojsonio`, `broom`, `dplyr`, `viridis` y `mapproj`

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Uso

Desde la raíz del repositorio:

```bash
python main.py            # mapas de tercera fuerza y participación
python csv_for_r.py       # positions.csv y parejo.csv
python generate_json.py   # observableData.json
python tests/test_paso.py  # pruebas con Catamarca, San Luis y Neuquén
Rscript positions.r       # guarda el mapa en Rplots.pdf; o abrirlos en RStudio
Rscript parejo.r
```

## Licencia

[MIT](LICENSE)
