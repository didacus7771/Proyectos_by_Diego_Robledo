-- P-Sectores, Fase 3: cinco consultas. Descriptivas: no contienen interpretación causal.
-- src/exportar_consultas.py las ejecuta una por una (cada marcador "-- Qn:" inicia una consulta).
-- Ramas foco: A02 (ganadería), C01 (hidrocarburos), C02 (minería metalífera y canteras).

-- Q1: ¿Cómo se ordenan los 16 sectores por cambio de participación corriente entre 2010 y 2025, y cuánto de ese cambio es efecto volumen y cuánto efecto precio?
SELECT codigo_rama, nombre_rama, delta_part, efecto_volumen, efecto_precio
FROM sectores.vw_descomp_periodos
WHERE periodo = '2010-2025' AND nivel = 'sector'
ORDER BY delta_part DESC, codigo_rama;

-- Q2: En cuántos de los 15 años (2011-2025) el efecto precio anual de cada rama foco es mayor en valor absoluto que su efecto volumen.
SELECT codigo_rama, nombre_rama,
       COUNT(*) FILTER (WHERE ABS(efecto_precio) > ABS(efecto_volumen)) AS anios_precio_mayor,
       COUNT(*) AS anios_totales
FROM sectores.vw_descomp_anual
WHERE codigo_rama IN ('A02', 'C01', 'C02') AND anio BETWEEN 2011 AND 2025
GROUP BY codigo_rama, nombre_rama
ORDER BY codigo_rama;

-- Q3: En qué año tuvo cada rama foco su mayor alza y su mayor baja anual de participación corriente (delta_part).
WITH base AS (
    SELECT codigo_rama, anio, delta_part,
           ROW_NUMBER() OVER (PARTITION BY codigo_rama ORDER BY delta_part DESC, anio) AS puesto_alza,
           ROW_NUMBER() OVER (PARTITION BY codigo_rama ORDER BY delta_part ASC, anio) AS puesto_baja
    FROM sectores.descomp_anual
    WHERE codigo_rama IN ('A02', 'C01', 'C02')
)
SELECT codigo_rama,
       MAX(anio) FILTER (WHERE puesto_alza = 1) AS anio_mayor_alza,
       MAX(delta_part) FILTER (WHERE puesto_alza = 1) AS mayor_alza,
       MAX(anio) FILTER (WHERE puesto_baja = 1) AS anio_mayor_baja,
       MAX(delta_part) FILTER (WHERE puesto_baja = 1) AS mayor_baja
FROM base
GROUP BY codigo_rama
ORDER BY codigo_rama;

-- Q4: Control de la identidad: máximo de |delta_part - efecto_volumen - efecto_precio| en la descomposición anual y en la de períodos.
SELECT 'descomp_anual' AS tabla,
       MAX(ABS(delta_part - efecto_volumen - efecto_precio)) AS max_abs_diferencia
FROM sectores.descomp_anual
UNION ALL
SELECT 'descomp_periodos' AS tabla,
       MAX(ABS(delta_part - efecto_volumen - efecto_precio)) AS max_abs_diferencia
FROM sectores.descomp_periodos
ORDER BY tabla;

-- Q5: Suma de la contribución principal al crecimiento real (puntos porcentuales) de cada rama foco entre 2011 y 2025.
SELECT c.codigo_rama, d.nombre_rama, SUM(c.contrib_principal) AS suma_contrib_principal
FROM sectores.contribuciones c
JOIN sectores.dim_rama d ON d.codigo_rama = c.codigo_rama
WHERE c.codigo_rama IN ('A02', 'C01', 'C02') AND c.anio BETWEEN 2011 AND 2025
GROUP BY c.codigo_rama, d.nombre_rama
ORDER BY c.codigo_rama;
