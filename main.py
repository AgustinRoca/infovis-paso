
import pandas as pd
import plotly.express as px
import geojson

JUNTOS_POR_EL_CAMBIO = ['JUNTOS',
                        'JUNTOS POR EL CAMBIO TIERRA DEL FUEGO',
                        'CAMBIA SANTA CRUZ',
                        'JUNTOS POR EL CAMBIO JXC',
                        'JUNTOS POR EL CAMBIO +',
                        'FRENTE JUNTOS POR EL CAMBIO',
                        'CAMBIA MENDOZA',
                        'CAMBIA JUJUY',
                        'CAMBIA NEUQUÉN',
                        'UNIDOS POR SAN LUIS',
                        'JUNTOS POR FORMOSA LIBRE',
                        'VAMOS LA RIOJA',
                        'JUNTOS POR ENTRE RÍOS',
                        'CHACO CAMBIA + JUNTOS POR EL CAMBIO',
                        'ECO + VAMOS CORRIENTES',
                        'JUNTOS POR EL CAMBIO CHUBUT',
                        'JUNTOS POR EL CAMBIO'
                       ]

# En San Luis el Frente de Todos se presento como Fuerza San Luis, y en Santiago del Estero dentro del Frente
# Civico por Santiago
FRENTE_DE_TODOS = ['FRENTE DE TODOS',
                   'FRENTE CIVICO POR SANTIAGO',
                   'FUERZA SAN LUIS']

# El cargo que se voto en todas las provincias
DIPUTADOS_NACIONALES = 'DIPUTADOS NACIONALES'

# Archivos de csv/ y cantidad de electores de cada provincia
PROVINCIAS = {
    'Buenos Aires': (['Buenos Aires_0.csv',
                      'Buenos Aires_1_1.csv',
                      'Buenos Aires_1_2.csv',
                      'Buenos Aires_2.csv',
                      'Buenos Aires_3_1.csv',
                      'Buenos Aires_3_2.csv',
                      'Buenos Aires_4.csv',
                      'Buenos Aires_5.csv',
                      'Buenos Aires_6.csv',
                      'Buenos Aires_7.csv'], 12704518),
    'Capital Federal': (['CABA.csv'], 2552058),
    'Catamarca': (['Catamarca.csv'], 327478),
    'Chaco': (['Chaco.csv'], 967147),
    'Chubut': (['Chubut.csv'], 448149),
    'Corrientes': (['Corrientes.csv'], 894376),
    'Córdoba': (['Córdoba.csv'], 2984631),
    'Entre Ríos': (['Entre Ríos.csv'], 1112939),
    'Formosa': (['Formosa.csv'], 468299),
    'Jujuy': (['Jujuy.csv'], 573326),
    'La Pampa': (['La Pampa.csv'], 293790),
    'La Rioja': (['La Rioja.csv'], 294509),
    'Mendoza': (['Mendoza.csv'], 1439463),
    'Misiones': (['Misiones.csv'], 948500),
    'Neuquén': (['Neuquén.csv'], 526441),
    'Río Negro': (['Río Negro.csv'], 560880),
    'Salta': (['Salta.csv'], 1051142),
    'San Juan': (['San Juan.csv'], 579913),
    'San Luis': (['San Luis.csv'], 393472),
    'Santa Cruz': (['Santa Cruz.csv'], 256388),
    'Santa Fe': (['Santa Fe.csv'], 2768525),
    'Santiago del Estero': (['Santiago del Estero.csv'], 778455),
    'Tierra del Fuego': (['Tierra del Fuego, Antártida e Islas del Atlántico Sur.csv'], 141548),
    'Tucumán': (['Tucumán.csv'], 1267045),
}

def calcular_tercera_fuerza(provincia_df, nombre):
    """La agrupacion mas votada fuera de Juntos por el Cambio y el Frente de Todos, con su porcentaje de los votos
    positivos (sumando todos los cargos)"""
    con_agrupacion = provincia_df.loc[provincia_df['Agrupacion'].notna()]
    votos_totales = con_agrupacion['votos'].sum()

    provincia_df = con_agrupacion.loc[(~con_agrupacion['Agrupacion'].isin(JUNTOS_POR_EL_CAMBIO)) &
                                      (~con_agrupacion['Agrupacion'].isin(FRENTE_DE_TODOS))
                                     ].groupby('Agrupacion')['votos'].sum().reset_index(name='votos')

    my_filter = provincia_df['votos'] == provincia_df['votos'].max()
    provincia_df = provincia_df[my_filter]

    provincia_df['Provincia'] = nombre
    provincia_df['votos'] = provincia_df['votos'] / votos_totales
    return provincia_df

def calcular_participacion(provincia_df, nombre, electores):
    """Una fila con la participacion en diputados nacionales: todos los votos emitidos (positivos, en blanco, nulos,
    recurridos, impugnados y de comando) sobre la cantidad de electores"""
    votantes = provincia_df.loc[provincia_df['Cargo'] == DIPUTADOS_NACIONALES, 'votos'].sum()
    return pd.DataFrame({'Provincia': [nombre], 'participacion': [votantes / electores]})

def parse_csvs(nombres=None):
    """Lee los resultados de las provincias pedidas (todas si nombres es None)"""
    provincias = {}
    for nombre in (nombres if nombres is not None else PROVINCIAS):
        archivos, electores = PROVINCIAS[nombre]
        data = pd.concat([pd.read_csv("csv/" + archivo, delimiter=';', dtype={'votos': int, 'IdCircuito': str})
                          for archivo in archivos])
        provincias[nombre] = {'Data': data, 'Electores': electores}
    return provincias

def leer_geojson():
    with open("geojson/ProvinciasArgentina.geojson", encoding="utf-8") as f:
        return geojson.load(f)

def grafico_terceras_fuerzas(provincias):
    terceras_fuerzas = pd.concat([calcular_tercera_fuerza(provincias[nombre]['Data'], nombre)
                                  for nombre in provincias])

    fig = px.choropleth_mapbox(terceras_fuerzas,
                            geojson = leer_geojson(),
                            locations='Provincia',
                            color='votos',
                            color_continuous_scale="Inferno",
                            range_color=(0, terceras_fuerzas['votos'].max()),
                            mapbox_style="carto-positron",
                            zoom=3, hover_name = 'Agrupacion',
                            center = {"lat": -38.4, "lon": -63.6},
                            opacity=1,
                            labels={'votos':'votos'},
                            featureidkey="properties.nombre")

    fig.update_layout(margin={"r":0,"t":0,"l":0,"b":0})
    return fig

def grafico_participacion(provincias):
    participacion = pd.concat([calcular_participacion(provincias[nombre]['Data'], nombre, provincias[nombre]['Electores'])
                               for nombre in provincias])

    minima = participacion['participacion'].min()
    maxima = participacion['participacion'].max()
    fig = px.choropleth_mapbox(participacion,
                            geojson = leer_geojson(),
                            locations='Provincia',
                            color='participacion',
                            color_continuous_scale="Viridis",
                            range_color=(minima , maxima),
                            mapbox_style="carto-positron",
                            zoom=3,
                            center = {"lat": -38.4, "lon": -63.6},
                            opacity=1,
                            labels={'participacion':'participacion'},
                            featureidkey="properties.nombre")

    fig.update_layout(margin={"r":0,"t":0,"l":0,"b":0})
    return fig

if __name__ == '__main__':
    provincias = parse_csvs()
    grafico_terceras_fuerzas(provincias).show()
    grafico_participacion(provincias).show()
