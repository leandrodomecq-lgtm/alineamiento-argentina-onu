"""
main.py
-------
Corre todo el análisis de punta a punta:
    limpieza -> indicadores (coincidencia, acuerdo y voto con la mayoría)
    -> verificación -> tablas (CSV + Excel) -> gráficos.

Uso:  python main.py
"""

import sys
from pathlib import Path

# Permite importar los módulos de la carpeta src/ desde acá.
sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))

from analisis import (  # noqa: E402
    calcular_mayoria,
    calcular_tablas,
    guardar_tablas,
    verificar,
    verificar_mayoria,
)
from graficos import generar_graficos  # noqa: E402
from limpieza import construir_base  # noqa: E402


def main():
    # En la consola de Windows, esto evita que los acentos salgan mal.
    sys.stdout.reconfigure(encoding="utf-8")

    print("1. Cargando y limpiando datos...")
    base, temas_largo, validacion_temas = construir_base()
    print(f"   {len(base)} resoluciones votadas desde el 10/12/1983 (de 5.730 en toda la base, 1946-2026)")

    print("2. Calculando indicadores...")
    tablas = calcular_tablas(base, temas_largo)
    mayoria = calcular_mayoria(base)

    print("3. Verificando resultados...")
    votos_arg, por_pais = verificar(base, tablas)
    print(f"   Votos de Argentina en el período: {votos_arg}")
    for pais, n in por_pais.items():
        print(f"   Votaciones comparables con {pais}: {n}")
    etapas = verificar_mayoria(base, mayoria)
    print("   Voto de Argentina con la mayoría de la Asamblea:")
    for _, fila in etapas[etapas["pais"] == "Argentina"].iterrows():
        print(f"   - {fila['etapa']}: {fila['con_mayoria_pct']}% de {fila['n_votaciones']} votos")

    print("4. Guardando tablas...")
    ruta_excel = guardar_tablas({**tablas, **mayoria}, validacion_temas)
    print(f"   {len(tablas) + len(mayoria) + 1} CSV y {ruta_excel.name}")
    print("   Coincidencia de la clasificación de temas con Voeten (F1, 1983-2019):")
    for _, fila in validacion_temas.iterrows():
        print(f"   - {fila['tema']}: {fila['f1']:.2f}")

    print("5. Generando gráficos...")
    for ruta in generar_graficos({**tablas, **mayoria}):
        print(f"   {ruta.name}")

    print("Listo.")


if __name__ == "__main__":
    main()
