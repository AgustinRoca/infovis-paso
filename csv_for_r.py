import csv

from main import parse_csvs, calcular_tercera_fuerza, leer_geojson

def ids_del_geojson():
    """El ID que usan positions.r y parejo.r para unir los CSV con el GeoJSON: la posicion de la provincia en el
    GeoJSON, contando desde 1"""
    return {feature['properties']['nombre']: i + 1 for i, feature in enumerate(leer_geojson()['features'])}

def votos_por_agrupacion(provincias):
    """Votos positivos de cada agrupacion (sumando todos los cargos), de la mas votada a la menos votada"""
    return {nombre: provincias[nombre]['Data'].groupby('Agrupacion')['votos'].sum()
                .sort_values(ascending=False).reset_index(name='votos')
            for nombre in provincias}

def generate_positions_csv(provincias, votos, path='positions.csv'):
    ids = ids_del_geojson()
    with open(path, 'w', newline='', encoding='utf-8') as csvfile:
        writer = csv.writer(csvfile, delimiter=';')
        writer.writerow(['ID', 'Provincia', 'Partido', 'Posicion'])
        for nombre in provincias:
            partido = calcular_tercera_fuerza(provincias[nombre]['Data'], nombre).iloc[0]['Agrupacion']
            df = votos[nombre]
            posicion = df.index[df['Agrupacion'] == partido][0] + 1  # 1 es la mas votada
            writer.writerow([ids[nombre], nombre, partido, posicion])

def generate_contested_csv(provincias, votos, path='parejo.csv'):
    """Que tan pareja fue la eleccion: la suma de las distancias de los porcentajes de las tres agrupaciones mas
    votadas a su promedio (cuanto menor, mas pareja)"""
    ids = ids_del_geojson()
    with open(path, 'w', newline='', encoding='utf-8') as csvfile:
        writer = csv.writer(csvfile, delimiter=';')
        writer.writerow(['ID', 'Provincia', 'Variedad'])

        for nombre in provincias:
            porcentajes = votos[nombre]['votos'].iloc[:3] / votos[nombre]['votos'].sum()
            parejo = (porcentajes - porcentajes.mean()).abs().sum()
            writer.writerow([ids[nombre], nombre, parejo])


if __name__ == '__main__':
    provincias = parse_csvs()
    votos = votos_por_agrupacion(provincias)
    generate_positions_csv(provincias, votos)
    generate_contested_csv(provincias, votos)
