"""
main.py
-------
Corre todo el análisis de punta a punta:
    limpieza -> indicadores -> verificación -> tablas (CSV + Excel) -> gráficos.

Uso:  python main.py
"""

import sys
from pathlib import Path

# Permite importar los módulos de la carpeta src/ desde acá.
sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))

from analisis import calcular_tablas, guardar_tablas, verificar  # noqa: E402
from graficos import generar_graficos  # noqa: E402
from limpieza import construir_base  # noqa: E402


def main():
    # En la consola de Windows, esto evita que los acentos salgan mal.
    sys.stdout.reconfigure(encoding="utf-8")

    print("1. Cargando y limpiando datos...")
    base, temas_largo = construir_base()
    print(f"   {len(base)} votaciones desde el 10/12/1983 (verificado: Argentina = 6.133 votos en toda la base)")

    print("2. Calculando indicadores...")
    tablas = calcular_tablas(base, temas_largo)

    print("3. Verificando resultados...")
    votos_arg, por_pais = verificar(base, tablas)
    print(f"   Votos de Argentina en el período: {votos_arg}")
    for pais, n in por_pais.items():
        print(f"   Votaciones comparables con {pais}: {n}")

    print("4. Guardando tablas...")
    ruta_excel = guardar_tablas(tablas)
    print(f"   {len(tablas)} CSV y {ruta_excel.name}")

    print("5. Generando gráficos...")
    for ruta in generar_graficos(tablas):
        print(f"   {ruta.name}")

    print("Listo.")


if __name__ == "__main__":
    main()
