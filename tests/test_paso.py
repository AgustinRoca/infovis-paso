"""Verifica main.py, csv_for_r.py y generate_json.py con tres provincias, contra cuentas hechas con el modulo csv.

    python tests/test_paso.py

Se corre desde la raiz del repositorio y necesita csv/Catamarca.csv, csv/San Luis.csv y csv/Neuquén.csv.
"""
import csv
import json
import os
import shutil
import subprocess
import sys
import tempfile
from collections import defaultdict

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)
os.chdir(RAIZ)

import main  # noqa: E402
import csv_for_r  # noqa: E402

NOMBRES = ['Catamarca', 'San Luis', 'Neuquén']


def sumas(nombre):
    """Votos por (cargo, agrupacion, tipo de voto); la agrupacion es '' en los votos que no son positivos"""
    votos = defaultdict(int)
    for archivo in main.PROVINCIAS[nombre][0]:
        with open('csv/' + archivo, encoding='utf-8-sig', newline='') as f:
            for row in csv.DictReader(f, delimiter=';'):
                votos[(row['Cargo'], row['Agrupacion'], row['tipoVoto'])] += int(row['votos'])
    return votos


def por_agrupacion(votos):
    total = defaultdict(int)
    for (cargo, agrupacion, tipo), v in votos.items():
        if agrupacion:
            total[agrupacion] += v
    return total


def cerca(a, b):
    return abs(a - b) < 1e-12


provincias = main.parse_csvs(NOMBRES)
esperado = {nombre: sumas(nombre) for nombre in NOMBRES}

# Participacion: todos los votos de diputados nacionales, tambien en blanco y nulos, sobre los electores
for nombre in NOMBRES:
    votos = esperado[nombre]
    emitidos = sum(v for (cargo, _, _), v in votos.items() if cargo == main.DIPUTADOS_NACIONALES)
    positivos = sum(v for (cargo, agrupacion, _), v in votos.items() if cargo == main.DIPUTADOS_NACIONALES and agrupacion)
    assert emitidos > positivos, nombre
    participacion = main.calcular_participacion(provincias[nombre]['Data'], nombre, provincias[nombre]['Electores'])
    assert len(participacion) == 1, participacion
    assert cerca(participacion['participacion'].iloc[0], emitidos / main.PROVINCIAS[nombre][1]), nombre

# Tercera fuerza: la agrupacion mas votada fuera de Juntos por el Cambio y el Frente de Todos
for nombre, tercera in [('Catamarca', 'FRENTE AMPLIO CATAMARQUEÑO'), ('San Luis', 'UNIÓN CÍVICA RADICAL'),
                        ('Neuquén', 'MOVIMIENTO POPULAR NEUQUINO')]:
    total = por_agrupacion(esperado[nombre])
    resultado = main.calcular_tercera_fuerza(provincias[nombre]['Data'], nombre)
    assert list(resultado['Agrupacion']) == [tercera], (nombre, list(resultado['Agrupacion']))
    assert cerca(resultado['votos'].iloc[0], total[tercera] / sum(total.values())), nombre

# Los mapas tienen una fila por provincia
assert len(main.grafico_participacion(provincias).data[0].locations) == len(NOMBRES)
assert len(main.grafico_terceras_fuerzas(provincias).data[0].locations) == len(NOMBRES)

# positions.csv y parejo.csv
ids = {f['properties']['nombre']: i + 1 for i, f in enumerate(main.leer_geojson()['features'])}
with tempfile.TemporaryDirectory() as tmp:
    votos = csv_for_r.votos_por_agrupacion(provincias)
    csv_for_r.generate_positions_csv(provincias, votos, os.path.join(tmp, 'positions.csv'))
    csv_for_r.generate_contested_csv(provincias, votos, os.path.join(tmp, 'parejo.csv'))
    with open(os.path.join(tmp, 'positions.csv'), encoding='utf-8', newline='') as f:
        posiciones = list(csv.DictReader(f, delimiter=';'))
    with open(os.path.join(tmp, 'parejo.csv'), encoding='utf-8', newline='') as f:
        parejo = list(csv.DictReader(f, delimiter=';'))
for fila in posiciones:
    total = por_agrupacion(esperado[fila['Provincia']])
    ranking = sorted(total, key=total.get, reverse=True)
    assert int(fila['ID']) == ids[fila['Provincia']], fila
    assert int(fila['Posicion']) == ranking.index(fila['Partido']) + 1, fila
assert {f['Provincia']: f['Posicion'] for f in posiciones} == {'Catamarca': '3', 'San Luis': '3', 'Neuquén': '1'}
for fila in parejo:
    total = por_agrupacion(esperado[fila['Provincia']])
    tres = sorted(total.values(), reverse=True)[:3]
    porcentajes = [v / sum(total.values()) for v in tres]
    promedio = sum(porcentajes) / 3
    assert int(fila['ID']) == ids[fila['Provincia']], fila
    assert cerca(float(fila['Variedad']), sum(abs(p - promedio) for p in porcentajes)), fila

# observableData.json, generado en un directorio aparte con solo estas provincias
with tempfile.TemporaryDirectory() as tmp:
    os.mkdir(os.path.join(tmp, 'csv'))
    for nombre in NOMBRES:
        for archivo in main.PROVINCIAS[nombre][0]:
            shutil.copy(os.path.join('csv', archivo), os.path.join(tmp, 'csv', archivo))
    shutil.copy('partidosInCharge.json', tmp)
    subprocess.run([sys.executable, os.path.join(RAIZ, 'generate_json.py')], cwd=tmp, check=True,
                   stdout=subprocess.DEVNULL)
    with open(os.path.join(tmp, 'observableData.json'), encoding='utf-8') as f:
        observable = json.load(f)
for nombre, ganador, cambio in [('Catamarca', 'FRENTE DE TODOS', False), ('San Luis', 'UNIDOS POR SAN LUIS', True),
                                ('Neuquén', 'MOVIMIENTO POPULAR NEUQUINO', False)]:
    votos = esperado[nombre]
    assert observable[nombre]['ganador'] == ganador, (nombre, observable[nombre]['ganador'])
    assert observable[nombre]['cambioDePartido'] == cambio, nombre
    assert observable[nombre]['resultados'] == dict(por_agrupacion(votos)), nombre
    assert observable[nombre]['votos_nulos'] == sum(v for (_, _, tipo), v in votos.items() if tipo == 'nulos'), nombre
    assert observable[nombre]['votos_totales'] == sum(votos.values()), nombre

print('OK')
