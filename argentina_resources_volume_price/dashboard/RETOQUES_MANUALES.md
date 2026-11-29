# Retoques manuales del tablero (Power BI Desktop)

Inventario obtenido del diff entre el tablero que genera `src/generar_pbip.py` (fase 4a, corrección 3), regenerado en una carpeta temporal, y el `.pbip` final de `dashboard/pbip/`, guardado por Power BI Desktop. No incluye `.pbi/` ni `StaticResources/SharedResources`. Posiciones en px enteros: x, y, ancho, alto. Las filas describen lo que cambió, no por qué.

## P1 Respuesta

| Visual | Qué cambió | Antes | Después |
|---|---|---|---|
| Título de página | posición y tamaño | 24, 16, 1232, 72 | 25, 16, 1231, 36 |
| Subtítulo | posición y tamaño | 24, 92, 1232, 22 | 25, 52, 1232, 23 |
| Subtítulo | color del texto: el mismo color, escrito en minúsculas (general[0].properties.paragraphs[0].textRuns[0].textStyle.color) | #605E5C | #605e5c |
| Tarjeta Hidrocarburos · Efecto volumen | posición y tamaño | 324, 306, 280, 80 | 324, 202, 280, 94 |
| Selector «Período» | posición y tamaño | 24, 126, 880, 60 | 931, 75, 325, 130 |
| Selector «Período» | alias interno del filtro guardado, sin cambio del valor filtrado (general[0].properties.filter.filter.From[0].Name) | s | v |
| Selector «Período» | alias interno del filtro guardado, sin cambio del valor filtrado (general[0].properties.filter.filter.Where[0].Condition.In.Expressions[0].Column.Expression.SourceRef.Source) | s | v |
| Selector «Período» | selector: opciones en vertical (botones de radio) en vez de horizontal (general.orientation) | 1L | 0D |
| Selector «Período» | selector: tamaño de letra de las opciones sin valor propio (items.fontSize) | 10D | sin valor |
| Cuadro «Cómo leerlo» | posición y tamaño | 920, 126, 336, 277 | 920, 205, 336, 187 |
| Encabezado de columna «Efecto volumen» | posición | 324, 194, 280, 20 | 324, 79, 280, 20 |
| Encabezado de columna «Efecto volumen» | color del texto: el mismo color, escrito en minúsculas (general[0].properties.paragraphs[0].textRuns[0].textStyle.color) | #605E5C | #605e5c |
| Tarjeta Hidrocarburos · Efecto precio | posición y tamaño | 624, 306, 280, 80 | 625, 202, 280, 94 |
| Cuadro «Para tener en cuenta» | posición y tamaño | 920, 419, 336, 277 | 920, 404, 336, 298 |
| Tarjeta Ganadería · Efecto precio | posición y tamaño | 624, 218, 280, 80 | 625, 98, 280, 91 |
| Tarjeta Minería metalífera · Efecto volumen | posición y tamaño | 324, 394, 280, 80 | 324, 299, 280, 92 |
| Tarjeta Ganadería · Cambio total | posición y tamaño | 24, 218, 280, 80 | 25, 98, 280, 91 |
| Encabezado de columna «Cambio total» | posición | 24, 194, 280, 20 | 25, 79, 280, 20 |
| Encabezado de columna «Cambio total» | color del texto: el mismo color, escrito en minúsculas (general[0].properties.paragraphs[0].textRuns[0].textStyle.color) | #605E5C | #605e5c |
| Tarjeta Ganadería · Efecto volumen | posición y tamaño | 324, 218, 280, 80 | 324, 98, 280, 91 |
| Tarjeta Hidrocarburos · Cambio total | posición y tamaño | 24, 306, 280, 80 | 25, 202, 280, 94 |
| Tarjeta Minería metalífera · Efecto precio | posición y tamaño | 624, 394, 280, 80 | 625, 299, 280, 92 |
| Encabezado de columna «Efecto precio» | posición | 624, 194, 280, 20 | 625, 79, 280, 20 |
| Encabezado de columna «Efecto precio» | color del texto: el mismo color, escrito en minúsculas (general[0].properties.paragraphs[0].textRuns[0].textStyle.color) | #605E5C | #605e5c |
| Barras «Efecto volumen y efecto precio por rama (pp)» | posición y tamaño | 24, 490, 880, 206 | 25, 404, 880, 317 |
| Tarjeta Minería metalífera · Cambio total | posición y tamaño | 24, 394, 280, 80 | 25, 299, 280, 92 |

## P2 Participación

| Visual | Qué cambió | Antes | Después |
|---|---|---|---|
| Título de página | posición y tamaño | 24, 16, 1232, 72 | 11, 16, 1245, 42 |
| Líneas «Participación a precios corrientes» | posición y tamaño | 24, 126, 432, 275 | 25, 92, 432, 309 |
| Cuadro «Cómo leerlo» | posición y tamaño | 920, 126, 336, 277 | 920, 92, 336, 185 |
| Cuadro «Para tener en cuenta» | posición y tamaño | 920, 419, 336, 277 | 920, 418, 336, 183 |
| Líneas «Participación en volumen» | posición y tamaño | 472, 126, 432, 275 | 472, 92, 432, 309 |
| Líneas «Índice de precio relativo (2004 = 1)» | posición y tamaño | 24, 417, 880, 279 | 25, 418, 880, 290 |
| Subtítulo | posición y tamaño | 24, 92, 1232, 22 | 11, 58, 1245, 34 |
| Subtítulo | color del texto: el mismo color, escrito en minúsculas (general[0].properties.paragraphs[0].textRuns[0].textStyle.color) | #605E5C | #605e5c |

## P3 Año por año

| Visual | Qué cambió | Antes | Después |
|---|---|---|---|
| Tarjeta «Años con precio dominante (de 15)» | posición y tamaño | 632, 126, 272, 80 | 919, 258, 193, 139 |
| Subtítulo | posición y tamaño | 24, 92, 1232, 22 | 11, 52, 1245, 26 |
| Subtítulo | color del texto: el mismo color, escrito en minúsculas (general[0].properties.paragraphs[0].textRuns[0].textStyle.color) | #605E5C | #605e5c |
| Cuadro «Para tener en cuenta» | posición y tamaño | 920, 419, 336, 277 | 920, 551, 336, 107 |
| Selector «Rama» | posición y tamaño | 24, 126, 592, 80 | 919, 86, 193, 157 |
| Selector «Rama» | alias interno del filtro guardado, sin cambio del valor filtrado (general[0].properties.filter.filter.From[0].Name) | s | d |
| Selector «Rama» | alias interno del filtro guardado, sin cambio del valor filtrado (general[0].properties.filter.filter.Where[0].Condition.In.Expressions[0].Column.Expression.SourceRef.Source) | s | d |
| Selector «Rama» | selector: opciones en vertical (botones de radio) en vez de horizontal (general.orientation) | 1L | 0D |
| Selector «Rama» | selector: tamaño de letra de las opciones sin valor propio (items.fontSize) | 10D | sin valor |
| Tabla «Efectos acumulados por período (pp)» | posición y tamaño | 24, 488, 880, 208 | 11, 456, 880, 238 |
| Tabla «Efectos acumulados por período (pp)» | tabla: propiedad de totales quitada (total.totals) | false | sin valor |
| Título de página | posición y tamaño | 24, 16, 1232, 72 | 11, 16, 1245, 36 |
| Gráfico combinado «Cambio anual de la participación (pp)» | posición y tamaño | 24, 222, 880, 250 | 11, 86, 880, 344 |
| Cuadro «Cómo leerlo» | posición y tamaño | 920, 126, 336, 277 | 920, 444, 336, 97 |

## P4 Motores del crecimiento

| Visual | Qué cambió | Antes | Después |
|---|---|---|---|
| Tarjeta Hidrocarburos | posición y tamaño | 520, 126, 184, 80 | 1102, 229, 131, 102 |
| Subtítulo | color del texto: el mismo color, escrito en minúsculas (general[0].properties.paragraphs[0].textRuns[0].textStyle.color) | #605E5C | #605e5c |
| Cuadro «Para tener en cuenta» | posición y tamaño | 920, 419, 336, 277 | 920, 600, 336, 96 |
| Cuadro «Cómo leerlo» | posición y tamaño | 920, 126, 336, 277 | 920, 467, 336, 114 |
| Selector «Cálculo» | posición y tamaño | 24, 126, 280, 80 | 920, 88, 182, 124 |
| Selector «Cálculo» | alias interno del filtro guardado, sin cambio del valor filtrado (general[0].properties.filter.filter.From[0].Name) | s | c |
| Selector «Cálculo» | alias interno del filtro guardado, sin cambio del valor filtrado (general[0].properties.filter.filter.Where[0].Condition.In.Expressions[0].Column.Expression.SourceRef.Source) | s | c |
| Selector «Cálculo» | selector: opciones en vertical (botones de radio) en vez de horizontal (general.orientation) | 1L | 0D |
| Selector «Cálculo» | selector: tamaño de letra de las opciones sin valor propio (items.fontSize) | 10D | sin valor |
| Tarjeta Minería metalífera | posición y tamaño | 720, 126, 184, 80 | 1023, 342, 130, 114 |
| Tarjeta Ganadería | posición y tamaño | 320, 126, 184, 80 | 920, 229, 130, 102 |
| Gráfico combinado «Aporte al crecimiento real (pp) y crecimiento del año (%)» | posición y tamaño | 24, 222, 880, 230 | 26, 114, 866, 302 |
| Líneas «Aporte acumulado desde 2011 (pp), solo las tres ramas» | posición y tamaño | 24, 468, 880, 228 | 25, 426, 867, 261 |

## P5 Valor retenido

| Visual | Qué cambió | Antes | Después |
|---|---|---|---|
| Cuadro «Cómo leerlo» | posición y tamaño | 920, 126, 336, 277 | 920, 88, 336, 182 |
| Subtítulo | posición y tamaño | 24, 92, 1232, 22 | 25, 52, 1232, 26 |
| Subtítulo | color del texto: el mismo color, escrito en minúsculas (general[0].properties.paragraphs[0].textRuns[0].textStyle.color) | #605E5C | #605e5c |
| Cuadro «Para tener en cuenta» | posición y tamaño | 920, 419, 336, 277 | 920, 431, 336, 155 |
| Título de página | posición y tamaño | 24, 16, 1232, 72 | 25, 16, 1231, 36 |
| Tabla «2025: valor retenido por rama» | posición | 24, 472, 880, 224 | 25, 431, 880, 224 |
| Tabla «2025: valor retenido por rama» | tabla: propiedad de totales quitada (total.totals) | false | sin valor |
| Líneas «Valor agregado / valor de producción, precios corrientes» | posición | 24, 126, 880, 330 | 25, 88, 880, 330 |

## P6 Método y límites

| Visual | Qué cambió | Antes | Después |
|---|---|---|---|
| Cuadro de texto principal (Fuente, Método, Cortes, Límites) | posición y tamaño | 24, 126, 880, 570 | 25, 88, 880, 607 |
| Cuadro de texto principal (Fuente, Método, Cortes, Límites) | formato propio del párrafo vacío quitado (general[0].properties.paragraphs[1].textRuns[0].textStyle.color) | #252423 | sin valor |
| Cuadro de texto principal (Fuente, Método, Cortes, Límites) | formato propio del párrafo vacío quitado (general[0].properties.paragraphs[1].textRuns[0].textStyle.fontFamily) | Segoe UI | sin valor |
| Cuadro de texto principal (Fuente, Método, Cortes, Límites) | formato propio del párrafo vacío quitado (general[0].properties.paragraphs[1].textRuns[0].textStyle.fontSize) | 11pt | sin valor |
| Cuadro de texto principal (Fuente, Método, Cortes, Límites) | formato propio del párrafo vacío quitado (general[0].properties.paragraphs[3].textRuns[0].textStyle.color) | #252423 | sin valor |
| Cuadro de texto principal (Fuente, Método, Cortes, Límites) | formato propio del párrafo vacío quitado (general[0].properties.paragraphs[3].textRuns[0].textStyle.fontFamily) | Segoe UI | sin valor |
| Cuadro de texto principal (Fuente, Método, Cortes, Límites) | formato propio del párrafo vacío quitado (general[0].properties.paragraphs[3].textRuns[0].textStyle.fontSize) | 11pt | sin valor |
| Cuadro de texto principal (Fuente, Método, Cortes, Límites) | formato propio del párrafo vacío quitado (general[0].properties.paragraphs[5].textRuns[0].textStyle.color) | #252423 | sin valor |
| Cuadro de texto principal (Fuente, Método, Cortes, Límites) | formato propio del párrafo vacío quitado (general[0].properties.paragraphs[5].textRuns[0].textStyle.fontFamily) | Segoe UI | sin valor |
| Cuadro de texto principal (Fuente, Método, Cortes, Límites) | formato propio del párrafo vacío quitado (general[0].properties.paragraphs[5].textRuns[0].textStyle.fontSize) | 11pt | sin valor |
| Cuadro de texto principal (Fuente, Método, Cortes, Límites) | formato propio del párrafo vacío quitado (general[0].properties.paragraphs[7].textRuns[0].textStyle.color) | #252423 | sin valor |
| Cuadro de texto principal (Fuente, Método, Cortes, Límites) | formato propio del párrafo vacío quitado (general[0].properties.paragraphs[7].textRuns[0].textStyle.fontFamily) | Segoe UI | sin valor |
| Cuadro de texto principal (Fuente, Método, Cortes, Límites) | formato propio del párrafo vacío quitado (general[0].properties.paragraphs[7].textRuns[0].textStyle.fontSize) | 11pt | sin valor |
| Título de página | tamaño | 24, 16, 1232, 72 | 24, 16, 1232, 36 |
| Subtítulo | posición y tamaño | 24, 92, 1232, 22 | 25, 52, 1232, 26 |
| Subtítulo | color del texto: el mismo color, escrito en minúsculas (general[0].properties.paragraphs[0].textRuns[0].textStyle.color) | #605E5C | #605e5c |
| Tarjeta de control (antes «Control de la identidad», ahora «Volumen + precio = cambio total») | posición y tamaño | 920, 126, 336, 100 | 915, 88, 341, 167 |
| Tarjeta de control (antes «Control de la identidad», ahora «Volumen + precio = cambio total») | medida del valor de la tarjeta (Values.projections[0].field.Measure.Expression.SourceRef.Entity) | Medidas | Cálculo |
| Tarjeta de control (antes «Control de la identidad», ahora «Volumen + precio = cambio total») | medida del valor de la tarjeta (Values.projections[0].field.Measure.Property) | Control de la identidad | Control (texto) |
| Tarjeta de control (antes «Control de la identidad», ahora «Volumen + precio = cambio total») | medida del valor de la tarjeta (Values.projections[0].nativeQueryRef) | Control de la identidad | Control (texto) |
| Tarjeta de control (antes «Control de la identidad», ahora «Volumen + precio = cambio total») | medida del valor de la tarjeta (Values.projections[0].queryRef) | Medidas.Control de la identidad | Cálculo.Control (texto) |
| Tarjeta de control (antes «Control de la identidad», ahora «Volumen + precio = cambio total») | subtítulo: tamaño de letra (subTitle.fontSize) | sin valor | 10D |
| Tarjeta de control (antes «Control de la identidad», ahora «Volumen + precio = cambio total») | subtítulo dinámico: tabla de la medida (subTitle.text) | sin valor | Medidas |
| Tarjeta de control (antes «Control de la identidad», ahora «Volumen + precio = cambio total») | subtítulo dinámico: texto tomado de una medida (subTitle.text) | sin valor | Control (detalle) |
| Tarjeta de control (antes «Control de la identidad», ahora «Volumen + precio = cambio total») | título: tamaño de letra (title.fontSize) | 10D | 14D |
| Tarjeta de control (antes «Control de la identidad», ahora «Volumen + precio = cambio total») | título del visual (title.text) | 'Control de la identidad' | 'Volumen + precio = cambio total' |

## Visuales nuevos

Ninguno. Las 6 páginas tienen los mismos 53 visuales que la versión generada. La tarjeta de P6 es la misma tarjeta (mismo identificador) con otro título, otra medida y un subtítulo dinámico; ver la tabla de P6.

## Medidas nuevas

| Medida | Tabla | Expresión DAX (literal del TMDL) |
|---|---|---|
| Control (texto) | Cálculo | `IF ( [Control de la identidad] < 1E-9, "Cierra", "No cierra: revisar" )` |
| Control (detalle) | Medidas | `"Diferencia máxima: " & FORMAT ( [Control de la identidad], "0.0E+00" ) & " pp"` |

## Otros cambios que escribió Power BI Desktop (archivos del modelo y del informe)

| Archivo | Qué cambió | Antes | Después |
|---|---|---|---|
| tables/Calculo.tmdl | nombre del archivo de la tabla Cálculo | Calculo.tmdl | Cálculo.tmdl |
| tables/Cálculo.tmdl | nombre de tabla, columna y partición sin comillas | `'Cálculo'` | `Cálculo` |
| model.tmdl | orden de consultas (annotation PBI_QueryOrder) | 2 parámetros | 2 parámetros y las 8 tablas |
| model.tmdl | referencias a los parámetros (ref expression ServidorPG, BasePG) | presentes | quitadas |
| cultures/es-AR.tmdl | metadatos lingüísticos (linguisticMetadata) | sin bloque | bloque de 156 líneas |
| definition/report.json | versión del esquema ($schema) | 3.3.0 | 3.4.0 |
| definition/report.json | tema personalizado (resourcePackages RegisteredResources, P-Sectores.json) | presente | quitado |
| definition/report.json | propiedad linguisticSchemaSyncVersion | sin valor | 2 |
| StaticResources/RegisteredResources/P-Sectores.json | archivo del tema personalizado | presente | no existe |
| SemanticModel/diagramLayout.json | disposición del diagrama del modelo | no existe | archivo nuevo |
| varios .tmdl | línea en blanco al final del archivo | sin línea | con línea |
| todos los archivos guardados por Desktop | fin de línea | LF | CRLF (git los normaliza a LF según .gitattributes) |

## Superposiciones y bordes aceptados

Misma lista que el control J4 de `src/verificar_pbip.py` sobre el .pbip final. Coordenadas sin redondear a enteros (x0, y0, x1, y1, con 2 decimales). Aceptado por decisión de Diego, 2026-11-28.

Tamaño de página: las 6 páginas miden 1280 x 720 en el .pbip (page.json); ninguna tiene otro tamaño.

| J4 | Página | Visual (id, tipo, título o primer texto) | x0, y0, x1, y1 | Con (id, tipo, título o primer texto) | x0, y0, x1, y1 |
|---|---|---|---|---|---|
| (a) | P1 | 0384ac16815a51f1b725, textbox, «Desde 2010, ganadería e hidrocarburos ganaron» | 25, 16, 1256, 52 | 0ad7d5bc1e0eae545934, textbox, «Cambio de la participación en el valor agrega» | 24.54, 51.53, 1256.45, 74.85 |
| (a) | P2 | 00f02e79af0e80b47e92, textbox, «A precios corrientes, la ganadería pesa más q» | 11.04, 15.95, 1256.45, 57.67 | bc7ec58c52da4076a23e, textbox, «% del VAB a precios básicos · precios corrien» | 11.04, 57.67, 1256.45, 92.03 |
| (a) | P5 | 51379c5c848819cd0841, textbox, «Valor agregado bruto / valor bruto de producc» | 24.54, 51.53, 1256.45, 77.3 | c161297e6a6ca5d40b9d, textbox, «En 2025, el 53 % del valor de producción de h» | 25, 16, 1256, 52 |
| (a) | P6 | 1470e937074049a66b55, textbox, «Cómo se calculó y qué no dice este tablero» | 24, 16, 1256, 52 | 96f36d662bc9ae384c7e, textbox, «Fuente, método, cortes y límites» | 24.54, 51.53, 1256.45, 77.3 |
| (b) | P4 | 1ad43793aa25e4c8aa04, textbox, «Aporte de cada rama al crecimiento anual del » | 24, 92, 1256, 114 | 92d6d395ef1c757eff57, slicer, «Cálculo» | 920.25, 88.34, 1101.85, 212.27 |
| (c) | P1 | eaaffefaa51d260373c4, barChart, «Efecto volumen y efecto precio por rama (pp)» | 24.54, 403.68, 904.3, 720.25 | (fuera de 1280 x 720) | |

Versión inicial generada por src/generar_pbip.py (fase 4a, corrección 3). Retoques manuales de Diego en Power BI Desktop, 2026-11-24 a 2026-11-28 (guardado final: 2026-11-28 21:22). El .pbip de dashboard/ es la versión final; el generador ya no la reproduce.
