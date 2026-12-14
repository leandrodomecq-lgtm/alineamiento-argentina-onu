"""
datos_onu.py
------------
Descarga la base oficial de votaciones de la Asamblea General de la ONU (Biblioteca
Dag Hammarskjöld) y genera dos extractos livianos, que son los que usa el análisis:

- ONU/onu_resoluciones.csv: una fila por resolución votada (fecha, sesión, símbolo,
  título, tema de agenda, descriptores temáticos y totales de la votación).
- ONU/onu_votos_4paises.csv: el voto de Argentina, EE.UU., Brasil y China en cada una.

El archivo original pesa unos 370 MB y no se sube al repositorio (además, su licencia
es "uso no comercial, con atribución"). Los extractos sí están en el repositorio, así
que para correr el análisis NO hace falta descargar nada. Este script solo se usa para
actualizar los datos cuando la ONU publique una versión nueva.

Uso:  python src/datos_onu.py
"""

import hashlib
import sys
import urllib.request
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parents[1]
CARPETA_DATOS = RAIZ / "ONU"

# --- Versión de la base -------------------------------------------------------
# Para actualizar: cambiar estas tres líneas por las de la versión nueva
# (están en https://digitallibrary.un.org/record/4060887).
VERSION = "6 (15/10/2026): resoluciones 1 (11/12/1946) a 81/1 (17/09/2026)"
URL = ("https://digitallibrary.un.org/api/v1/record/4060887/files/"
       "2026_10_15_votes_ga.csv/download/?version=1")
MD5 = "8a732d77571ff50888c9b42031d86afc"

ARCHIVO_ORIGINAL = CARPETA_DATOS / "undl" / "2026_10_15_votes_ga.csv"
EXTRACTO_RESOLUCIONES = CARPETA_DATOS / "onu_resoluciones.csv"
EXTRACTO_VOTOS = CARPETA_DATOS / "onu_votos_4paises.csv"

# Códigos ISO de 3 letras de los países analizados.
CODIGOS = ["ARG", "USA", "BRA", "CHN"]

COLUMNAS_RESOLUCION = [
    "undl_id", "date", "session", "resolution", "draft", "title", "agenda_title",
    "subjects", "total_yes", "total_no", "total_abstentions", "total_non_voting", "total_ms",
]


def md5(ruta):
    """Huella del archivo, para comprobar que la descarga está completa y sin cambios."""
    h = hashlib.md5()
    with open(ruta, "rb") as f:
        for bloque in iter(lambda: f.read(1 << 20), b""):
            h.update(bloque)
    return h.hexdigest()


def descargar():
    """Descarga el CSV original si todavía no está en ONU/undl/."""
    if ARCHIVO_ORIGINAL.exists():
        print(f"Ya descargado: {ARCHIVO_ORIGINAL.name}")
    else:
        ARCHIVO_ORIGINAL.parent.mkdir(parents=True, exist_ok=True)
        print(f"Descargando {ARCHIVO_ORIGINAL.name} (~370 MB)...")
        pedido = urllib.request.Request(URL, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(pedido) as respuesta, open(ARCHIVO_ORIGINAL, "wb") as f:
            while bloque := respuesta.read(1 << 20):
                f.write(bloque)
    huella = md5(ARCHIVO_ORIGINAL)
    assert huella == MD5, f"El archivo descargado no coincide (md5 {huella}). Borrarlo y reintentar."


def generar_extractos():
    """Lee el CSV original y escribe los dos extractos."""
    original = pd.read_csv(ARCHIVO_ORIGINAL, dtype=str, keep_default_na=False)

    # Una fila por resolución. Los datos de la resolución se repiten en cada fila
    # de país, así que tomamos la primera aparición de cada undl_id.
    resoluciones = original[COLUMNAS_RESOLUCION].drop_duplicates("undl_id")

    votos = original.loc[original["ms_code"].isin(CODIGOS), ["undl_id", "ms_code", "ms_vote"]]

    resoluciones.to_csv(EXTRACTO_RESOLUCIONES, index=False, encoding="utf-8")
    votos.to_csv(EXTRACTO_VOTOS, index=False, encoding="utf-8")
    return original, resoluciones, votos


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    descargar()
    original, resoluciones, votos = generar_extractos()
    print(f"Versión: {VERSION}")
    print(f"Filas del original: {len(original):,}")
    print(f"Resoluciones: {len(resoluciones):,} -> {EXTRACTO_RESOLUCIONES.name}")
    print(f"Votos de {', '.join(CODIGOS)}: {len(votos):,} -> {EXTRACTO_VOTOS.name}")


if __name__ == "__main__":
    main()
