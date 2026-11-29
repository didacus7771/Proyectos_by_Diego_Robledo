-- P-Sectores, Fase 3: vistas del esquema "sectores" para el dashboard.
-- Se ejecutan después de cargar las tablas (src/cargar_db.py).

-- 1.088 filas: participaciones con los atributos de la rama y el estado del dato del año.
CREATE VIEW sectores.vw_participacion AS
SELECT p.codigo_rama, p.anio, p.part_corr, p.part_vol, p.precio_rel,
       d.nombre_rama, d.nivel, d.codigo_padre, a.estado_dato
FROM sectores.participaciones p
JOIN sectores.dim_rama d ON d.codigo_rama = p.codigo_rama
JOIN sectores.dim_anio a ON a.anio = p.anio;

-- 1.020 filas: descomposición año contra año con los mismos atributos.
CREATE VIEW sectores.vw_descomp_anual AS
SELECT s.codigo_rama, s.anio, s.delta_part, s.efecto_volumen, s.efecto_precio,
       d.nombre_rama, d.nivel, d.codigo_padre, a.estado_dato
FROM sectores.descomp_anual s
JOIN sectores.dim_rama d ON d.codigo_rama = s.codigo_rama
JOIN sectores.dim_anio a ON a.anio = s.anio;

-- 340 filas: descomposición por bloques, total y robustez, con nombre y nivel de la rama.
CREATE VIEW sectores.vw_descomp_periodos AS
SELECT s.codigo_rama, s.periodo, s.tipo, s.anio_ini, s.anio_fin, s.part_ini, s.part_fin,
       s.delta_part, s.efecto_volumen, s.efecto_precio,
       d.nombre_rama, d.nivel
FROM sectores.descomp_periodos s
JOIN sectores.dim_rama d ON d.codigo_rama = s.codigo_rama;

-- 60 filas: por año (2011-2025), tres ramas foco y "Resto de la economía".
-- Resto = crecimiento oficial (principal) o suma de los 16 sectores (control) menos las tres ramas foco,
-- de modo que los cuatro grupos suman el total de cada año.
CREATE VIEW sectores.vw_contrib_grupos AS
WITH focos AS (
    SELECT c.anio,
           CASE c.codigo_rama
               WHEN 'A02' THEN 'Ganadería (A02)'
               WHEN 'C01' THEN 'Hidrocarburos (C01)'
               WHEN 'C02' THEN 'Minería metalífera (C02)'
           END AS grupo,
           c.contrib_principal,
           c.contrib_control
    FROM sectores.contribuciones c
    WHERE c.codigo_rama IN ('A02', 'C01', 'C02')
),
resto AS (
    SELECT k.anio,
           'Resto de la economía' AS grupo,
           k.crec_oficial - SUM(f.contrib_principal) AS contrib_principal,
           k.suma_control_16 - SUM(f.contrib_control) AS contrib_control
    FROM sectores.crecimiento k
    JOIN focos f ON f.anio = k.anio
    GROUP BY k.anio, k.crec_oficial, k.suma_control_16
)
SELECT anio, grupo, contrib_principal, contrib_control FROM focos
UNION ALL
SELECT anio, grupo, contrib_principal, contrib_control FROM resto;

-- 1.088 filas: valor retenido (VAB / VBP) con nombre, nivel y estado del dato.
CREATE VIEW sectores.vw_valor_retenido AS
SELECT v.codigo_rama, v.anio, v.vab_vbp_corr, v.vab_vbp_const,
       d.nombre_rama, d.nivel, a.estado_dato
FROM sectores.valor_retenido v
JOIN sectores.dim_rama d ON d.codigo_rama = v.codigo_rama
JOIN sectores.dim_anio a ON a.anio = v.anio;
