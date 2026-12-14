"""
limpieza.py
-----------
Carga los tres CSV de votaciones de la Asamblea General de la ONU, corrige los tipos
de datos, une las tablas por `rcid` y agrega dos columnas nuevas: el año y el
gobierno argentino en funciones en la fecha de cada votación.

Resultado principal: `construir_base()` devuelve una tabla con UNA FILA POR VOTACIÓN
(desde la asunción de Alfonsín) y una columna con el voto de cada país analizado.
"""

from pathlib import Path

import pandas as pd

# --- Rutas -------------------------------------------------------------------
# Path(__file__) es la ruta de este archivo; .parents[1] sube a la carpeta del proyecto.
# Así el script funciona sin importar desde qué carpeta se lo ejecute.
RAIZ = Path(__file__).resolve().parents[1]
CARPETA_DATOS = RAIZ / "ONU"

# --- Parámetros del análisis ---------------------------------------------------
# Nombre del país en la base (en inglés) -> nombre para mostrar en tablas y gráficos.
PAISES = {
    "Argentina": "Argentina",
    "United States": "EE.UU.",
    "Brazil": "Brasil",
    "China": "China",
}
SOCIOS = ["EE.UU.", "Brasil", "China"]  # países con los que comparamos a Argentina

# Gobiernos con su fecha de asunción. Cada votación se asigna al gobierno que estaba
# en funciones ese día. El último gobierno llega hasta el final de los datos.
GOBIERNOS = [
    ("Alfonsín", "1983-12-10"),
    ("Menem", "1989-07-08"),
    ("De la Rúa", "1999-12-10"),
    ("Transición 2002-03", "2001-12-21"),  # Puerta, Rodríguez Saá, Caamaño y Duhalde
    ("N. Kirchner", "2003-05-25"),
    ("C. Fernández", "2007-12-10"),
    ("Macri", "2015-12-10"),
    ("A. Fernández", "2019-12-10"),
]
INICIO_ANALISIS = pd.Timestamp(GOBIERNOS[0][1])

# Códigos de tema de la base -> nombre en español.
TEMAS = {
    "me": "Conflicto palestino",
    "nu": "Armas nucleares",
    "di": "Control de armas y desarme",
    "hr": "Derechos humanos",
    "co": "Colonialismo",
    "ec": "Desarrollo económico",
}

# Control de calidad: votos de Argentina en toda la base (1946-2020).
TOTAL_ARGENTINA_ESPERADO = 6133


def cargar_datos():
    """Lee los tres CSV tal como vienen y devuelve tres DataFrames."""
    votos = pd.read_csv(CARPETA_DATOS / "un_votes.csv")
    votaciones = pd.read_csv(CARPETA_DATOS / "un_roll_calls.csv")
    temas = pd.read_csv(CARPETA_DATOS / "un_roll_call_issues.csv")
    return votos, votaciones, temas


def limpiar(votos, votaciones, temas):
    """Corrige los tipos de datos y agrega año y gobierno a cada votación."""
    # .copy() evita modificar los DataFrames originales por accidente.
    votos = votos.copy()
    votaciones = votaciones.copy()
    temas = temas.copy()

    # 1) rcid viene como decimal en un_votes (3.0). Antes de convertir a entero
    #    comprobamos que no haya decimales "reales" (por ejemplo 3.5).
    assert (votos["rcid"] % 1 == 0).all(), "Hay rcid con decimales reales"
    votos["rcid"] = votos["rcid"].astype(int)

    # 2) La fecha viene como texto: la convertimos a tipo fecha (datetime).
    votaciones["date"] = pd.to_datetime(votaciones["date"])

    # 3) importantvote tiene 605 valores vacíos (NaN). Los tomamos como "no clave" (0):
    #    solo se consideran clave las votaciones marcadas explícitamente con 1.
    votaciones["importantvote"] = votaciones["importantvote"].fillna(0).astype(int)
    votaciones["session"] = votaciones["session"].astype(int)

    # 4) Columna de año (año calendario de la votación).
    votaciones["anio"] = votaciones["date"].dt.year

    # 5) Columna de gobierno. pd.cut reparte cada fecha en un intervalo:
    #    [asunción de un gobierno, asunción del siguiente). right=False hace que
    #    el día de la asunción ya cuente para el gobierno entrante.
    cortes = [pd.Timestamp(fecha) for _, fecha in GOBIERNOS] + [pd.Timestamp.max]
    nombres = [nombre for nombre, _ in GOBIERNOS]
    votaciones["gobierno"] = pd.cut(
        votaciones["date"], bins=cortes, labels=nombres, right=False
    )
    # Las votaciones anteriores a 1983-12-10 quedan con gobierno vacío (NaN).

    # 6) Temas: nombre en español.
    temas["tema"] = temas["short_name"].map(TEMAS)

    return votos, votaciones, temas


def verificar_total_argentina(votos):
    """Control de calidad: Argentina debe tener 6.133 votos en toda la base."""
    total = (votos["country"] == "Argentina").sum()
    assert total == TOTAL_ARGENTINA_ESPERADO, (
        f"Argentina tiene {total} votos, se esperaban {TOTAL_ARGENTINA_ESPERADO}"
    )
    return total


def construir_base():
    """
    Devuelve (base, temas_largo):

    - base: una fila por votación desde 1983-12-10, con columnas de contexto
      (rcid, fecha, anio, gobierno, importantvote) y una columna por país con su voto
      ("yes", "no", "abstain" o NaN si no votó).
    - temas_largo: una fila por votación y tema. Una votación con dos temas aparece
      dos veces; una votación sin tema no aparece.
    """
    votos, votaciones, temas = limpiar(*cargar_datos())
    verificar_total_argentina(votos)

    # Nos quedamos solo con los cuatro países y les ponemos el nombre en español.
    votos = votos[votos["country"].isin(PAISES)].copy()
    votos["pais"] = votos["country"].map(PAISES)

    # pivot: pasa de formato "largo" (una fila por país y votación) a "ancho"
    # (una fila por votación, una columna por país). Si un país no votó, queda NaN.
    ancho = votos.pivot(index="rcid", columns="pais", values="vote").reset_index()

    # Unimos con la información de cada votación. how="left" parte de la tabla de
    # votaciones: así también quedan las votaciones donde Argentina estuvo ausente.
    columnas = ["rcid", "date", "anio", "gobierno", "session", "importantvote", "short"]
    base = votaciones[columnas].merge(ancho, on="rcid", how="left")
    base = base.rename(columns={"date": "fecha", "short": "titulo"})

    # Período de análisis: desde la asunción de Alfonsín.
    base = base[base["fecha"] >= INICIO_ANALISIS].reset_index(drop=True)

    # Tabla de temas para el análisis temático (inner = solo votaciones con tema).
    temas_largo = base.merge(temas[["rcid", "tema"]], on="rcid", how="inner")

    return base, temas_largo


if __name__ == "__main__":
    # Permite correr este archivo solo, para revisar la base limpia.
    base, temas_largo = construir_base()
    print(f"Votaciones desde {INICIO_ANALISIS.date()}: {len(base)}")
    print(f"Votos emitidos por Argentina: {base['Argentina'].notna().sum()}")
    print(base.groupby("gobierno", observed=True)["Argentina"].count())
