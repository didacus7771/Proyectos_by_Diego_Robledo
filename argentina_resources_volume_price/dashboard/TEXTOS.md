# Textos del dashboard (aprobados por Diego el 2026-11-23)

Copia literal de la sección 4 de `RED NEURONAL/P-Sectores/prompts/fase-4a.txt`, una sección por página y en el mismo orden.

## P1. Respuesta

**Título:** Desde 2010, ganadería e hidrocarburos ganaron peso por volumen y lo perdieron por precio

**Subtítulo:** Cambio de la participación en el valor agregado bruto, 2010-2025 (puntos porcentuales) · descomposición LMDI · INDEC, base 2004

**Cómo leerlo:** El cambio de cada rama se divide en dos partes que suman exactamente el total. El efecto volumen indica si la rama produjo más o menos que el resto de la economía; el efecto precio, si sus precios subieron más o menos que el promedio. Ejemplo: ganadería perdió 0,13 puntos: ganó 0,47 por volumen y perdió 0,60 por precio.

**Para tener en cuenta:** La minería metalífera es la excepción: ganó por precio (+0,20) y perdió por volumen (−0,16). 2024 es dato provisorio y 2025 preliminar. Con promedios 2010-2012 contra 2023-2025, el patrón se mantiene.

## P2. Participación

**Título:** A precios corrientes, la ganadería pesa más que en volumen; los hidrocarburos, menos desde 2022

**Subtítulo:** % del VAB a precios básicos · precios corrientes y precios de 2004 · 2010-2025 · INDEC

**Cómo leerlo:** La línea a precios corrientes usa los precios de cada año; la de volumen, los precios fijos de 2004. Si la primera está arriba, los precios de la rama subieron más que el promedio desde 2004. En el índice de precio relativo (2004 = 1), un 1,44 significa que el precio de la rama subió 44 % más que el del total; no que sea 44 % más cara.

**Para tener en cuenta:** "Cría de animales" no incluye frigoríficos ni lácteos. La rama de hidrocarburos incluye carbón y turba. El litio no figura aparte.

## P3. Año por año

**Título:** En ganadería, el precio explica la mayor parte del movimiento en 14 de cada 15 años

**Subtítulo:** Cambio anual de la participación (pp) en efecto volumen y efecto precio · 2011-2025 · bloques fijos de 5 años

**Cómo leerlo:** Cada barra es un año: la parte de volumen y la de precio suman el cambio total, marcado con un punto. La tabla acumula los mismos efectos en bloques de 5 años, fijados antes de mirar los resultados.

**Para tener en cuenta:** En hidrocarburos y minería el precio domina 9 de 15 años. El bloque 2020-2025 termina en un año preliminar.

## P4. Motores del crecimiento

**Título:** Entre 2011 y 2025, hidrocarburos sumó 0,87 puntos de aporte al crecimiento real; ganadería, 0,44; minería, −0,04

**Subtítulo:** Aporte de cada rama al crecimiento anual del VAB a precios de 2004 (pp) · control con ponderaciones del año anterior

**Cómo leerlo:** Las barras de cada año muestran cuántos puntos del crecimiento real aportó cada grupo, y los cuatro grupos suman el crecimiento del año. El botón "control" recalcula con los precios del año anterior: si el signo coincide, la conclusión no depende de la base 2004.

**Para tener en cuenta:** La suma de aportes anuales no es igual al crecimiento acumulado compuesto. 2020 refleja la caída general de la economía (−9,9 %).

## P5. Valor retenido

**Título:** En 2025, el 53 % del valor de producción de hidrocarburos fue valor agregado

**Subtítulo:** Valor agregado bruto / valor bruto de producción, a precios corrientes y de 2004 · 2010-2025

**Cómo leerlo:** El valor agregado es lo que queda después de restar los insumos comprados a otros sectores. Un 0,53 significa que 53 de cada 100 pesos de producción fueron valor agregado y 47, insumos. Como referencia, la refinación de petróleo tuvo el valor más bajo de la economía (0,10 en 2021).

**Para tener en cuenta:** Valor agregado no significa ingreso que queda en el país: incluye ganancias que pueden girarse al exterior.

## P6. Método y límites

**Título:** Cómo se calculó y qué no dice este tablero

**Subtítulo:** Fuente, método, cortes y límites

**Fuente:** INDEC, Dirección Nacional de Cuentas Nacionales, "Valor Bruto de Producción y Valor Agregado Bruto por rama de actividad", base 2004, publicado el 17 de septiembre de 2026 (archivo sh_VBP_VAB_09_26.xls, SHA-256 6c9677e2…a2a396).

**Método:** La participación corriente de cada rama es igual a su participación en volumen (precios de 2004) multiplicada por su precio relativo. El cambio entre dos años se reparte entre volumen y precio con la media logarítmica (método LMDI), que suma exactamente el total, sin residuo. La tarjeta muestra la mayor diferencia encontrada entre el cambio total y la suma de sus partes.

**Cortes:** Bloques fijos de 5 años (2010-2015, 2015-2020, 2020-2025) y período completo, elegidos antes de mirar los resultados; prueba de robustez con promedios de 2010-2012 y 2023-2025.

**Límites:** Base 2004, con ponderaciones de hace dos décadas. 2024 es dato provisorio y 2025 preliminar. El análisis usa el valor agregado bruto a precios básicos, no el PIB. Muestra cómo cambió cada rama, no por qué. "Cría de animales" no incluye frigoríficos ni lácteos; la rama de hidrocarburos incluye carbón y turba; el litio no figura aparte.

**Para tener en cuenta:** Ningún texto de este tablero atribuye causas: describe lo que muestran los datos del INDEC.
