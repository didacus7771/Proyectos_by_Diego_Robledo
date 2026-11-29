"""P-Sectores, Fase 3: carga de los CSV en PostgreSQL (esquema "sectores").

Lee las credenciales de P-Sectores/.env (nunca imprime la contraseña), lee los 8 CSV de
data/processed/ con float_precision="round_trip", borra SOLO el esquema "sectores"
(DROP SCHEMA IF EXISTS sectores CASCADE), lo recrea con sql/01_esquema.sql, carga las 9 tablas
y crea las vistas de sql/02_vistas.sql, todo en una sola transacción. dim_anio se genera aquí.
Si algo falla, la transacción se revierte y la base queda como estaba.

Uso: python -I src/cargar_db.py
"""

from pathlib import Path

import pandas as pd
from sqlalchemy import create_engine
from sqlalchemy.engine import URL

PROYECTO = Path(__file__).resolve().parents[1]
PROCESADOS = PROYECTO / "data" / "processed"
SQL = PROYECTO / "sql"
CLAVES_ENV = ["POSTGRES_USER", "POSTGRES_PASSWORD", "POSTGRES_DB", "POSTGRES_HOST", "POSTGRES_PORT"]


def leer_env(ruta):
    """Lee un .env simple (CLAVE=valor). No imprime nada."""
    env = {}
    for linea in ruta.read_text(encoding="utf-8").splitlines():
        linea = linea.strip()
        if not linea or linea.startswith("#") or "=" not in linea:
            continue
        clave, valor = linea.split("=", 1)
        env[clave.strip()] = valor.strip().strip('"').strip("'")
    faltan = [k for k in CLAVES_ENV if not env.get(k)]
    if faltan:
        raise SystemExit(f"Faltan claves en .env (o están vacías): {faltan}")
    return env


def crear_engine(env):
    url = URL.create(
        "postgresql+psycopg2",
        username=env["POSTGRES_USER"],
        password=env["POSTGRES_PASSWORD"],
        host=env["POSTGRES_HOST"],
        port=int(env["POSTGRES_PORT"]),
        database=env["POSTGRES_DB"],
    )
    return create_engine(url)


def leer_csv(nombre, **kwargs):
    tabla = pd.read_csv(PROCESADOS / nombre, float_precision="round_trip", **kwargs)
    if tabla.isna().any().any():
        raise ValueError(f"{nombre}: hay valores nulos")
    return tabla


def preparar_tablas():
    """Devuelve la lista ordenada [(nombre_tabla, DataFrame)] lista para cargar."""
    dim_rama = pd.read_csv(PROCESADOS / "dim_rama.csv", keep_default_na=False, float_precision="round_trip")
    dim_rama["codigo_padre"] = dim_rama["codigo_padre"].where(dim_rama["codigo_padre"] != "", None)
    dim_rama = dim_rama.sort_values("fila_origen").reset_index(drop=True)

    anios = list(range(2004, 2026))
    estado = ["definitivo" if a <= 2023 else ("provisorio" if a == 2024 else "preliminar") for a in anios]
    dim_anio = pd.DataFrame({"anio": anios, "estado_dato": estado})

    return [
        ("dim_rama", dim_rama),
        ("dim_anio", dim_anio),
        ("hechos_vab", leer_csv("vab_largo.csv")),
        ("participaciones", leer_csv("participaciones.csv")),
        ("descomp_anual", leer_csv("descomp_anual.csv")),
        ("descomp_periodos", leer_csv("descomp_periodos.csv")),
        ("contribuciones", leer_csv("contribuciones.csv")),
        ("crecimiento", leer_csv("crecimiento.csv")),
        ("valor_retenido", leer_csv("valor_retenido.csv")),
    ]


def main():
    env = leer_env(PROYECTO / ".env")
    esquema = (SQL / "01_esquema.sql").read_text(encoding="utf-8")
    vistas = (SQL / "02_vistas.sql").read_text(encoding="utf-8")
    tablas = preparar_tablas()
    engine = crear_engine(env)

    with engine.begin() as conn:
        conn.exec_driver_sql("DROP SCHEMA IF EXISTS sectores CASCADE")
        conn.exec_driver_sql(esquema)
        for nombre, tabla in tablas:
            tabla.to_sql(nombre, conn, schema="sectores", if_exists="append", index=False, method="multi", chunksize=1000)
        conn.exec_driver_sql(vistas)
        print("Filas por tabla (dentro de la transacción):")
        for nombre, _ in tablas:
            n = conn.exec_driver_sql(f"SELECT COUNT(*) FROM sectores.{nombre}").scalar()
            print(f"  {nombre}: {n}")
        print("Filas por vista:")
        for vista in ["vw_participacion", "vw_descomp_anual", "vw_descomp_periodos", "vw_contrib_grupos", "vw_valor_retenido"]:
            n = conn.exec_driver_sql(f"SELECT COUNT(*) FROM sectores.{vista}").scalar()
            print(f"  {vista}: {n}")
    print("Carga confirmada (transacción cerrada).")


if __name__ == "__main__":
    main()
