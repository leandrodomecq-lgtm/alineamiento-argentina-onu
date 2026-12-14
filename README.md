# ¿Con quién vota Argentina en la ONU? Alineamiento en la Asamblea General, 1983-2020

Análisis de datos aplicado a relaciones internacionales: cómo vota Argentina en la Asamblea General de las Naciones Unidas desde el retorno de la democracia, comparado con **Estados Unidos, Brasil y China**, por año, por gobierno y por tema.

![Coincidencia anual](outputs/graficos/1_coincidencia_anual.png)

## Pregunta de investigación

1. ¿La política exterior argentina en la ONU cambia con cada gobierno o muestra continuidad como **política de Estado**?
2. ¿Con quién se alinea Argentina: EE.UU., Brasil o China?
3. ¿El alineamiento varía según el tema (Medio Oriente, desarme, derechos humanos, etc.)?

## Datos

- **Fuente:** Erik Voeten, Anton Strezhnev y Michael Bailey, *United Nations General Assembly Voting Data*, Harvard Dataverse. Se usa la versión procesada por el paquete de R `unvotes` (David Robinson), con datos descargados en febrero de 2021.
- **Licencia:** CC0 (dominio público).
- **Archivos** (carpeta `ONU/`):
  - `un_votes.csv`: una fila por país y votación.
  - `un_roll_calls.csv`: una fila por votación, con fecha, sesión y marca de voto clave.
  - `un_roll_call_issues.csv`: el tema de cada votación.
- **Cobertura:** la base va de 1946 al 14/01/2020. En toda la base, Argentina registra **6.133 votos**. El análisis empieza con la asunción de Alfonsín (**10/12/1983**): desde entonces hay 3.510 votaciones, y Argentina votó en **3.488**.

## Metodología

**Unidad de análisis.** Cada votación nominal de la Asamblea General en la que votaron Argentina y el país comparado. Si alguno de los dos estuvo ausente, esa votación se excluye del par. Por eso la cantidad de votaciones comparables cambia según el país: 3.467 con EE.UU., 3.476 con Brasil y 3.391 con China.

**Indicadores** (los dos se expresan de 0 a 100):

| Indicador | Cómo se calcula |
|---|---|
| **Coincidencia simple** | Votaron igual = 1; votaron distinto = 0. Se promedia. |
| **Índice de acuerdo** | Votaron igual = 1; uno se abstiene y el otro no = 0,5; votos opuestos (sí/no) = 0. Se promedia. Es el criterio habitual en la literatura sobre votaciones en la AG. |

Cada indicador se calcula para cuatro recortes:
- **por año y por gobierno**, con todas las votaciones;
- **solo con votos clave** (`importantvote = 1`, la lista anual del Departamento de Estado de EE.UU.);
- **por tema** (los seis temas de la base);
- **para el período completo**.

**Gobiernos.** Cada votación se asigna al gobierno en funciones en la fecha en que se votó. El día de asunción cuenta para el gobierno entrante.

| Gobierno | Desde | Votos de Argentina |
|---|---|---|
| Alfonsín | 10/12/1983 | 735 |
| Menem | 08/07/1989 | 883 |
| De la Rúa | 10/12/1999 | 170 |
| Transición 2002-03 (Puerta, Rodríguez Saá, Caamaño, Duhalde) | 21/12/2001 | 107 |
| N. Kirchner | 25/05/2003 | 425 |
| C. Fernández | 10/12/2007 | 715 |
| Macri | 10/12/2015 | 370 |
| A. Fernández (datos parciales: dic. 2019 - ene. 2020) | 10/12/2019 | 83 |

**Limpieza.** Se hicieron cuatro correcciones:
- `rcid` venía como decimal en la tabla de votos; se pasó a entero, tras comprobar que no tenía decimales reales.
- Las fechas se convirtieron de texto a tipo fecha.
- Las 605 votaciones sin dato en `importantvote` se tomaron como "no clave".
- Los 144 votos de Argentina de 1983 se emitieron todos antes del 10/12, bajo la dictadura, y quedan fuera del análisis.

## Hallazgos principales

1. **Argentina vota mucho más cerca de Brasil y China que de EE.UU.** En todo el período coincidió con Brasil en el **85,2%** de las votaciones, con China en el **75,8%** y con EE.UU. en el **23,9%**. Con el índice de acuerdo, los valores son 92,3%, 85,2% y 36,7%. *(tabla `total_periodo`)*

2. **Hay continuidad de fondo, con variaciones de grado.** En los ocho gobiernos, la coincidencia con Brasil nunca baja del **75,5%** (Menem) y la coincidencia con EE.UU. nunca supera el **34,1%** (Macri). El piso de EE.UU. es el **12,0%** de Alfonsín. El orden Brasil > China > EE.UU. se mantiene en todos los gobiernos salvo el de A. Fernández, cuyos datos son parciales (China 79,0%, Brasil 75,9%). *(tabla `gobierno`)*

   ![Coincidencia por gobierno](outputs/graficos/2_coincidencia_por_gobierno.png)

3. **El quiebre más marcado de la serie es el giro de Menem en 1991.** De 1990 a 1991, la coincidencia anual con Brasil cae de **97,6%** a **62,5%** y la coincidencia con China de **89,0%** a **55,9%**. En los mismos años, el acuerdo con EE.UU. sube de **24,1%** a **45,1%**. El pico anual de coincidencia con EE.UU. es de **50,4%**, en 2016, el primer año completo de Macri. *(tabla `anual`)*

4. **En los votos clave para EE.UU. el panorama cambia.** En las 401 votaciones clave del período en las que votaron Argentina y EE.UU., la coincidencia con EE.UU. sube a **45,1%** y queda a la par de la de China (**47,7%**). Brasil sigue primero, con **75,8%**. *(tabla `clave_periodo`)*

   Por gobierno, en esas votaciones Argentina coincidió más con EE.UU. que con China bajo dos gobiernos:

   | Gobierno | EE.UU. | China |
   |---|---|---|
   | Menem | 50,0% | 35,9% |
   | Macri | 55,6% | 41,7% |

   Bajo los demás gobiernos coincidió más con China. Bajo C. Fernández la diferencia fue mínima: 47,4% con EE.UU. y 48,5% con China. *(tabla `clave_gobierno`)*

5. **El tema importa.** Con EE.UU., la coincidencia es mínima en el **conflicto palestino (5,9%)** y en **colonialismo (8,3%)**, y máxima en **control de armas y desarme (27,5%)**. Con Brasil, el tema de mayor coincidencia es **desarrollo económico (93,6%)**. *(tabla `tema_periodo`)*

   Dentro de cada gobierno, la coincidencia más alta con EE.UU. es la de desarme bajo Macri (**40,7%**). La de Palestina queda entre 0% y 12,5% en todos los gobiernos. *(tabla `tema_gobierno`)*

   ![Mapa de calor tema x gobierno](outputs/graficos/3_calor_temas_eeuu.png)

**Respuesta tentativa.** El voto argentino en la ONU muestra un núcleo estable que se parece a una política de Estado: cercanía con Brasil y con el bloque mayoritario del Sur Global, y distancia con EE.UU. en Medio Oriente y descolonización. Sobre ese núcleo, cada gobierno introduce virajes de grado, que se ven sobre todo en los votos clave (Menem, Macri). No son rupturas completas.

## Limitaciones

- **Resoluciones por consenso.** Solo se registran las votaciones nominales. Las resoluciones aprobadas por consenso, que son la mayoría, no figuran, así que el nivel de desacuerdo se sobreestima.
- **Resoluciones que se repiten cada año.** Muchas resoluciones (por ejemplo, las de Palestina o el embargo a Cuba) se votan todos los años con texto casi igual. Pesan mucho en los promedios aunque no reflejen decisiones nuevas.
- **Datos hasta enero de 2020.** El gobierno de A. Fernández tiene solo 83 votos, casi todos de diciembre de 2019, de una sesión preparada por la cancillería anterior. Además, no tiene votos clave.
- **Coincidencia no es alineamiento causal.** Votar igual que otro país no implica seguirlo ni coordinar con él: dos países pueden coincidir por razones propias. Los indicadores describen cercanía, no explican influencia.
- **Corte por fecha.** La AG vota mucho en diciembre, así que el día de asunción define a qué gobierno se atribuyen decenas de votos (por ejemplo, de las votaciones de diciembre de 2015, 41 se atribuyen a C. Fernández y 24 a Macri).
- **Votos clave.** La lista la elabora el Departamento de Estado de EE.UU. según sus propias prioridades.
- **Temas.** 911 de las 3.510 votaciones del período no tienen tema asignado, y una votación con varios temas cuenta en cada uno. Hay celdas con pocas votaciones: en el mapa de calor se marcan con `*` las que tienen menos de 10.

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
1. limpieza;
2. cálculo de indicadores;
3. controles de calidad: total de 6.133 votos de Argentina, 3.488 en el período, porcentajes entre 0 y 100, acuerdo ≥ coincidencia, y totales por año iguales a los totales por gobierno;
4. exportación de tablas y gráficos.

```
├── ONU/                      datos originales (CSV + LEEME.txt)
├── src/
│   ├── limpieza.py           carga, tipos, unión de tablas, año y gobierno
│   ├── analisis.py           indicadores, verificaciones y exportación de tablas
│   └── graficos.py           gráficos PNG
├── outputs/
│   ├── tablas/               9 CSV + indicadores_alineamiento_argentina.xlsx
│   └── graficos/             3 PNG (2400 px de ancho, 16:9)
├── main.py
└── requirements.txt
```

**Tablas** (`outputs/tablas/`). Los CSV están en formato largo: una fila por período (o tema) y país, con las columnas `n_votaciones`, `coincidencia_pct` y `acuerdo_pct`. Son:
- `anual`, `gobierno` y `total_periodo`: todas las votaciones;
- `clave_anual`, `clave_gobierno` y `clave_periodo`: solo votos clave;
- `tema_anual`, `tema_gobierno` y `tema_periodo`: por tema.

El Excel tiene una hoja por indicador y recorte, en formato ancho (una columna por país), más una hoja de notas.
