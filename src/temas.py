"""
temas.py
--------
Clasifica cada resolución en seis temas a partir de su texto descriptivo: los
descriptores temáticos de la Biblioteca Dag Hammarskjöld (`subjects`), el tema de
agenda (`agenda_title`) y el título (`title`).

Los seis temas son los de la base de Voeten, Strezhnev y Bailey, la referencia en la
literatura. La base de la ONU no trae esos códigos, así que se asignan con reglas de
palabras clave. Una resolución puede tener varios temas o ninguno.

Para saber cuánto se parece esta clasificación a la de Voeten, `validar_contra_voeten`
compara las dos en las resoluciones de 1983-2019 que están en ambas bases.
"""

import re

import pandas as pd

# Código -> nombre en español (mismos códigos que Voeten).
TEMAS = {
    "me": "Conflicto palestino",
    "nu": "Armas nucleares",
    "di": "Control de armas y desarme",
    "hr": "Derechos humanos",
    "co": "Colonialismo",
    "ec": "Desarrollo económico",
}

# Una expresión regular por tema. Se buscan en mayúsculas sobre el texto unido.
# \b = borde de palabra (evita, por ejemplo, que "ARMS" encuentre "FARMS").
REGLAS = {
    "me": r"PALESTIN|ISRAEL|UNRWA|SYRIAN GOLAN|JERUSALEM|MIDDLE EAST SITUATION"
          r"|INTERIM FORCE IN LEBANON|\bUNIFIL\b|\bGAZA\b",
    "nu": r"NUCLEAR|FISSIONABLE",
    # El desarme nuclear también es desarme: una resolución nuclear cuenta en los dos.
    "di": r"DISARMAMENT|\bARMS\b|WEAPON|LANDMINES|MUNITIONS|MISSILE|NUCLEAR|FISSIONABLE",
    "hr": r"HUMAN RIGHTS|RACIAL DISCRIMINATION|RACISM|RIGHTS OF THE CHILD|CAPITAL PUNISHMENT"
          r"|EXECUTIONS|TORTURE|RIGHT TO (?:DEVELOPMENT|FOOD)|MERCENARIES|RELIGIOUS INTOLERANCE"
          r"|XENOPHOBIA|NAZISM|DISAPPEAR",
    "co": r"DECOLONIZATION|NON-SELF-GOVERNING|SELF-DETERMINATION|COLONIAL|TRUST TERRITOR"
          r"|NAMIBIA|MALVINAS|MAYOTTE|NATIONAL LIBERATION",
    # "ECONOMIC" sin contar el Consejo Económico y Social (sus informes tratan de todo),
    # y "DEVELOPMENT" sin contar el vínculo desarme-desarrollo (es desarme).
    "ec": r"ECONOMIC(?! AND SOCIAL COUNCIL)|DEVELOPMENT(?!.*DISARMAMENT)|\bTRADE\b"
          r"|EXTERNAL DEBT|GLOBALIZATION|AGENDA 21|POVERTY|FINANCIAL|EMBARGO|COERCIVE",
}


def texto_resolucion(resoluciones):
    """Une descriptores, tema de agenda y título en un solo texto en mayúsculas."""
    partes = ["subjects", "agenda_title", "title"]
    return resoluciones[partes].fillna("").agg(" | ".join, axis=1).str.upper()


def clasificar(resoluciones):
    """
    Devuelve una tabla larga con una fila por resolución y tema: columnas `undl_id`,
    `codigo` y `tema`. Las resoluciones sin tema no aparecen.
    """
    texto = texto_resolucion(resoluciones)
    filas = []
    for codigo, patron in REGLAS.items():
        tiene = texto.str.contains(patron, regex=True)
        filas.append(pd.DataFrame({"undl_id": resoluciones.loc[tiene, "undl_id"], "codigo": codigo}))
    largo = pd.concat(filas, ignore_index=True)
    largo["tema"] = largo["codigo"].map(TEMAS)
    return largo


def validar_contra_voeten(temas_largo, temas_voeten, comunes):
    """
    Compara la clasificación propia con la de Voeten, tema por tema, en las
    resoluciones que están en las dos bases (`comunes`: sus undl_id;
    `temas_voeten`: columnas undl_id, codigo).

    - precisión: de las que marcamos con el tema, % que Voeten también marca;
    - cobertura (recall): de las que Voeten marca, % que también marcamos;
    - F1: promedio armónico de las dos (1 = coincidencia perfecta).
    """
    comunes = set(comunes)
    propia = temas_largo[temas_largo["undl_id"].isin(comunes)]
    temas_voeten = temas_voeten[temas_voeten["undl_id"].isin(comunes)]
    filas = []
    for codigo, nombre in TEMAS.items():
        a = set(propia.loc[propia["codigo"] == codigo, "undl_id"])
        b = set(temas_voeten.loc[temas_voeten["codigo"] == codigo, "undl_id"])
        ambos = len(a & b)
        precision = ambos / len(a) if a else float("nan")
        cobertura = ambos / len(b) if b else float("nan")
        f1 = 2 * precision * cobertura / (precision + cobertura) if ambos else 0.0
        filas.append({"tema": nombre, "n_voeten": len(b), "n_propia": len(a),
                      "precision_pct": round(100 * precision, 1),
                      "cobertura_pct": round(100 * cobertura, 1),
                      "f1": round(f1, 2)})
    return pd.DataFrame(filas)


def _clave_simbolo(simbolo):
    """
    Lleva los símbolos de resolución de las dos bases a una forma común, para cruzarlas.
    ONU: "A/RES/39/148[K]", "A/RES/39/236[SectionXIV]", "A/RES/ES-10/19".
    Voeten: "R/39/148K", "R/39/236/XIV", "ESS/10/19" (y desde 2016 también "A/RES/...").
    """
    s = str(simbolo).upper().strip()
    s = re.sub(r"^A/RES/|^R/", "", s)
    s = re.sub(r"^ESS/(\d+)/", r"ES-\1/", s)
    s = re.sub(r"^SS/(\d+)/", r"S-\1/", s)
    s = s.replace("SECTION", "").replace("[", "").replace("]", "")
    s = re.sub(r"^([^/]+/\d+)/", r"\1", s)  # 39/236/XIV -> 39/236XIV
    return re.sub(r"[^A-Z0-9/\-]", "", s)


def cruzar_con_voeten(resoluciones, votaciones_voeten, temas_voeten):
    """
    Busca cada resolución de la ONU en la base de Voeten (que llega hasta enero de 2020).
    Devuelve:
    - clave: serie undl_id -> importantvote (1 si alguna votación de Voeten de esa
      resolución es voto clave). Su índice son las resoluciones encontradas en Voeten;
    - temas: tabla larga (undl_id, codigo) con los temas de Voeten de esas resoluciones.
    Voeten tiene varias votaciones por resolución (párrafos, enmiendas): se unen todas.
    """
    v = votaciones_voeten.dropna(subset=["unres"]).copy()
    v["clave"] = v["unres"].map(_clave_simbolo)
    r = resoluciones[["undl_id", "resolution"]].copy()
    r["clave"] = r["resolution"].map(_clave_simbolo)
    cruce = r.merge(v[["rcid", "clave", "importantvote"]], on="clave", how="inner")

    clave = cruce.groupby("undl_id")["importantvote"].max().fillna(0).astype(int)
    temas = (cruce.merge(temas_voeten[["rcid", "short_name"]], on="rcid")
             .rename(columns={"short_name": "codigo"})[["undl_id", "codigo"]]
             .drop_duplicates())
    return clave, temas
