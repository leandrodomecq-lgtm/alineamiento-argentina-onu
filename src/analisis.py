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
solo para votos clave (hasta 2019) y por tema.

Además, calcula un tercer indicador para cada uno de los cuatro países:

3. Voto con la mayoría: % de votaciones en que el país votó igual que la mayoría de
   la Asamblea (la opción que sumó más votos). Como la mayoría de los 193 miembros
   pertenece al Sur Global, sirve como aproximación a la cercanía con ese bloque.

Todo se guarda en outputs/tablas (CSV + Excel).
"""

import io
import zipfile

import pandas as pd

from limpieza import GOBIERNOS, RAIZ, SOCIOS

CARPETA_TABLAS = RAIZ / "outputs" / "tablas"

# Convertimos cada voto en un número sobre una escala: sí = 1, abstención = 0,5, no = 0.
# Así el índice de acuerdo es 1 - |diferencia|:
#   sí-sí = 1 - 0 = 1;  sí-abstención = 1 - 0,5 = 0,5;  sí-no = 1 - 1 = 0.
ESCALA = {"yes": 1.0, "abstain": 0.5, "no": 0.0}

# Etiquetas de los recortes "período completo".
PERIODO = "1983-2026"
PERIODO_CLAVE = "1983-2019"

# Control de calidad: votos emitidos por Argentina desde el 10/12/1983 (sin contar "X").
VOTOS_ARGENTINA_ESPERADOS = 3893

# Voto con la mayoría: se calcula para Argentina y para los tres socios.
PAISES_MAYORIA = ["Argentina"] + SOCIOS
# Dos etapas para comparar: antes y durante el gobierno de Milei.
INICIO_MILEI = pd.Timestamp(dict(GOBIERNOS)["Milei"])
ETAPAS = ["1983-2023 (Alfonsín a A. Fernández)", "2023-2026 (Milei)"]


def asignar_etapa(fechas):
    """Etapa de cada votación según su fecha: antes o desde la asunción de Milei."""
    return pd.Categorical((fechas >= INICIO_MILEI).map({False: ETAPAS[0], True: ETAPAS[1]}),
                          categories=ETAPAS, ordered=True)


CONTEXTO = ["undl_id", "fecha", "anio", "gobierno", "importantvote"]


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
    # Votos clave: solo hay dato hasta 2019 (importantvote es NaN desde 2020).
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
        "etapa": resumir(largo.assign(etapa=asignar_etapa(largo["fecha"])), ["etapa"]),
        "clave_periodo": resumir(clave.assign(periodo=PERIODO_CLAVE), ["periodo"]),
        "total_periodo": resumir(largo.assign(periodo=PERIODO), ["periodo"]),
    }


# --- Voto con la mayoría de la Asamblea -----------------------------------------

def mayoria_formato_largo(base):
    """
    Una fila por votación y país (Argentina, EE.UU., Brasil, China), solo si el país
    votó, con tres marcas (1 = sí, 0 = no):
    - con_mayoria: votó igual que la mayoría de la Asamblea.
    - en_contra: votó "no". Como la base solo trae resoluciones aprobadas, es un voto
      en contra de una resolución que la Asamblea aprobó.
    - minoria_igual_eeuu: no votó con la mayoría y votó igual que EE.UU.
    """
    filas = []
    for pais in PAISES_MAYORIA:
        voto = base[pais]
        votó = voto.notna()
        par = base.loc[votó, ["undl_id", "fecha", "anio", "gobierno"]].copy()
        par["pais"] = pais
        con_mayoria = voto[votó] == base.loc[votó, "mayoria"]
        par["con_mayoria"] = con_mayoria.astype(int)
        par["en_contra"] = (voto[votó] == "no").astype(int)
        par["minoria_igual_eeuu"] = (~con_mayoria & (voto[votó] == base.loc[votó, "EE.UU."])).astype(int)
        filas.append(par)
    largo = pd.concat(filas, ignore_index=True)
    largo["etapa"] = asignar_etapa(largo["fecha"])
    return largo


def resumir_mayoria(largo, por):
    """Cantidad de votos, % con la mayoría y conteos de votos en contra y en minoría con EE.UU."""
    tabla = (
        largo.groupby(por + ["pais"], observed=True)
        .agg(
            n_votaciones=("con_mayoria", "size"),
            con_mayoria_pct=("con_mayoria", "mean"),
            en_contra_n=("en_contra", "sum"),
            minoria_igual_eeuu_n=("minoria_igual_eeuu", "sum"),
        )
        .reset_index()
    )
    tabla["con_mayoria_pct"] = tabla["con_mayoria_pct"].mul(100).round(1)
    tabla["pais"] = pd.Categorical(tabla["pais"], categories=PAISES_MAYORIA, ordered=True)
    return tabla.sort_values(por + ["pais"]).reset_index(drop=True)


def calcular_mayoria(base):
    """Devuelve {nombre_de_tabla: DataFrame} con el voto con la mayoría por año, gobierno y etapa."""
    largo = mayoria_formato_largo(base)
    return {
        "mayoria_anual": resumir_mayoria(largo, ["anio"]),
        "mayoria_gobierno": resumir_mayoria(largo, ["gobierno"]),
        "mayoria_etapa": resumir_mayoria(largo, ["etapa"]),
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
    "Coincidencia por etapa": ("etapa", "coincidencia_pct"),
    "Acuerdo por etapa": ("etapa", "acuerdo_pct"),
    "Con la mayoría por gobierno": ("mayoria_gobierno", "con_mayoria_pct"),
    "Con la mayoría por año": ("mayoria_anual", "con_mayoria_pct"),
    "Con la mayoría por etapa": ("mayoria_etapa", "con_mayoria_pct"),
}

NOTAS_EXCEL = [
    ["Alineamiento de Argentina en la Asamblea General de la ONU (10/12/1983 - 17/09/2026)"],
    ["Fuente: UN Dag Hammarskjöld Library, United Nations General Assembly Voting Data, versión 6 (oct. 2026),"
     " https://digitallibrary.un.org/record/4060887. Uso no comercial, con atribución."],
    ["Unidad: votación final de cada resolución aprobada por votación registrada (no incluye párrafos,"
     " enmiendas ni proyectos rechazados)."],
    ["Coincidencia: % de votaciones en que Argentina y el otro país votaron igual."],
    ["Acuerdo: igual = 1, uno se abstiene = 0,5, votos opuestos = 0; promedio en %."],
    ["Se excluyen las votaciones en que alguno de los dos países no votó."],
    ["Columnas 'n ...': cantidad de votaciones comparables. Con n bajo, el porcentaje es poco estable."],
    ["Votos clave: lista del Departamento de Estado de EE.UU., tomada de la base de Voeten, Strezhnev y"
     " Bailey (Harvard Dataverse, CC0). Solo hasta 2019."],
    ["Temas: clasificación propia por palabras clave en descriptores, agenda y título (ver hoja 'Validación temas')."],
    ["Una votación con varios temas cuenta en cada uno de sus temas. 2026: datos parciales (hasta el 17/09)."],
    ["Con la mayoría: % de votaciones en que el país votó igual que la opción más votada de la Asamblea"
     " (sí, no o abstención). Se excluyen las votaciones en que el país no votó."],
]


def a_formato_ancho(tabla, valor):
    """Una columna por país para el valor elegido, más una columna n por país."""
    no_indice = ("pais", "n_votaciones", "coincidencia_pct", "acuerdo_pct", "fecha_media",
                 "con_mayoria_pct", "en_contra_n", "minoria_igual_eeuu_n")
    indice = [c for c in tabla.columns if c not in no_indice]
    valores = tabla.pivot_table(index=indice, columns="pais", values=valor, observed=True)
    cantidades = tabla.pivot_table(index=indice, columns="pais", values="n_votaciones", observed=True)
    cantidades.columns = [f"n {p}" for p in cantidades.columns]
    ancho = pd.concat([valores, cantidades], axis=1).reset_index()
    ancho.columns.name = None
    return ancho


def guardar_tablas(tablas, validacion_temas):
    """Guarda cada tabla como CSV y arma un Excel con una hoja por indicador.
    `tablas` incluye las de coincidencia y acuerdo y las de voto con la mayoría."""
    CARPETA_TABLAS.mkdir(parents=True, exist_ok=True)

    # CSV en formato "largo" (ordenado, fácil de volver a cargar con pandas).
    # utf-8-sig agrega una marca que hace que Excel lea bien los acentos.
    for nombre, tabla in tablas.items():
        tabla.to_csv(CARPETA_TABLAS / f"{nombre}.csv", index=False, encoding="utf-8-sig")
    validacion_temas.to_csv(CARPETA_TABLAS / "validacion_temas.csv", index=False, encoding="utf-8-sig")

    # Excel en formato "ancho": más cómodo para leer a simple vista.
    # Se arma primero en memoria: ver guardar_si_cambio.
    ruta_excel = CARPETA_TABLAS / "indicadores_alineamiento_argentina.xlsx"
    memoria = io.BytesIO()
    with pd.ExcelWriter(memoria, engine="openpyxl") as escritor:
        pd.DataFrame(NOTAS_EXCEL).to_excel(escritor, sheet_name="Notas", index=False, header=False)
        for hoja, (origen, valor) in HOJAS_EXCEL.items():
            a_formato_ancho(tablas[origen], valor).to_excel(escritor, sheet_name=hoja, index=False)
        validacion_temas.to_excel(escritor, sheet_name="Validación temas", index=False)
    guardar_si_cambio(ruta_excel, memoria.getvalue())
    return ruta_excel


def contenido_xlsx(archivo):
    """Partes internas de un .xlsx (que es un zip), sin docProps/core.xml,
    donde openpyxl anota la fecha y hora en que se guardó."""
    with zipfile.ZipFile(archivo) as zip_xlsx:
        return {nombre: zip_xlsx.read(nombre) for nombre in zip_xlsx.namelist() if nombre != "docProps/core.xml"}


def guardar_si_cambio(ruta, nuevo):
    """Escribe el Excel solo si cambió su contenido. openpyxl graba en cada corrida
    la fecha de guardado (y el zip, la hora de cada parte), así que reescribirlo
    siempre haría que git lo marque como modificado aunque los datos sean iguales."""
    if ruta.exists() and contenido_xlsx(ruta) == contenido_xlsx(io.BytesIO(nuevo)):
        return
    ruta.write_bytes(nuevo)


def verificar(base, tablas):
    """Controles de calidad. Si algo falla, el programa se detiene con un mensaje."""
    # 1) Votos de Argentina en el período analizado (lo verificado en la exploración).
    votos_arg = base["Argentina"].notna().sum()
    assert votos_arg == VOTOS_ARGENTINA_ESPERADOS, (
        f"Argentina tiene {votos_arg} votos en el período, se esperaban {VOTOS_ARGENTINA_ESPERADOS}"
    )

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


def verificar_mayoria(base, mayoria):
    """Controles de calidad del voto con la mayoría."""
    por_gob = mayoria["mayoria_gobierno"]
    assert por_gob["con_mayoria_pct"].between(0, 100).all(), "con_mayoria_pct fuera de 0-100"
    # Los conteos no pueden superar la cantidad de votos.
    for col in ("en_contra_n", "minoria_igual_eeuu_n"):
        assert (por_gob[col] <= por_gob["n_votaciones"]).all(), f"{col} mayor que n_votaciones"
    # Cada país: votos por gobierno = por año = por etapa = votos emitidos en la base.
    for pais in PAISES_MAYORIA:
        emitidos = base[pais].notna().sum()
        for nombre, t in mayoria.items():
            n = t.loc[t["pais"] == pais, "n_votaciones"].sum()
            assert n == emitidos, f"{nombre}: {pais} suma {n} votos, se esperaban {emitidos}"
    # En las tablas de Argentina, esos votos son los ya verificados.
    assert base["Argentina"].notna().sum() == VOTOS_ARGENTINA_ESPERADOS
    return mayoria["mayoria_etapa"]
