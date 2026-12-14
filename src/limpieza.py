"""
limpieza.py
-----------
Carga los extractos de la base oficial de votaciones de la Asamblea General de la ONU
(Biblioteca Dag Hammarskjöld; ver datos_onu.py), corrige los tipos de datos y agrega:
el año, el gobierno argentino en funciones, los temas (temas.py) y la marca de voto
clave (tomada de la base de Voeten, que llega hasta 2019).

Resultado principal: `construir_base()` devuelve una tabla con UNA FILA POR RESOLUCIÓN
votada (desde la asunción de Alfonsín) y una columna con el voto de cada país analizado,
más la posición mayoritaria de la Asamblea en esa resolución.
"""

from pathlib import Path

import pandas as pd

from temas import clasificar, cruzar_con_voeten, validar_contra_voeten

# --- Rutas -------------------------------------------------------------------
# Path(__file__) es la ruta de este archivo; .parents[1] sube a la carpeta del proyecto.
# Así el script funciona sin importar desde qué carpeta se lo ejecute.
RAIZ = Path(__file__).resolve().parents[1]
CARPETA_DATOS = RAIZ / "ONU"

# --- Parámetros del análisis ---------------------------------------------------
# Código ISO del país en la base -> nombre para mostrar en tablas y gráficos.
PAISES = {
    "ARG": "Argentina",
    "USA": "EE.UU.",
    "BRA": "Brasil",
    "CHN": "China",
}
SOCIOS = ["EE.UU.", "Brasil", "China"]  # países con los que comparamos a Argentina

# Votos de la base de la ONU. "X" = no votó (ausente o sin derecho a voto): se trata
# como dato faltante, igual que una ausencia.
VOTOS = {"Y": "yes", "N": "no", "A": "abstain"}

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
    ("Milei", "2023-12-10"),
]
INICIO_ANALISIS = pd.Timestamp(GOBIERNOS[0][1])

# Los votos clave (lista del Departamento de Estado de EE.UU.) vienen de la base de
# Voeten, que termina en enero de 2020. Después de esta fecha no hay dato.
FIN_VOTOS_CLAVE = pd.Timestamp("2019-12-31")

# Controles de calidad (verificados al explorar la versión 6 de la base, oct. 2026).
TOTAL_RESOLUCIONES_ESPERADO = 5730  # resoluciones votadas en toda la base (1946-2026)
TOTAL_ARGENTINA_ESPERADO = 5730  # filas de Argentina: una por resolución (incluye "X")


def cargar_datos():
    """Lee los extractos de la ONU y las tablas de Voeten que se usan para votos clave."""
    resoluciones = pd.read_csv(CARPETA_DATOS / "onu_resoluciones.csv", keep_default_na=False,
                               na_values={"session": [""]})
    votos = pd.read_csv(CARPETA_DATOS / "onu_votos_4paises.csv")
    voeten = pd.read_csv(CARPETA_DATOS / "un_roll_calls.csv")
    temas_voeten = pd.read_csv(CARPETA_DATOS / "un_roll_call_issues.csv")
    return resoluciones, votos, voeten, temas_voeten


def limpiar(resoluciones, votos):
    """Corrige los tipos de datos y agrega año y gobierno a cada resolución."""
    # .copy() evita modificar los DataFrames originales por accidente.
    resoluciones = resoluciones.copy()
    votos = votos.copy()

    # 1) La fecha viene como texto: la convertimos a tipo fecha (datetime).
    resoluciones["date"] = pd.to_datetime(resoluciones["date"])

    # 2) Columna de año (año calendario de la votación).
    resoluciones["anio"] = resoluciones["date"].dt.year

    # 3) Columna de gobierno. pd.cut reparte cada fecha en un intervalo:
    #    [asunción de un gobierno, asunción del siguiente). right=False hace que
    #    el día de la asunción ya cuente para el gobierno entrante.
    cortes = [pd.Timestamp(fecha) for _, fecha in GOBIERNOS] + [pd.Timestamp.max]
    nombres = [nombre for nombre, _ in GOBIERNOS]
    resoluciones["gobierno"] = pd.cut(
        resoluciones["date"], bins=cortes, labels=nombres, right=False
    )
    # Las votaciones anteriores a 1983-12-10 quedan con gobierno vacío (NaN).

    # 4) Votos: Y/N/A -> yes/no/abstain. "X" (no votó) queda como NaN.
    assert set(votos["ms_vote"]) <= {"Y", "N", "A", "X"}, "Hay códigos de voto inesperados"
    votos["vote"] = votos["ms_vote"].map(VOTOS)
    votos["pais"] = votos["ms_code"].map(PAISES)

    return resoluciones, votos


def verificar_totales(resoluciones, votos):
    """Control de calidad: tamaño de la base y una fila por país y resolución."""
    assert len(resoluciones) == TOTAL_RESOLUCIONES_ESPERADO, (
        f"Hay {len(resoluciones)} resoluciones, se esperaban {TOTAL_RESOLUCIONES_ESPERADO}"
    )
    assert resoluciones["undl_id"].is_unique, "Hay resoluciones repetidas"
    total_arg = (votos["ms_code"] == "ARG").sum()
    assert total_arg == TOTAL_ARGENTINA_ESPERADO, (
        f"Argentina tiene {total_arg} filas, se esperaban {TOTAL_ARGENTINA_ESPERADO}"
    )
    assert not votos.duplicated(["undl_id", "ms_code"]).any(), "Hay votos repetidos"


def posicion_mayoritaria(resoluciones):
    """
    Posición de la mayoría de la Asamblea en cada resolución: la opción (sí, no o
    abstención) que sumó más votos según los totales de la base. Si dos opciones
    empatan, queda vacía (NaN). Como la base solo trae resoluciones aprobadas, casi
    siempre es "yes".
    """
    totales = resoluciones[["total_yes", "total_no", "total_abstentions"]].set_axis(
        ["yes", "no", "abstain"], axis=1)
    mayoria = totales.idxmax(axis=1)
    empate = totales.eq(totales.max(axis=1), axis=0).sum(axis=1) > 1
    return mayoria.mask(empate)


def construir_base():
    """
    Devuelve (base, temas_largo, validacion_temas):

    - base: una fila por resolución desde 1983-12-10, con columnas de contexto
      (undl_id, fecha, anio, gobierno, importantvote, titulo), la posición mayoritaria
      de la Asamblea (mayoria) y la cantidad de votos en contra (total_no), y una
      columna por país con su voto ("yes", "no", "abstain" o NaN si no votó).
      importantvote es NaN desde 2020 (no hay dato).
    - temas_largo: una fila por resolución y tema. Una resolución con dos temas
      aparece dos veces; una resolución sin tema no aparece.
    - validacion_temas: comparación de la clasificación de temas con la de Voeten.
    """
    resoluciones, votos, voeten, temas_voeten = cargar_datos()
    verificar_totales(resoluciones, votos)
    resoluciones, votos = limpiar(resoluciones, votos)

    # pivot: pasa de formato "largo" (una fila por país y resolución) a "ancho"
    # (una fila por resolución, una columna por país). Si un país no votó, queda NaN.
    ancho = votos.pivot(index="undl_id", columns="pais", values="vote").reset_index()
    ancho.columns.name = None

    # Votos clave: se buscan las resoluciones en la base de Voeten. Las de hasta 2019
    # que no aparecen ahí (3%) se toman como "no clave"; desde 2020 no hay dato.
    clave, temas_voeten_largo = cruzar_con_voeten(resoluciones, voeten, temas_voeten)
    resoluciones["importantvote"] = resoluciones["undl_id"].map(clave)
    hasta_2019 = resoluciones["date"] <= FIN_VOTOS_CLAVE
    resoluciones.loc[hasta_2019, "importantvote"] = resoluciones.loc[hasta_2019, "importantvote"].fillna(0)

    resoluciones["mayoria"] = posicion_mayoritaria(resoluciones)

    columnas = ["undl_id", "date", "anio", "gobierno", "session", "importantvote", "resolution", "title",
                "mayoria", "total_no"]
    base = resoluciones[columnas].merge(ancho, on="undl_id", how="left")
    base = base.rename(columns={"date": "fecha", "title": "titulo", "resolution": "simbolo"})

    # Período de análisis: desde la asunción de Alfonsín.
    base = base[base["fecha"] >= INICIO_ANALISIS].reset_index(drop=True)
    assert base["mayoria"].notna().all(), "Hay resoluciones del período sin posición mayoritaria"

    # Temas por palabras clave, sobre todas las resoluciones del período.
    temas = clasificar(resoluciones[resoluciones["undl_id"].isin(base["undl_id"])])
    temas_largo = base.merge(temas[["undl_id", "tema"]], on="undl_id", how="inner")

    # Validación de los temas contra Voeten (resoluciones del período que están en las dos).
    comunes = clave.index.intersection(base["undl_id"])
    validacion = validar_contra_voeten(temas, temas_voeten_largo, comunes)

    return base, temas_largo, validacion


if __name__ == "__main__":
    # Permite correr este archivo solo, para revisar la base limpia.
    import sys

    sys.stdout.reconfigure(encoding="utf-8")
    base, temas_largo, validacion = construir_base()
    print(f"Resoluciones desde {INICIO_ANALISIS.date()}: {len(base)}")
    print(f"Votos emitidos por Argentina: {base['Argentina'].notna().sum()}")
    print(base.groupby("gobierno", observed=True)["Argentina"].count())
    print(validacion.to_string(index=False))
