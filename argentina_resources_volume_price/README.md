# ¿Volumen o precio? El peso de los recursos naturales en la economía argentina (2010-2025)

Stack: Python (pandas), PostgreSQL en Docker y Power BI.

## Pregunta de negocio, decisión y métrica

**Pregunta de negocio.** ¿Cómo cambió el peso de los recursos naturales (hidrocarburos, minería y ganadería) en la economía argentina entre 2010 y 2025, y cuánto de ese cambio fue producción real y cuánto efecto precio?

**Decisión que habilita.** Distinguir los motores de crecimiento sostenibles (aumento de volumen) de las ganancias por precio, que pueden revertirse. Le sirve a quien evalúa inversión, política productiva o el riesgo de depender de un sector.

**Métrica.**
- El valor agregado bruto (VAB) es lo que produce una rama menos los insumos que compra a otras. La participación de una rama es su VAB sobre el VAB total, en puntos porcentuales (pp).
- La participación a precios corrientes es igual a la participación en volumen (a precios fijos de 2004) por el precio relativo. El precio relativo compara los precios de la rama con los del total; vale 1 en 2004.
- El cambio de la participación se reparte en dos partes que suman exacto: el efecto volumen (la rama produjo más o menos que el resto) y el efecto precio (sus precios subieron más o menos que el promedio). El reparto usa el método LMDI, que pondera cada parte con la media logarítmica de las participaciones y no deja residuo (fórmula en la sección "Método").
- Además: contribución de cada rama al crecimiento real y valor retenido (VAB sobre valor de producción).

## Respuesta corta

Entre 2010 y 2025, el peso de las tres ramas en el valor agregado casi no cambió: ganadería bajó 0,13 puntos porcentuales, hidrocarburos 0,09 y minería metalífera subió 0,04. Ese resultado esconde dos movimientos opuestos. Ganadería e hidrocarburos produjeron más que el resto de la economía (efecto volumen de +0,47 y +0,50 puntos), pero sus precios subieron menos que el promedio (efecto precio de −0,60 y −0,59). La minería metalífera fue la excepción: ganó por precio (+0,20) y perdió por volumen (−0,16). Con promedios 2010-2012 contra 2023-2025, el patrón se mantiene. En ganadería, el precio fue el componente más grande del cambio en 14 de los 15 años. En el crecimiento real del período 2011-2025, hidrocarburos sumó 0,87 puntos; ganadería, 0,44; minería metalífera, −0,04.

El cambio total sí depende de los años que se comparan: con promedios 2010-2012 contra 2023-2025, ganadería sube 0,03 puntos e hidrocarburos 0,30. Lo que se mantiene en las dos mediciones es el signo de cada parte: volumen a favor y precio en contra en ganadería e hidrocarburos, y lo inverso en minería metalífera.

## Recomendación

Para evaluar estos sectores, conviene mirar el volumen por separado del precio. La participación a precios corrientes, sola, muestra estabilidad; separada en sus dos partes, muestra que ganadería e hidrocarburos aumentaron su producción relativa y que esa mejora quedó compensada por precios relativos más bajos. Una ganancia de participación por precio puede revertirse cuando los precios relativos cambian; una ganancia por volumen refleja más producción. Por eso, quien evalúe inversión, política productiva o el riesgo de depender de un sector debería seguir el efecto volumen como señal principal y tratar el efecto precio como una parte más inestable. Este análisis describe qué pasó, no por qué: no incluye variables externas.

## El tablero

Seis páginas en Power BI. Las imágenes salen del PDF exportado del tablero.

**1. Respuesta.** Cuánto cambió la participación de cada rama entre 2010 y 2025 y qué parte fue volumen y qué parte precio.

![Página 1: tarjetas con el cambio total, el efecto volumen y el efecto precio de ganadería, hidrocarburos y minería metalífera, y barras con los dos efectos por rama](dashboard/capturas/p1_respuesta.png)

**2. Participación.** Cómo se movió el peso de cada rama a precios corrientes y en volumen, con la misma escala, y su precio relativo.

![Página 2: líneas de participación a precios corrientes y en volumen, y líneas del índice de precio relativo de las tres ramas](dashboard/capturas/p2_participacion.png)

**3. Año por año.** Qué parte del cambio de cada año fue volumen y qué parte precio, y el acumulado por bloques de 5 años.

![Página 3: barras anuales con el efecto volumen y el efecto precio de la rama elegida, y tabla de efectos por período](dashboard/capturas/p3_anio_por_anio.png)

**4. Motores del crecimiento.** Cuánto aportó cada rama al crecimiento real de cada año y en el acumulado.

![Página 4: barras del aporte de cada grupo al crecimiento real y líneas del aporte acumulado de las tres ramas](dashboard/capturas/p4_motores.png)

**5. Valor retenido.** Qué parte del valor de producción de cada rama queda como valor agregado.

![Página 5: líneas del valor agregado sobre el valor de producción y tabla de 2025 por rama](dashboard/capturas/p5_valor_retenido.png)

**6. Método y límites.** Fuente, método, cortes, límites y el control de que volumen más precio da el cambio total.

![Página 6: texto con fuente, método, cortes y límites, y tarjeta de control de la identidad](dashboard/capturas/p6_metodo.png)

Archivos del tablero:
- `dashboard/P-Sectores.pbix`: tablero en modo Importar. Los datos van dentro del archivo, así que se abre sin la base.
- `dashboard/pbip/`: el mismo tablero como proyecto `.pbip` (archivos de texto).
- `dashboard/P-Sectores.pdf`: exportación del tablero a PDF.

## Método

**Descomposición volumen × precio.** Para cada rama, con S en porcentaje del VAB total:

```text
participación corriente = participación en volumen × precio relativo
precio relativo         = participación corriente / participación en volumen   (2004 = 1)
```

El cambio de la participación corriente entre dos momentos se reparte con la media logarítmica (método LMDI, Logarithmic Mean Divisia Index). Es una identidad contable, no un modelo:

```text
L(a, b)        = (a − b) / (ln a − ln b),  con L(a, a) = a
efecto volumen = L(S1, S0) × ln(participación en volumen 1 / participación en volumen 0)
efecto precio  = L(S1, S0) × ln(precio relativo 1 / precio relativo 0)
efecto volumen + efecto precio = S1 − S0   (sin residuo)
```

La mayor diferencia entre el cambio total y la suma de sus dos partes es de 6,5E-15 pp, es decir, error de redondeo de la computadora. El tablero la muestra en la página 6.

**Cortes.** Bloques fijos de 5 años (2010-2015, 2015-2020 y 2020-2025), el período completo 2010-2025 y la descomposición año por año (2011-2025). Los cortes se fijaron antes de mirar los resultados.

**Prueba de robustez.** Se repite la descomposición con promedios de 3 años en cada extremo (2010-2012 contra 2023-2025), para que un solo año atípico no cambie la conclusión.

**Contribución al crecimiento real.** Cuántos puntos del crecimiento anual del VAB a precios de 2004 aporta cada rama. El cálculo principal usa precios de 2004. El de control multiplica el crecimiento en volumen de la rama por su participación a precios corrientes del año anterior, para corregir el sesgo de una base vieja.

**Valor retenido.** VAB sobre valor bruto de producción (VBP). El VBP es el valor de todo lo que produce la rama, incluidos los insumos. Se calcula a precios corrientes y a precios de 2004.

El análisis es descriptivo: muestra cómo cambió cada rama, no explica por qué.

## Datos

| Campo | Valor |
|---|---|
| Fuente | INDEC, Dirección Nacional de Cuentas Nacionales: Valor Bruto de Producción y Valor Agregado Bruto por rama de actividad, base 2004 |
| URL | https://www.indec.gob.ar/ftp/cuadros/economia/sh_VBP_VAB_09_26.xls |
| Publicación | 2026-09-17 |
| Archivo | `data/raw/sh_VBP_VAB_09_26.xls` |
| Tamaño | 792.576 bytes |
| SHA-256 | `6c9677e2f8b953648a9b2a2f3377c8e440d9921cb262fbd5d53877dd36a2a396` |

Estado de los datos: 2004-2023 definitivos, 2024 provisorio y 2025 preliminar. 2024 y 2025 pueden cambiar en próximas publicaciones del INDEC.

Ramas analizadas: "Cría de animales" (ganadería), "Extracción de carbón y lignito; extracción de turba. Extracción de petróleo crudo y gas natural…" (hidrocarburos) y "Extracción de minerales metalíferos. Explotación de minas y canteras n.c.p." (minería metalífera). El resto de las ramas se usa como contexto.

## Límites

- Base 2004: las ponderaciones son viejas; las contribuciones a precios de 2004 sobrevaloran a las ramas cuyo precio relativo cayó desde 2004.
- Los índices de precios implícitos son de tipo Paasche (ponderaciones móviles, según INDEC).
- 2024 y 2025 están sujetos a revisión.
- El análisis es sobre el VAB a precios básicos, no sobre el PIB.
- No hay explicación causal del efecto precio.
- Aproximaciones de las ramas foco: "Cría de animales" no incluye frigoríficos ni lácteos (están en industria); la rama de hidrocarburos incluye carbón y turba; el litio no figura aparte.

## Cómo reproducirlo

Probado en Windows 11 con Python 3.12.10. Los comandos van desde la carpeta del proyecto, en PowerShell.

1. Crear el entorno virtual e instalar las dependencias:
   ```powershell
   py -3.12 -m venv .venv
   .venv\Scripts\Activate.ps1
   python -m pip install -r requirements.txt
   ```
2. Ingesta del Excel del INDEC a formato largo. Comprueba el SHA-256 del archivo y escribe `data/processed/dim_rama.csv` y `data/processed/vab_largo.csv`:
   ```powershell
   python -I src/ingest.py
   python -I src/verificar_ingesta.py
   ```
3. Cálculos (participaciones, descomposición, contribuciones y valor retenido) y sus controles:
   ```powershell
   python -I src/calculos.py
   python -I src/verificar_calculos.py
   ```
   Dos corridas dan archivos idénticos (mismo SHA-256).
4. Base de datos. Copiar `.env.example` a `.env`, cambiar la contraseña y levantar PostgreSQL 16 en Docker (puerto 5434 de la máquina local):
   ```powershell
   Copy-Item .env.example .env
   docker compose up -d
   ```
5. Cargar las 9 tablas y las 5 vistas del esquema `sectores`, exportar las 5 consultas de `sql/03_consultas.sql` y verificar la base:
   ```powershell
   python -I src/cargar_db.py
   python -I src/exportar_consultas.py
   python -I src/verificar_db.py
   ```
6. Abrir `dashboard/P-Sectores.pbix` en Power BI Desktop. Para actualizar los datos desde la base, Power BI pide el usuario y la contraseña de `.env`.
7. Opcional: volver a exportar las capturas desde el PDF:
   ```powershell
   python -I src/exportar_capturas.py dashboard/P-Sectores.pdf dashboard/capturas
   ```

Sobre el tablero: la versión inicial se generó con `src/generar_pbip.py` y después se retocó a mano en Power BI Desktop (ver `dashboard/RETOQUES_MANUALES.md`). El `.pbip` de `dashboard/pbip/` es la versión final; el generador ya no la reproduce. `src/verificar_pbip.py` controla el `.pbip` final (textos, medidas, superposiciones, credenciales y rutas). Los dos scripts leen los textos aprobados de documentos de trabajo del autor que no forman parte del repositorio, así que fuera de su equipo no corren.

## Estructura de carpetas

```text
P-Sectores/
  README.md, LICENSE, requirements.txt, docker-compose.yml, .env.example, .gitignore, .gitattributes
  data/
    raw/sh_VBP_VAB_09_26.xls        archivo original del INDEC (solo lectura)
    processed/                      CSV de la ingesta y de los cálculos
      consultas/                    resultados de las consultas Q1 a Q5
  notebooks/01_eda.ipynb            análisis exploratorio
  sql/                              01_esquema.sql, 02_vistas.sql, 03_consultas.sql
  src/                              ingesta, cálculos, carga, consultas, verificaciones, tablero y capturas
  dashboard/
    P-Sectores.pbix, P-Sectores.pdf
    pbip/                           proyecto .pbip (modelo TMDL e informe PBIR)
    capturas/                       una imagen por página
    TEXTOS.md, MEDIDAS.txt, GUIA_DISENO.md, RETOQUES_MANUALES.md
```

## Herramientas y versiones

- Python 3.12.10 con pandas 3.1.1, numpy 2.5.4, matplotlib 3.11.2, xlrd 2.0.2, SQLAlchemy 2.0.57, psycopg2-binary 2.9.13, greenlet 3.5.6, PyMuPDF 2.2, ipykernel 7.4.0 y nbconvert 7.17.2 (versiones fijas en `requirements.txt`).
- PostgreSQL 16 en Docker, con la imagen fijada por digest en `docker-compose.yml`.
- Power BI Desktop (tablero `.pbix` y proyecto `.pbip`).
- Windows 11.

Probado en el equipo del autor.

## Licencia y contacto

El código está bajo licencia MIT (ver `LICENSE`). La licencia cubre el código, no los datos: los datos son del INDEC.

Contacto: [LinkedIn](https://www.linkedin.com/in/diego-robledo-00829026b)

## Summary (English)

Question: how did the weight of natural resources (hydrocarbons, metal mining and livestock) in Argentina's gross value added change between 2010 and 2025, and how much of that change was real output and how much was relative price?

Answer: the share of the three sectors barely moved. Livestock fell 0.13 percentage points, hydrocarbons 0.09, and metal mining rose 0.04. Behind that, livestock and hydrocarbons grew more than the rest of the economy (volume effect of +0.47 and +0.50 points), while their prices rose less than average (price effect of −0.60 and −0.59). Metal mining was the exception: it gained from price (+0.20) and lost from volume (−0.16). Using 2010-2012 against 2023-2025 averages, the pattern holds. In livestock, price was the larger component in 14 of the 15 years. In real growth over 2011-2025, hydrocarbons added 0.87 points; livestock, 0.44; metal mining, −0.04.

The total change does depend on the years compared: with 2010-2012 against 2023-2025 averages, livestock rises 0.03 points and hydrocarbons 0.30. What holds in both measurements is the sign of each part: volume up and price down in livestock and hydrocarbons, the reverse in metal mining.

Recommendation: Look at volume separately from price. At current prices, the share of these sectors looks stable; decomposed, it shows that livestock and hydrocarbons increased their relative output and that this gain was offset by lower relative prices. A share gain that comes from price can reverse when relative prices change; a gain from volume reflects more output. Anyone assessing investment, production policy or sector dependence should track the volume effect as the main signal and treat the price effect as the less stable part. This analysis describes what happened, not why: it uses no external variables.

Stack: Python (pandas), PostgreSQL in Docker and Power BI; data from INDEC, base year 2004.
