# ¿Con quién vota Argentina en la ONU? Alineamiento en la Asamblea General, 1983-2026

Análisis de datos aplicado a relaciones internacionales: cómo vota Argentina en la Asamblea General de las Naciones Unidas desde el retorno de la democracia hasta el gobierno de Milei, comparado con **Estados Unidos, Brasil y China**, por año, por gobierno y por tema.

![Coincidencia anual](outputs/graficos/1_coincidencia_anual.png)

## Pregunta de investigación

1. ¿La política exterior argentina en la ONU cambia con cada gobierno o muestra continuidad como **política de Estado**?
2. ¿Con quién se alinea Argentina: EE.UU., Brasil o China? ¿Y vota con la mayoría de la Asamblea, en la que predomina el Sur Global?
3. ¿El alineamiento varía según el tema (Medio Oriente, desarme, derechos humanos, etc.)?

## Datos

- **Fuente principal:** United Nations Dag Hammarskjöld Library, *United Nations General Assembly Voting Data: resolutions 1 (11 December 1946) to 81/1 (17 September 2026)*, versión 6 (15/10/2026), [digitallibrary.un.org/record/4060887](https://digitallibrary.un.org/record/4060887). Es la base oficial de la ONU. Licencia: uso no comercial, con atribución.
- **Fuente complementaria:** Erik Voeten, Anton Strezhnev y Michael Bailey, *United Nations General Assembly Voting Data*, Harvard Dataverse (CC0), en la versión del paquete de R `unvotes` (hasta enero de 2020). Se usa para dos cosas: la marca de **voto clave** y la **validación** de la clasificación de temas.
- **Archivos** (carpeta `ONU/`):
  - `onu_resoluciones.csv`: una fila por resolución votada (fecha, sesión, símbolo, título, tema de agenda, descriptores temáticos y totales). Es un extracto de la base de la ONU.
  - `onu_votos_4paises.csv`: el voto de Argentina, EE.UU., Brasil y China en cada resolución. También es un extracto de la base de la ONU.
  - `un_roll_calls.csv` y `un_roll_call_issues.csv`: votaciones y temas de Voeten (`un_votes.csv` queda como referencia, pero el análisis ya no lo usa).
- **Cobertura:** la base de la ONU tiene 5.730 resoluciones votadas entre 1946 y el 17/09/2026. El análisis empieza con la asunción de Alfonsín (**10/12/1983**): desde entonces hay **3.968** resoluciones, y Argentina votó en **3.893**.
- **¿Por qué se cambió de fuente?** La versión anterior de este análisis usaba la base de Voeten, que termina en enero de 2020. Voeten dejó de publicar los votos uno por uno en 2024. La base de la ONU llega hasta 2026 y permite incluir completos los gobiernos de A. Fernández y Milei con un solo criterio para toda la serie.

## Metodología

**Unidad de análisis.** La votación final de cada resolución aprobada por votación registrada, en la que votaron Argentina y el país comparado. La base de la ONU no incluye votaciones por párrafo, enmiendas ni proyectos rechazados. Si alguno de los dos países no votó (código `X`: ausente o sin derecho a voto), esa resolución se excluye del par. Por eso la cantidad de votaciones comparables cambia según el país: 3.878 con EE.UU., 3.874 con Brasil y 3.808 con China.

**Indicadores** (los dos se expresan de 0 a 100):

| Indicador | Cómo se calcula |
|---|---|
| **Coincidencia simple** | Votaron igual = 1; votaron distinto = 0. Se promedia. |
| **Índice de acuerdo** | Votaron igual = 1; uno se abstiene y el otro no = 0,5; votos opuestos (sí/no) = 0. Se promedia. Es el criterio habitual en la literatura sobre votaciones en la AG. |

Los dos indicadores de pares se calculan para cuatro recortes:
- **por año y por gobierno**, con todas las votaciones;
- **solo con votos clave**, entre 1983 y 2019;
- **por tema** (seis temas);
- **para el período completo** y **por etapa** (1983-2023 y Milei).

**Voto con la mayoría de la Asamblea.** Un tercer indicador, que no compara pares de países: el % de votaciones en que un país votó igual que la mayoría de la Asamblea, es decir, la opción (sí, no o abstención) que sumó más votos en esa resolución según los totales de la base. Se calcula para Argentina y los tres socios, por año, por gobierno y por etapa (1983-2023 y Milei), excluyendo las votaciones en que el país no votó. Como el G77 reúne a más de 130 de los 193 miembros, la mayoría de la Asamblea sirve como aproximación a la posición del Sur Global. Las tablas también cuentan los votos en contra (`en_contra_n`) y las veces que el país quedó en minoría votando igual que EE.UU. (`minoria_igual_eeuu_n`; para EE.UU. es simplemente su cantidad de votos en minoría).

**Gobiernos.** Cada votación se asigna al gobierno en funciones en la fecha en que se votó. El día de asunción cuenta para el gobierno entrante.

| Gobierno | Desde | Resoluciones | Votos de Argentina |
|---|---|---|---|
| Alfonsín | 10/12/1983 | 854 | 842 |
| Menem | 08/07/1989 | 826 | 815 |
| De la Rúa | 10/12/1999 | 151 | 151 |
| Transición 2002-03 (Puerta, Rodríguez Saá, Caamaño, Duhalde) | 21/12/2001 | 81 | 81 |
| N. Kirchner | 25/05/2003 | 355 | 355 |
| C. Fernández | 10/12/2007 | 609 | 608 |
| Macri | 10/12/2015 | 324 | 324 |
| A. Fernández | 10/12/2019 | 413 | 413 |
| Milei (en curso; datos hasta el 17/09/2026) | 10/12/2023 | 355 | 304 |

**Votos clave.** Son los de la lista anual del Departamento de Estado de EE.UU. La marca viene de la base de Voeten (`importantvote = 1`): cada resolución de la ONU se buscó en esa base por su símbolo, y se encontró el 97% de las de 1983-2019. Las que no aparecen se toman como "no clave". Desde 2020 no hay dato, así que este recorte termina en 2019.

**Temas.** La base de la ONU no trae los seis temas de Voeten, que son la referencia en la literatura. Por eso se asignan con reglas de palabras clave sobre tres campos: los descriptores temáticos de la biblioteca de la ONU, el tema de agenda y el título (`src/temas.py`). Una resolución puede tener varios temas o ninguno; 617 de las 3.968 no tienen tema. Para medir cuánto se parece esta clasificación a la de Voeten, se compararon las dos en las 3.180 resoluciones de 1983-2019 que están en ambas bases (`validacion_temas.csv`):

| Tema | Precisión | Cobertura | F1 |
|---|---|---|---|
| Conflicto palestino | 94,6% | 98,6% | 0,97 |
| Armas nucleares | 96,4% | 95,2% | 0,96 |
| Control de armas y desarme | 78,5% | 96,2% | 0,86 |
| Desarrollo económico | 71,8% | 76,9% | 0,74 |
| Derechos humanos | 73,8% | 78,1% | 0,76 |
| Colonialismo | 78,2% | 55,6% | 0,65 |

*Precisión: de las resoluciones que se marcan con el tema, % que Voeten también marca. Cobertura: de las que marca Voeten, % que también se marcan acá. F1: combinación de las dos (1 = coincidencia perfecta).*

La coincidencia es casi total en Medio Oriente y armas nucleares, y más baja en colonialismo. La diferencia en colonialismo es de criterio: Voeten codifica como "colonialismo" muchas resoluciones sobre los territorios ocupados por Israel, que acá se clasifican como conflicto palestino y derechos humanos. A la vez, acá se incluyen como colonialismo cuestiones que Voeten deja sin tema, como Namibia, Mayotte y Malvinas.

**Limpieza.** Se hicieron estas correcciones:
- Las fechas se convirtieron de texto a tipo fecha.
- Los votos `Y`/`N`/`A` se recodificaron como sí/no/abstención. `X` (no votó) se trata como ausencia.
- Se comprobó que hubiera una sola fila por país y resolución, y que no aparecieran códigos de voto inesperados.

## Hallazgos principales

1. **Hasta 2023, Argentina votó mucho más cerca de Brasil y China que de EE.UU.** En todo el período 1983-2026 coincidió con Brasil en el **80,6%** de las votaciones, con China en el **73,2%** y con EE.UU. en el **23,5%**. Con el índice de acuerdo, los valores son 88,3%, 82,7% y 36,3%. *(tabla `total_periodo`)*

2. **Durante cuarenta años hubo continuidad de fondo, con variaciones de grado.** Entre Alfonsín y A. Fernández, la coincidencia con Brasil nunca bajó del **75,2%** (Menem) y la coincidencia con EE.UU. nunca superó el **27,7%** (A. Fernández). El orden Brasil > China > EE.UU. se mantuvo en los ocho gobiernos. *(tabla `gobierno`)*

3. **Con Milei, el patrón se invierte: es la primera ruptura completa de la serie.** Bajo Milei, Argentina coincide con EE.UU. en el **62,7%** de las votaciones, con Brasil en el **36,6%** y con China en el **31,1%**. Por primera vez desde 1983, EE.UU. pasa al primer lugar. En 2024, el primer año completo de Milei, la coincidencia con EE.UU. llega a **73,4%**, el máximo de la serie. El resultado se sostiene con otros criterios. Si se dejan afuera las votaciones de diciembre de 2023, la coincidencia con EE.UU. es de 66,1%. Si las 51 ausencias de Argentina bajo Milei se cuentan como desacuerdo, es de 53,7%, contra 31,4% con Brasil y 26,6% con China. *(tablas `gobierno` y `anual`)*

   ![Coincidencia por gobierno](outputs/graficos/2_coincidencia_por_gobierno.png)

4. **El quiebre anterior más marcado fue el giro de Menem en 1991, y fue de grado.** De 1990 a 1991, la coincidencia anual con Brasil cayó de **97,6%** a **62,5%** y la coincidencia con China de **89,0%** a **54,4%**. En los mismos años, el acuerdo con EE.UU. subió de **24,1%** a **45,1%**. Aun así, la coincidencia con EE.UU. no superó el 36,8% en ningún año de Menem. *(tabla `anual`)*

5. **En los votos clave para EE.UU. (1983-2019) el panorama era más parejo.** En las 389 votaciones clave en las que votaron Argentina y EE.UU., la coincidencia con EE.UU. fue de **46,3%**, a la par de la de China (**48,6%**). Brasil siguió primero, con **78,1%**. *(tabla `clave_periodo`)*

   Por gobierno, en esas votaciones Argentina coincidió más con EE.UU. que con China bajo dos gobiernos:

   | Gobierno | EE.UU. | China |
   |---|---|---|
   | Menem | 53,8% | 39,2% |
   | Macri | 55,6% | 41,7% |

   Bajo los demás gobiernos coincidió más con China. Bajo C. Fernández la diferencia fue mínima: 47,4% con EE.UU. y 48,5% con China. *(tabla `clave_gobierno`)*

6. **El tema importa, y con Milei el cambio más fuerte está en Medio Oriente.** En todo el período, la coincidencia con EE.UU. es mínima en **colonialismo (7,2%)** y en el **conflicto palestino (7,8%)**, y máxima en **control de armas y desarme (27,6%)** y **derechos humanos (27,5%)**. *(tabla `tema_periodo`)*

   En el conflicto palestino, la coincidencia con EE.UU. había quedado entre 0% y 11,4% en todos los gobiernos, y fue de 0% con C. Fernández, Macri y A. Fernández. Con Milei sube a **68,6%**, y la coincidencia con Brasil y con China cae al 11,4%. Colonialismo es el único tema en el que Milei sigue más cerca de Brasil y China (71,4% con cada uno) que de EE.UU. (19,0%). *(tabla `tema_gobierno`)*

   ![Mapa de calor tema x gobierno](outputs/graficos/3_calor_temas_eeuu.png)

7. **Hasta 2023 Argentina votó casi siempre con la mayoría de la Asamblea; con Milei, menos de la mitad de las veces.** Entre 1983 y 2023, Argentina votó con la mayoría en el **85,9%** de las 3.589 votaciones en que participó, con un mínimo de 74,4% bajo Menem. Bajo Milei, en el **41,1%** de 304. En esos cuarenta años votó en contra de 20 resoluciones que la Asamblea aprobó (14 de ellas con Menem, ninguna con Macri ni con A. Fernández); bajo Milei, de **131**. De las 179 veces que quedó en minoría bajo Milei, en 136 votó igual que EE.UU. En el mismo período, Brasil votó con la mayoría en el 93,2% de los casos, China en el 82,2% y EE.UU. en el 16,1%. *(tablas `mayoria_gobierno` y `mayoria_etapa`)*

   El gráfico 4 resume el cambio comparando 1983-2023 con el gobierno de Milei. La coincidencia con Brasil baja de 84,4% a 36,6%, la de China de 76,8% a 31,1% y la de EE.UU. sube de 20,2% a 62,7% *(tabla `etapa`)*. Está en formato vertical (1080 x 1350 px) para publicarlo en redes.

   <img src="outputs/graficos/4_pendientes_mayoria_linkedin.png" alt="Pendientes 1983-2023 vs. Milei" width="480">

**Respuesta tentativa.** Entre 1983 y 2023, el voto argentino en la ONU muestra un núcleo estable que se parece a una política de Estado: cercanía con Brasil y con el bloque mayoritario del Sur Global, y distancia con EE.UU. en Medio Oriente y descolonización. Sobre ese núcleo, cada gobierno introdujo virajes de grado, que se ven sobre todo en los votos clave (Menem, Macri). El gobierno de Milei rompe ese patrón: es el primero en que Argentina vota más cerca de EE.UU. que de Brasil y China, deja de votar con la mayoría de la Asamblea en más de la mitad de los casos, y el cambio alcanza a casi todos los temas. La excepción es colonialismo, donde se mantiene la posición histórica.

## Limitaciones

- **Resoluciones por consenso.** Solo se registran las votaciones nominales. Las resoluciones aprobadas por consenso, que son la mayoría, no figuran, así que el nivel de desacuerdo se sobreestima.
- **El conjunto de votaciones cambia con el tiempo.** En 2025 hubo 192 resoluciones votadas, el doble de lo habitual, y EE.UU. votó en contra en 174 (en 2023 lo había hecho en 49 de 88). Entre ellas hay resoluciones de rutina que en otros años se votaban poco, como las de cooperación entre la ONU y organismos regionales. Esto cambia la mezcla de temas de los últimos años.
- **Ausencias de Argentina bajo Milei.** Argentina no votó en 51 de las 355 resoluciones de su gobierno, todas de 2025-2026. En las 51 EE.UU. votó en contra, y en 34 fue el único país en hacerlo. Es decir, cuando EE.UU. queda solo, Argentina tiende a no votar en lugar de acompañarlo o votar distinto. El indicador las excluye. Si se cuentan como desacuerdo, la coincidencia con EE.UU. baja de 62,7% a 53,7%, pero sigue muy por encima de la de Brasil y China.
- **Voto con la mayoría.** La mayoría de la Asamblea es una aproximación al Sur Global, no una medición directa del G77: no distingue quién forma esa mayoría en cada votación. Como la base solo trae resoluciones aprobadas, la mayoría es "sí" en 3.922 de las 3.968 resoluciones del período (en las otras 46 ganó la abstención), así que el indicador mide sobre todo el apoyo a lo que la Asamblea aprueba. También depende de qué se vota cada año (ver el punto anterior sobre 2025).
- **Resoluciones que se repiten cada año.** Muchas resoluciones (por ejemplo, las de Palestina o el embargo a Cuba) se votan todos los años con texto casi igual. Pesan mucho en los promedios aunque no reflejen decisiones nuevas.
- **Gobierno de Milei en curso.** Los datos llegan hasta el 17/09/2026: incluyen las sesiones 78 (desde diciembre de 2023), 79 y 80. 2026 tiene solo 22 votaciones comparables.
- **Coincidencia no es alineamiento causal.** Votar igual que otro país no implica seguirlo ni coordinar con él: dos países pueden coincidir por razones propias. Los indicadores describen cercanía, no explican influencia.
- **Corte por fecha.** La AG vota mucho en diciembre, así que el día de asunción define a qué gobierno se atribuyen decenas de votos. Por ejemplo, las 32 votaciones de diciembre de 2023 posteriores al 10/12 se atribuyen a Milei.
- **Votos clave.** La lista la elabora el Departamento de Estado de EE.UU. según sus propias prioridades, y solo está disponible hasta 2019.
- **Temas.** La clasificación es propia y aproximada (ver la validación en Metodología). Una votación con varios temas cuenta en cada uno. Hay celdas con pocas votaciones: en el mapa de calor se marcan con `*` las que tienen menos de 10.
- **Cambio de fuente.** Los números de 1983-2019 difieren de la versión anterior de este análisis, que usaba la base de Voeten. Esa base incluye también votaciones por párrafo y enmiendas. Por ejemplo, el pico de coincidencia con EE.UU. en 2016 (50,4% con Voeten) no aparece con las votaciones finales (29,6%).

## Cómo reproducirlo

Requiere **Python 3.11 o superior**. Desde la carpeta del proyecto, en Windows / PowerShell:

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python main.py
```

En macOS o Linux, el entorno se activa con `source .venv/bin/activate`.

`main.py` ejecuta todo en orden:
1. limpieza: carga, controles de totales (5.730 resoluciones, una fila por país y resolución), gobiernos, votos clave y temas;
2. cálculo de indicadores (coincidencia, acuerdo y voto con la mayoría);
3. controles de calidad: 3.893 votos de Argentina en el período, porcentajes entre 0 y 100, acuerdo ≥ coincidencia, totales por año iguales a los totales por gobierno, y en el voto con la mayoría, votos por año, gobierno y etapa iguales a los votos emitidos de cada país;
4. exportación de tablas, validación de temas y gráficos.

Los extractos de `ONU/` ya están en el repositorio, así que no hace falta descargar nada. Para **actualizar los datos** cuando la ONU publique una versión nueva, hay que cambiar la URL, la versión y el md5 en `src/datos_onu.py` y correr:

```powershell
python src/datos_onu.py
```

El script descarga la base completa (unos 370 MB) en `ONU/undl/`, que no se sube al repositorio, y regenera los dos extractos. Después hay que actualizar los totales esperados de los controles de calidad en `src/limpieza.py` y `src/analisis.py`.

```
├── ONU/                      extractos de la base de la ONU + tablas de Voeten (LEEME.txt)
├── src/
│   ├── datos_onu.py          descarga la base de la ONU y genera los extractos
│   ├── limpieza.py           carga, tipos, unión de tablas, año, gobierno, votos clave y mayoría
│   ├── temas.py              clasificación de temas y cruce/validación con Voeten
│   ├── analisis.py           indicadores, verificaciones y exportación de tablas
│   └── graficos.py           gráficos PNG
├── outputs/
│   ├── tablas/               14 CSV + indicadores_alineamiento_argentina.xlsx
│   └── graficos/             3 PNG 16:9 + 1 PNG vertical 4:5 para redes
├── main.py
└── requirements.txt
```

**Tablas** (`outputs/tablas/`). Los CSV de indicadores están en formato largo: una fila por período (o tema) y país, con las columnas `n_votaciones`, `coincidencia_pct` y `acuerdo_pct`. Son:
- `anual`, `gobierno`, `total_periodo` y `etapa` (1983-2023 y Milei): todas las votaciones;
- `clave_anual`, `clave_gobierno` y `clave_periodo`: solo votos clave (1983-2019);
- `tema_anual`, `tema_gobierno` y `tema_periodo`: por tema.

`mayoria_anual`, `mayoria_gobierno` y `mayoria_etapa` tienen el voto con la mayoría de la Asamblea para los cuatro países, con las columnas `n_votaciones`, `con_mayoria_pct`, `en_contra_n` y `minoria_igual_eeuu_n`.

`validacion_temas.csv` compara la clasificación de temas con la de Voeten. El Excel tiene una hoja por indicador y recorte, en formato ancho (una columna por país), más una hoja de notas y una de validación de temas.
