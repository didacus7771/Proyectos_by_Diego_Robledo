# Guía de diseño del dashboard (aprobada por Diego el 2026-11-24)

Copia de la sección 1 de `RED NEURONAL/P-Sectores/prompts/fase-4a-correccion2.txt`, con los ajustes de la corrección 3 (`fase-4a-correccion3.txt`, S4 y S5). El generador (`src/generar_pbip.py`) la aplica y el verificador (`src/verificar_pbip.py`) la comprueba.

```text
1. GUÍA DE DISEÑO (aprobada por Diego el 2026-11-24)
============================================================
Escribir esta sección completa en dashboard/GUIA_DISENO.md y aplicarla en el generador.

1.1 Página: 1280 x 720 px (16:9), fondo blanco #FFFFFF. Márgenes de 24 px; separación de 16 px.

1.2 Grilla común (x, y, ancho, alto, en px), igual en las 6 páginas:
  Título de página ............ 24, 16, 1232, 72  (reserva 2 líneas aunque el texto entre en una)
  Subtítulo ................... 24, 92, 1232, 22
  Columna principal ........... 24, 126, 880, 570
  Columna lateral ............. 920, 126, 336, 570
  "Cómo leerlo" ............... 920, 126, 336, 277
  "Para tener en cuenta" ...... 920, 419, 336, 277

1.3 Letras (Segoe UI):
  Título de página ............................ 20 pt, negrita, #252423
  Subtítulo ................................... 11 pt, normal, #605E5C
  Encabezado de cuadro ("Cómo leerlo:") ....... 10 pt, negrita, #252423
  Texto de cuadro ............................. 10 pt, normal, #252423
  Texto de la página 6 ........................ 11 pt, normal (encabezados en negrita), #252423
  Título de gráfico o tabla ................... 11 pt, negrita, #252423
  Título de tarjeta ........................... 10 pt, negrita, #252423
  Valor de tarjeta ............................ 20 pt, negrita, #252423
  Encabezados de columna de tarjetas (P1) ..... 10 pt, negrita, #605E5C
  Ejes, leyendas, etiquetas de datos .......... 9 pt, normal, #605E5C
  Tablas: encabezado / valores ................ 10 pt negrita / 10 pt normal, #252423
  Selectores: título / opciones ............... 10 pt negrita / 10 pt normal, #252423

1.4 Reglas visuales:
  - Ejes: sin título en el eje vertical ni en el de años; la unidad va en el título del gráfico.
  - Líneas: rectas (sin suavizado), 2 px.
  - Gráficos de líneas con 16 años: eje de años continuo (para que no se corten las etiquetas).
    Gráficos de columnas: eje categórico.
  - Tarjetas: sin etiqueta de la medida (categoría apagada); título = nombre de la rama o el
    indicado en 1.6.
  - Selectores: sin encabezado técnico (el nombre del campo no aparece); título del visual con el
    nombre indicado; opciones sin barra de desplazamiento.
  - Colores fijos POR SERIE (no por el orden del tema): Ganadería #2A78D6, Hidrocarburos #EB6834,
    Minería metalífera #1BAF7A, Resto de la economía y Total #9A9A96 (el Total en línea punteada),
    efecto volumen #6A4C93, efecto precio #D4A017, crecimiento del año y cambio total #252423.
    Los grupos de vw_contrib_grupos ("Ganadería (A02)", etc.) usan el color de su rama.
  - Fondos: gráficos, tablas y tarjetas en blanco con borde #E1DFDD de 1 px, sin sombra;
    cuadros de texto en #F3F2F1, sin borde.
  - Sin barras de desplazamiento visibles en títulos ni cuadros.
  - Sin subtítulo automático en gráficos ni tablas; eje de años de 2010 (o 2011) a 2025.
  - Encabezado compacto en todas las páginas salvo P4: título y subtítulo juntos, sin espacio intermedio.
  - Selectores como botones de radio, en la columna derecha.
  - Los cuadros de título no tapan el texto del subtítulo.
  - Superposiciones restantes aceptadas: ver RETOQUES_MANUALES.md.

1.5 Ubicación por página (posiciones finales del .pbip guardado por Diego; x, y, ancho, alto, en px redondeados,
    una línea por visual):
  P1 Respuesta
    Título de página ......................... 25, 16, 1231, 36
    Subtítulo ................................ 25, 52, 1232, 23
    Selector Período ......................... 931, 75, 325, 130
    Encabezado "Cambio total" ................ 25, 79, 280, 20
    Encabezado "Efecto volumen" .............. 324, 79, 280, 20
    Encabezado "Efecto precio" ............... 625, 79, 280, 20
    Tarjeta Ganadería, cambio total .......... 25, 98, 280, 91
    Tarjeta Ganadería, efecto volumen ........ 324, 98, 280, 91
    Tarjeta Ganadería, efecto precio ......... 625, 98, 280, 91
    Tarjeta Hidrocarburos, cambio total ...... 25, 202, 280, 94
    Tarjeta Hidrocarburos, efecto volumen .... 324, 202, 280, 94
    Tarjeta Hidrocarburos, efecto precio ..... 625, 202, 280, 94
    Tarjeta Minería metalífera, cambio total .. 25, 299, 280, 92
    Tarjeta Minería metalífera, efecto volumen .. 324, 299, 280, 92
    Tarjeta Minería metalífera, efecto precio .. 625, 299, 280, 92
    Barras horizontales apiladas ............. 25, 404, 880, 317
    "Cómo leerlo" ............................ 920, 205, 336, 187
    "Para tener en cuenta" ................... 920, 404, 336, 298
  P2 Participación
    Título de página ......................... 11, 16, 1245, 42
    Subtítulo ................................ 11, 58, 1245, 34
    Líneas, participación corriente .......... 25, 92, 432, 309
    Líneas, participación en volumen ......... 472, 92, 432, 309 (ambas con escala vertical 0 a 4,5)
    Líneas, índice de precio relativo ........ 25, 418, 880, 290 (línea constante en 1,0, gris #605E5C, punteada)
    "Cómo leerlo" ............................ 920, 92, 336, 185
    "Para tener en cuenta" ................... 920, 418, 336, 183
  P3 Año por año
    Título de página ......................... 11, 16, 1245, 36
    Subtítulo ................................ 11, 52, 1245, 26
    Gráfico combinado ........................ 11, 86, 880, 344
    Tabla de períodos ........................ 11, 456, 880, 238
    Selector Rama ............................ 919, 86, 193, 157
    Tarjeta Años con precio dominante ........ 919, 258, 193, 139
    "Cómo leerlo" ............................ 920, 444, 336, 97
    "Para tener en cuenta" ................... 920, 551, 336, 107
  P4 Motores del crecimiento
    Título de página ......................... 24, 16, 1232, 72
    Subtítulo ................................ 24, 92, 1232, 22
    Gráfico combinado (barras + línea) ....... 26, 114, 866, 302
    Líneas de aporte acumulado ............... 25, 426, 867, 261
    Selector Cálculo ......................... 920, 88, 182, 124
    Tarjeta Ganadería ........................ 920, 229, 130, 102
    Tarjeta Hidrocarburos .................... 1102, 229, 131, 102
    Tarjeta Minería metalífera ............... 1023, 342, 130, 114
    "Cómo leerlo" ............................ 920, 467, 336, 114
    "Para tener en cuenta" ................... 920, 600, 336, 96
  P5 Valor retenido
    Título de página ......................... 25, 16, 1231, 36
    Subtítulo ................................ 25, 52, 1232, 26
    Líneas ................................... 25, 88, 880, 330
    Tabla 2025 ............................... 25, 431, 880, 224
    "Cómo leerlo" ............................ 920, 88, 336, 182
    "Para tener en cuenta" ................... 920, 431, 336, 155
  P6 Método y límites
    Título de página ......................... 24, 16, 1232, 36
    Subtítulo ................................ 25, 52, 1232, 26
    Cuadro de texto principal ................ 25, 88, 880, 607
    Tarjeta de control ....................... 915, 88, 341, 167
      Título "Volumen + precio = cambio total" (14 pt); subtítulo dinámico con la medida
      Control (detalle) (10 pt); valor con la medida Control (texto).

1.6 Títulos de gráficos, tablas, tarjetas y selectores (aprobados; copiar literalmente):
  P1  selector: "Período"; gráfico: "Efecto volumen y efecto precio por rama (pp)";
      tarjetas: título = nombre de la rama
  P2  "Participación a precios corrientes (% del VAB)"
      "Participación en volumen, precios de 2004 (% del VAB)"
      "Índice de precio relativo (2004 = 1)"
  P3  selector: "Rama"; tarjeta: "Años con precio dominante (de 15)";
      gráfico: "Cambio anual de la participación (pp)"; tabla: "Efectos acumulados por período (pp)"
  P4  selector: "Cálculo"; tarjetas: título = nombre de la rama;
      gráfico: "Aporte al crecimiento real (pp) y crecimiento del año (%)";
      nuevo: "Aporte acumulado desde 2011 (pp), solo las tres ramas"
  P5  "Valor agregado / valor de producción, precios corrientes"; tabla: "2025: valor retenido por rama"
  P6  tarjeta: "Volumen + precio = cambio total" (subtítulo dinámico: medida Control (detalle))
```

Ajustes del 2026-11-24 tras la revisión en Power BI Desktop (corrección 3).

Posiciones finales tomadas del .pbip guardado por Diego (cierre de la fase 4, 2026-11-28 21:22). Ver dashboard/RETOQUES_MANUALES.md.
