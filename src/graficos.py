"""
graficos.py
-----------
Genera tres gráficos PNG en outputs/graficos a partir de las tablas de analisis.py:

1. Línea de coincidencia anual de Argentina con EE.UU., Brasil y China, con bandas
   que marcan cada gobierno.
2. Barras de coincidencia por gobierno.
3. Mapa de calor tema x gobierno de la coincidencia con EE.UU.

Formato pensado para LinkedIn: 16:9, alta resolución y letra grande.
"""

import matplotlib

matplotlib.use("Agg")  # dibuja a archivo, sin abrir ventanas
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from limpieza import GOBIERNOS, RAIZ, SOCIOS

CARPETA_GRAFICOS = RAIZ / "outputs" / "graficos"

# --- Estilo -------------------------------------------------------------------
# Colores fijos por país (siempre el mismo color para el mismo país). Son los tres
# primeros de una paleta probada para que se distingan también con daltonismo.
COLORES = {"EE.UU.": "#257de0", "Brasil": "#f47230", "China": "#00b894"}
TEXTO = "#191919"
TEXTO_SECUNDARIO = "#666666"
GRILLA = "#e6e6e6"
BANDA = "#f3f3f3"
FUENTE = ("Fuente: UN Dag Hammarskjöld Library, UN General Assembly Voting Data (v6, oct. 2026). "
          "Elaboración propia.")
# Etiquetas de los gobiernos para el eje X: nombre y años en dos líneas, para que no se pisen.
ETIQUETAS = {
    "Alfonsín": "Alfonsín\n1983-89",
    "Menem": "Menem\n1989-99",
    "De la Rúa": "De la Rúa\n1999-01",
    "Transición 2002-03": "Transición\n2001-03",
    "N. Kirchner": "N. Kirchner\n2003-07",
    "C. Fernández": "C. Fernández\n2007-15",
    "Macri": "Macri\n2015-19",
    "A. Fernández": "A. Fernández\n2019-23",
    "Milei": "Milei\n2023-26*",
}
N_MINIMO = 10  # por debajo de esta cantidad de votaciones, el porcentaje es poco confiable

plt.rcParams.update(
    {
        "figure.figsize": (12, 6.75),  # 16:9
        "figure.dpi": 100,
        "savefig.dpi": 200,  # 2400 x 1350 px
        "font.size": 13,
        "axes.titlesize": 20,
        "axes.titleweight": "bold",
        "axes.titlelocation": "left",
        "axes.labelsize": 13,
        "axes.edgecolor": GRILLA,
        "axes.labelcolor": TEXTO_SECUNDARIO,
        "xtick.color": TEXTO_SECUNDARIO,
        "ytick.color": TEXTO_SECUNDARIO,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "text.color": TEXTO,
    }
)


def _pie_de_figura(fig, nota="", margen_inferior=0.14):
    """Agrega la fuente (y una nota opcional) abajo a la izquierda.

    margen_inferior deja espacio libre debajo del gráfico para que la nota no
    se superponga con las etiquetas del eje X.
    """
    fig.subplots_adjust(bottom=margen_inferior)
    texto = FUENTE if not nota else f"{nota}\n{FUENTE}"
    fig.text(0.01, 0.01, texto, fontsize=10, color=TEXTO_SECUNDARIO, ha="left", va="bottom")


def _guardar(fig, nombre):
    CARPETA_GRAFICOS.mkdir(parents=True, exist_ok=True)
    ruta = CARPETA_GRAFICOS / nombre
    fig.savefig(ruta, bbox_inches="tight", facecolor="white")
    plt.close(fig)  # libera memoria
    return ruta


def grafico_linea_anual(anual):
    """Coincidencia anual con los tres países y bandas por gobierno."""
    datos = anual[anual["n_votaciones"] >= N_MINIMO].copy()  # descarta años con muy pocas votaciones
    datos["fecha_media"] = pd.to_datetime(datos["fecha_media"])

    fig, ax = plt.subplots()

    # Bandas grises alternadas: una por gobierno, con el nombre arriba.
    inicios = [pd.Timestamp(f) for _, f in GOBIERNOS]
    fin = datos["fecha_media"].max() + pd.Timedelta(days=120)
    finales = inicios[1:] + [fin]
    for k, ((nombre, _), ini, fin_gob) in enumerate(zip(GOBIERNOS, inicios, finales)):
        if k % 2 == 0:
            ax.axvspan(ini, fin_gob, color=BANDA, zorder=0, lw=0)
        ax.axvline(ini, color="#cfcfcf", lw=0.8, zorder=1)
        # Nombres en dos alturas para que no se pisen los gobiernos cortos.
        altura = 103 if k % 2 == 0 else 98
        etiqueta = ETIQUETAS[nombre].split("\n")[0]  # sin los años, para que entre
        ax.text(ini + (fin_gob - ini) / 2, altura, etiqueta, ha="center", va="bottom",
                fontsize=10.5, color=TEXTO_SECUNDARIO)

    # Una línea por país, con el nombre escrito al final de la línea.
    for pais in SOCIOS:
        serie = datos[datos["pais"] == pais]
        ax.plot(serie["fecha_media"], serie["coincidencia_pct"], color=COLORES[pais],
                lw=2.2, marker="o", markersize=4.5, zorder=3, label=pais)
        ultimo = serie.iloc[-1]
        ax.annotate(f"{pais} {ultimo['coincidencia_pct']:.0f}%",
                    (ultimo["fecha_media"], ultimo["coincidencia_pct"]),
                    xytext=(8, 0), textcoords="offset points", va="center",
                    fontsize=12, fontweight="bold", color=TEXTO)

    ax.set_ylim(0, 110)
    ax.set_yticks(range(0, 101, 20))
    ax.yaxis.set_major_formatter(lambda v, _: f"{v:.0f}%")
    ax.grid(axis="y", color=GRILLA, lw=0.8)
    ax.set_axisbelow(True)
    # Cada año se marca debajo de su propio punto (no el 1 de enero), para que la
    # etiqueta "1991" quede justo bajo el dato de 1991.
    marcas = datos.drop_duplicates("anio").set_index("anio")["fecha_media"]
    ultimo_anio = marcas.index.max()
    # Cada 4 años, más el último; se saltea una marca regular si queda pegada al último.
    anios = [a for a in marcas.index if (a - 1984) % 4 == 0 and ultimo_anio - a >= 3] + [ultimo_anio]
    ax.set_xticks(marcas.loc[anios], [str(a) for a in anios])
    ax.set_xlim(inicios[0] - pd.Timedelta(days=200), fin + pd.Timedelta(days=500))
    ax.set_ylabel("Votaciones en las que Argentina votó igual")
    ax.legend(loc="lower left", frameon=False, ncol=3, fontsize=12)

    ax.set_title(f"¿Con quién vota Argentina en la ONU? Coincidencia anual, "
                 f"{datos['anio'].min()}-{datos['anio'].max()}", pad=34)
    _pie_de_figura(fig, "Coincidencia simple: % de resoluciones de la Asamblea General votadas con el mismo voto "
                        "(sí, no o abstención). Cada punto es un año, ubicado en la fecha\n"
                        "promedio de sus votaciones (casi siempre noviembre-diciembre). 2026: datos hasta el 17/09.")
    return _guardar(fig, "1_coincidencia_anual.png")


def grafico_barras_gobierno(gobierno):
    """Barras agrupadas: coincidencia promedio por gobierno con cada país."""
    nombres = [n for n, _ in GOBIERNOS]
    x = np.arange(len(nombres))
    ancho = 0.27

    fig, ax = plt.subplots()
    for k, pais in enumerate(SOCIOS):
        serie = gobierno[gobierno["pais"] == pais].set_index("gobierno").reindex(nombres)
        posiciones = x + (k - 1) * ancho
        barras = ax.bar(posiciones, serie["coincidencia_pct"], width=ancho * 0.9,
                        color=COLORES[pais], label=pais, zorder=2)
        # Valor sobre cada barra (letra en gris oscuro, no en el color de la serie).
        ax.bar_label(barras, fmt="%.0f", padding=2, fontsize=10, color=TEXTO)

    ax.set_xticks(x, [ETIQUETAS[n] for n in nombres], fontsize=10.5)
    ax.set_ylim(0, 105)
    ax.yaxis.set_major_formatter(lambda v, _: f"{v:.0f}%")
    ax.grid(axis="y", color=GRILLA, lw=0.8)
    ax.set_axisbelow(True)
    ax.set_ylabel("Votaciones en las que Argentina votó igual")
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, 1.07), ncol=3, frameon=False, fontsize=13)
    ax.set_title("Coincidencia de voto de Argentina en la ONU por gobierno", pad=36)
    _pie_de_figura(fig, "Coincidencia simple sobre todas las votaciones de cada gobierno. "
                        "* Milei: datos hasta el 17/09/2026 (gobierno en curso).",
                   margen_inferior=0.2)
    return _guardar(fig, "2_coincidencia_por_gobierno.png")


def grafico_calor_temas(tema_gobierno, pais="EE.UU."):
    """Mapa de calor tema x gobierno de la coincidencia con un país."""
    datos = tema_gobierno[tema_gobierno["pais"] == pais]
    nombres = [n for n, _ in GOBIERNOS]
    # Ordenamos los temas de menor a mayor coincidencia en todo el período.
    orden = (datos.assign(p=datos["coincidencia_pct"] * datos["n_votaciones"])
             .groupby("tema")[["p", "n_votaciones"]].sum())
    temas = (orden["p"] / orden["n_votaciones"]).sort_values().index.tolist()

    valores = datos.pivot(index="tema", columns="gobierno", values="coincidencia_pct").reindex(index=temas, columns=nombres)
    cantidades = datos.pivot(index="tema", columns="gobierno", values="n_votaciones").reindex(index=temas, columns=nombres)

    fig, ax = plt.subplots()
    # Escala secuencial de un solo color (azul): más oscuro = más coincidencia.
    mapa = matplotlib.colors.LinearSegmentedColormap.from_list(
        "azules", ["#f4f9ff", "#cce3fd", "#84b9f3", "#338ced", "#1b64be", "#0e3d7e"])
    img = ax.imshow(valores.to_numpy(dtype=float), cmap=mapa, vmin=0, vmax=100, aspect="auto")

    # Número dentro de cada celda; color de letra según lo oscuro del fondo.
    for i in range(len(temas)):
        for j in range(len(nombres)):
            v, n = valores.iat[i, j], cantidades.iat[i, j]
            if pd.isna(v):
                continue
            poco = n < N_MINIMO
            color = "white" if v >= 55 else TEXTO
            ax.text(j, i - 0.1, f"{v:.0f}%{'*' if poco else ''}", ha="center", va="center",
                    fontsize=13, fontweight="bold", color=color)
            ax.text(j, i + 0.25, f"n={int(n)}", ha="center", va="center", fontsize=9, color=color)

    ax.set_xticks(range(len(nombres)), [ETIQUETAS[n] for n in nombres], fontsize=10)
    ax.set_yticks(range(len(temas)), temas, fontsize=12.5)
    ax.tick_params(length=0)
    for lado in ax.spines.values():
        lado.set_visible(False)
    # Líneas blancas finas entre celdas.
    ax.set_xticks(np.arange(-0.5, len(nombres)), minor=True)
    ax.set_yticks(np.arange(-0.5, len(temas)), minor=True)
    ax.grid(which="minor", color="white", lw=2)
    ax.tick_params(which="minor", length=0)

    barra = fig.colorbar(img, ax=ax, fraction=0.03, pad=0.02)
    barra.outline.set_visible(False)
    barra.ax.yaxis.set_major_formatter(lambda v, _: f"{v:.0f}%")

    ax.set_title(f"Coincidencia de voto con {pais} por tema y gobierno", pad=14)
    _pie_de_figura(fig, f"% de votaciones con el mismo voto. n = votaciones comparables. "
                        f"* menos de {N_MINIMO} votaciones: interpretar con cautela. "
                        "Una votación con varios temas cuenta en cada uno.\n"
                        "Temas asignados por palabras clave (ver README).",
                   margen_inferior=0.2)
    return _guardar(fig, "3_calor_temas_eeuu.png")


def generar_graficos(tablas):
    """Genera los tres gráficos y devuelve sus rutas."""
    return [
        grafico_linea_anual(tablas["anual"]),
        grafico_barras_gobierno(tablas["gobierno"]),
        grafico_calor_temas(tablas["tema_gobierno"]),
    ]
