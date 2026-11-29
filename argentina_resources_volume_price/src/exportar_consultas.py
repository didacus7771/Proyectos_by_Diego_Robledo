"""P-Sectores, Fase 3: ejecuta las consultas Q1 a Q5 de sql/03_consultas.sql y guarda cada resultado.

Salidas: data/processed/consultas/q1.csv ... q5.csv (UTF-8 sin BOM, fin de línea LF, coma de campo,
punto decimal, sin índice, floats sin redondear). Solo lee de la base; no modifica nada en ella.
Las credenciales salen de .env y no se imprimen.

Uso: python -I src/exportar_consultas.py
"""

import re
from pathlib import Path

import pandas as pd
from sqlalchemy import create_engine
from sqlalchemy.engine import URL

PROYECTO = Path(__file__).resolve().parents[1]
SQL = PROYECTO / "sql" / "03_consultas.sql"
SALIDA = PROYECTO / "data" / "processed" / "consultas"
CLAVES_ENV = ["POSTGRES_USER", "POSTGRES_PASSWORD", "POSTGRES_DB", "POSTGRES_HOST", "POSTGRES_PORT"]


def leer_env(ruta):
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


def separar_consultas(texto):
    """Devuelve {'q1': sql, ...}: cada consulta empieza en una línea '-- Qn:' y termina antes de la siguiente."""
    marcas = list(re.finditer(r"^-- (Q[1-5]):", texto, flags=re.MULTILINE))
    consultas = {}
    for i, m in enumerate(marcas):
        fin = marcas[i + 1].start() if i + 1 < len(marcas) else len(texto)
        consultas[m.group(1).lower()] = texto[m.start():fin].strip()
    return consultas


def main():
    consultas = separar_consultas(SQL.read_text(encoding="utf-8"))
    if sorted(consultas) != ["q1", "q2", "q3", "q4", "q5"]:
        raise SystemExit(f"Se esperaban 5 consultas (Q1 a Q5) y se encontraron: {sorted(consultas)}")
    SALIDA.mkdir(parents=True, exist_ok=True)
    engine = crear_engine(leer_env(PROYECTO / ".env"))
    with engine.connect() as conn:
        for nombre in sorted(consultas):
            resultado = conn.exec_driver_sql(consultas[nombre])
            tabla = pd.DataFrame(resultado.fetchall(), columns=list(resultado.keys()))
            tabla.to_csv(SALIDA / f"{nombre}.csv", index=False, lineterminator="\n", encoding="utf-8")
            print(f"{nombre}.csv: {len(tabla)} filas x {tabla.shape[1]} columnas")


if __name__ == "__main__":
    main()
