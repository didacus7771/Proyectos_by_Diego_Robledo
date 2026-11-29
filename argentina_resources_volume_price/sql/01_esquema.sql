-- P-Sectores, Fase 3: esquema "sectores" (9 tablas).
-- Todo valor numérico decimal es double precision. Los nombres de columna son los de los CSV de data/processed/.
-- Lo ejecuta src/cargar_db.py, que antes borra solo este esquema (DROP SCHEMA IF EXISTS sectores CASCADE).

CREATE SCHEMA sectores;

CREATE TABLE sectores.dim_rama (
    codigo_rama  text PRIMARY KEY,
    fila_origen  integer NOT NULL UNIQUE,
    nombre_rama  text NOT NULL,
    nivel        text NOT NULL CHECK (nivel IN ('total', 'sector', 'subrama')),
    codigo_padre text REFERENCES sectores.dim_rama (codigo_rama),
    CHECK ((nivel = 'total') = (codigo_padre IS NULL))
);

CREATE TABLE sectores.dim_anio (
    anio        integer PRIMARY KEY,
    estado_dato text NOT NULL
);

CREATE TABLE sectores.hechos_vab (
    codigo_rama text NOT NULL REFERENCES sectores.dim_rama (codigo_rama),
    fila_origen integer NOT NULL,
    cuadro      integer NOT NULL,
    medida      text NOT NULL,
    anio        integer NOT NULL,
    periodo     text NOT NULL,
    valor       double precision NOT NULL,
    estado_dato text NOT NULL,
    PRIMARY KEY (codigo_rama, medida, anio, periodo)
);

CREATE TABLE sectores.participaciones (
    codigo_rama text NOT NULL REFERENCES sectores.dim_rama (codigo_rama),
    anio        integer NOT NULL REFERENCES sectores.dim_anio (anio),
    part_corr   double precision NOT NULL,
    part_vol    double precision NOT NULL,
    precio_rel  double precision NOT NULL,
    PRIMARY KEY (codigo_rama, anio)
);

CREATE TABLE sectores.descomp_anual (
    codigo_rama    text NOT NULL REFERENCES sectores.dim_rama (codigo_rama),
    anio           integer NOT NULL REFERENCES sectores.dim_anio (anio),
    delta_part     double precision NOT NULL,
    efecto_volumen double precision NOT NULL,
    efecto_precio  double precision NOT NULL,
    PRIMARY KEY (codigo_rama, anio)
);

CREATE TABLE sectores.descomp_periodos (
    codigo_rama    text NOT NULL REFERENCES sectores.dim_rama (codigo_rama),
    periodo        text NOT NULL,
    tipo           text NOT NULL,
    anio_ini       integer NOT NULL,
    anio_fin       integer NOT NULL,
    part_ini       double precision NOT NULL,
    part_fin       double precision NOT NULL,
    delta_part     double precision NOT NULL,
    efecto_volumen double precision NOT NULL,
    efecto_precio  double precision NOT NULL,
    PRIMARY KEY (codigo_rama, periodo)
);

CREATE TABLE sectores.contribuciones (
    codigo_rama       text NOT NULL REFERENCES sectores.dim_rama (codigo_rama),
    anio              integer NOT NULL REFERENCES sectores.dim_anio (anio),
    contrib_principal double precision NOT NULL,
    contrib_control   double precision NOT NULL,
    PRIMARY KEY (codigo_rama, anio)
);

CREATE TABLE sectores.crecimiento (
    anio              integer PRIMARY KEY REFERENCES sectores.dim_anio (anio),
    crec_oficial      double precision NOT NULL,
    suma_principal_16 double precision NOT NULL,
    suma_control_16   double precision NOT NULL
);

CREATE TABLE sectores.valor_retenido (
    codigo_rama   text NOT NULL REFERENCES sectores.dim_rama (codigo_rama),
    anio          integer NOT NULL REFERENCES sectores.dim_anio (anio),
    vab_vbp_corr  double precision NOT NULL,
    vab_vbp_const double precision NOT NULL,
    PRIMARY KEY (codigo_rama, anio)
);
