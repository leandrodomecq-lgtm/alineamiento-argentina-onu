"""
analisis.py
-----------
Calcula dos indicadores de cercanía entre el voto de Argentina y el de EE.UU.,
Brasil y China:

1. Coincidencia simple: 1 si votaron igual, 0 si votaron distinto.
2. Índice de acuerdo: igual = 1; un país se abstiene y el otro no = 0,5;
   votos opuestos (sí / no) = 0.

En ambos casos, si alguno de los dos países no votó, esa votación se excluye del par.
Los resultados se expresan en porcentaje (0 a 100) y se calculan por año, por gobierno,
solo para votos clave y por tema. Se guardan en outputs/tablas (CSV + Excel).
"""

import pandas as pd

from limpieza import RAIZ, SOCIOS

CARPETA_TABLAS = RAIZ / "outputs" / "tablas"

# Convertimos cada voto en un número sobre una escala: sí = 1, abstención = 0,5, no = 0.
# Así el índice de acuerdo es 1 - |diferencia|:
#   sí-sí = 1 - 0 = 1;  sí-abstención = 1 - 0,5 = 0,5;  sí-no = 1 - 1 = 0.
ESCALA = {"yes": 1.0, "abstain": 0.5, "no": 0.0}


CONTEXTO = ["rcid", "fecha", "anio", "gobierno", "importantvote"]


def votos_a_formato_largo(base, extra=()):
    """
    Pasa de una fila por votación a una fila por votación y socio (EE.UU., Brasil,
    China), con las columnas `coincidencia` y `acuerdo` (0, 0.5 o 1).
    `extra` permite conservar columnas adicionales (por ejemplo, "tema").
    """
    columnas = CONTEXTO + list(extra)
    filas = []
    for socio in SOCIOS:
        # Solo las votaciones en las que votaron Argentina y el socio.
        ambos = base["Argentina"].notna() & base[socio].notna()
        par = base.loc[ambos, columnas].copy()
        par["pais"] = socio

        voto_arg = base.loc[ambos, "Argentina"]
        voto_socio = base.loc[ambos, socio]

        # Coincidencia simple: la comparación da True/False; astype(int) la vuelve 1/0.
        par["coincidencia"] = (voto_arg == voto_socio).astype(int)
        # Índice de acuerdo con la abstención como medio acuerdo.
        par["acuerdo"] = 1 - (voto_arg.map(ESCALA) - voto_socio.map(ESCALA)).abs()
        filas.append(par)

    # pd.concat apila las tres tablas (una por socio) una debajo de la otra.
    return pd.concat(filas, ignore_index=True)


def resumir(largo, por):
    """
    Agrupa por las columnas de `por` (más el país) y calcula:
    cantidad de votaciones comparables y los dos indicadores en porcentaje.
    """
    tabla = (
        largo.groupby(por + ["pais"], observed=True)  # observed=True: solo grupos que existen
        .agg(
            n_votaciones=("coincidencia", "size"),
            coincidencia_pct=("coincidencia", "mean"),
            acuerdo_pct=("acuerdo", "mean"),
        )
        .reset_index()
    )
    # El promedio de ceros y unos es una proporción; por 100 es un porcentaje.
    tabla[["coincidencia_pct", "acuerdo_pct"]] = (
        tabla[["coincidencia_pct", "acuerdo_pct"]].mul(100).round(1)
    )
    # Ordenamos los países siempre igual: EE.UU., Brasil, China.
    tabla["pais"] = pd.Categorical(tabla["pais"], categories=SOCIOS, ordered=True)
    return tabla.sort_values(por + ["pais"]).reset_index(drop=True)


def calcular_tablas(base, temas_largo):
    """Devuelve un diccionario {nombre_de_tabla: DataFrame} con todos los indicadores."""
    largo = votos_a_formato_largo(base)
    # En temas_largo cada votación aparece una vez por tema, así que una votación
    # con dos temas suma en los dos.
    largo_temas = votos_a_formato_largo(temas_largo, extra=["tema"])
    clave = largo[largo["importantvote"] == 1]

    # Para el gráfico anual: fecha promedio de las votaciones de cada año. La AG vota
    # casi todo entre septiembre y diciembre, así que ubicar el punto en esa fecha
    # (y no el 1 de enero) lo deja del lado correcto del cambio de gobierno.
    anual = resumir(largo, ["anio"])
    fecha_media = largo.groupby("anio")["fecha"].mean().dt.date.rename("fecha_media")
    anual = anual.merge(fecha_media, on="anio")

    return {
        "anual": anual,
        "gobierno": resumir(largo, ["gobierno"]),
        "clave_anual": resumir(clave, ["anio"]),
        "clave_gobierno": resumir(clave, ["gobierno"]),
        "tema_anual": resumir(largo_temas, ["tema", "anio"]),
        "tema_gobierno": resumir(largo_temas, ["tema", "gobierno"]),
        "tema_periodo": resumir(largo_temas, ["tema"]),
        "clave_periodo": resumir(clave.assign(periodo="1983-2020"), ["periodo"]),
        "total_periodo": resumir(largo.assign(periodo="1983-2020"), ["periodo"]),
    }


# --- Guardado -----------------------------------------------------------------

# Hojas del Excel: una por indicador y corte. (tabla de origen, columna de valor)
HOJAS_EXCEL = {
    "Coincidencia por año": ("anual", "coincidencia_pct"),
    "Acuerdo por año": ("anual", "acuerdo_pct"),
    "Coincidencia por gobierno": ("gobierno", "coincidencia_pct"),
    "Acuerdo por gobierno": ("gobierno", "acuerdo_pct"),
    "Coinc. votos clave por año": ("clave_anual", "coincidencia_pct"),
    "Acuerdo votos clave por año": ("clave_anual", "acuerdo_pct"),
    "Coinc. votos clave x gobierno": ("clave_gobierno", "coincidencia_pct"),
    "Acuerdo votos clave x gobierno": ("clave_gobierno", "acuerdo_pct"),
    "Coincidencia por tema": ("tema_periodo", "coincidencia_pct"),
    "Acuerdo por tema": ("tema_periodo", "acuerdo_pct"),
    "Coincidencia tema x año": ("tema_anual", "coincidencia_pct"),
    "Acuerdo tema x año": ("tema_anual", "acuerdo_pct"),
    "Coincidencia tema x gobierno": ("tema_gobierno", "coincidencia_pct"),
    "Acuerdo tema x gobierno": ("tema_gobierno", "acuerdo_pct"),
}

NOTAS_EXCEL = [
    ["Alineamiento de Argentina en la Asamblea General de la ONU (10/12/1983 - 14/01/2020)"],
    ["Fuente: Voeten, Strezhnev y Bailey, United Nations General Assembly Voting Data, Harvard Dataverse (CC0)."],
    ["Coincidencia: % de votaciones en que Argentina y el otro país votaron igual."],
    ["Acuerdo: igual = 1, uno se abstiene = 0,5, votos opuestos = 0; promedio en %."],
    ["Se excluyen las votaciones en que alguno de los dos países no votó."],
    ["Columnas 'n ...': cantidad de votaciones comparables. Con n bajo, el porcentaje es poco estable."],
    ["Votos clave: importantvote = 1 (lista del Departamento de Estado de EE.UU.)."],
    ["Una votación con varios temas cuenta en cada uno de sus temas."],
]


def a_formato_ancho(tabla, valor):
    """Una columna por país para el valor elegido, más una columna n por país."""
    no_indice = ("pais", "n_votaciones", "coincidencia_pct", "acuerdo_pct", "fecha_media")
    indice = [c for c in tabla.columns if c not in no_indice]
    valores = tabla.pivot_table(index=indice, columns="pais", values=valor, observed=True)
    cantidades = tabla.pivot_table(index=indice, columns="pais", values="n_votaciones", observed=True)
    cantidades.columns = [f"n {p}" for p in cantidades.columns]
    ancho = pd.concat([valores, cantidades], axis=1).reset_index()
    ancho.columns.name = None
    return ancho


def guardar_tablas(tablas):
    """Guarda cada tabla como CSV y arma un Excel con una hoja por indicador."""
    CARPETA_TABLAS.mkdir(parents=True, exist_ok=True)

    # CSV en formato "largo" (ordenado, fácil de volver a cargar con pandas).
    # utf-8-sig agrega una marca que hace que Excel lea bien los acentos.
    for nombre, tabla in tablas.items():
        tabla.to_csv(CARPETA_TABLAS / f"{nombre}.csv", index=False, encoding="utf-8-sig")

    # Excel en formato "ancho": más cómodo para leer a simple vista.
    ruta_excel = CARPETA_TABLAS / "indicadores_alineamiento_argentina.xlsx"
    with pd.ExcelWriter(ruta_excel, engine="openpyxl") as escritor:
        pd.DataFrame(NOTAS_EXCEL).to_excel(escritor, sheet_name="Notas", index=False, header=False)
        for hoja, (origen, valor) in HOJAS_EXCEL.items():
            a_formato_ancho(tablas[origen], valor).to_excel(escritor, sheet_name=hoja, index=False)
    return ruta_excel


def verificar(base, tablas):
    """Controles de calidad. Si algo falla, el programa se detiene con un mensaje."""
    # 1) Votos de Argentina en el período analizado (lo verificado en la exploración).
    votos_arg = base["Argentina"].notna().sum()
    assert votos_arg == 3488, f"Argentina tiene {votos_arg} votos en el período, se esperaban 3488"

    for nombre, t in tablas.items():
        # 2) Todos los porcentajes entre 0 y 100.
        for col in ("coincidencia_pct", "acuerdo_pct"):
            assert t[col].between(0, 100).all(), f"{nombre}.{col} fuera de 0-100"
        # 3) El acuerdo nunca puede ser menor que la coincidencia: suma lo mismo
        #    cuando los votos son iguales y además suma 0,5 por las abstenciones.
        assert (t["acuerdo_pct"] >= t["coincidencia_pct"]).all(), f"{nombre}: acuerdo < coincidencia"

    # 4) Las votaciones por gobierno suman lo mismo que por año (para cada país).
    por_gob = tablas["gobierno"].groupby("pais", observed=True)["n_votaciones"].sum()
    por_anio = tablas["anual"].groupby("pais", observed=True)["n_votaciones"].sum()
    assert (por_gob == por_anio).all(), "Los totales por gobierno y por año no coinciden"

    # 5) Ninguna comparación puede tener más votaciones que los votos de Argentina.
    assert (por_gob <= votos_arg).all()
    return votos_arg, por_gob
