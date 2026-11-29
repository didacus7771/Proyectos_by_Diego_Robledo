"""P-Sectores, Fase 3: verificación de la base PostgreSQL.

Imprime cada control con valor medido, tolerancia y OK/FALLA. Cubre:
  criterio 3: filas por tabla y comparación de cada tabla con su CSV de origen, valor por valor;
  criterio 4: filas por vista, suma de los cuatro grupos de vw_contrib_grupos contra el total, y valores esperados;
  criterio 5: resultados de las consultas Q1 a Q5 (los CSV exportados por src/exportar_consultas.py);
  criterio 7 (parte): contraseña con 0 apariciones fuera de .env (archivos no ignorados y "git log -p --all")
                      y .env ignorado por git. Solo se informa el conteo, nunca el valor.
No cubre (se verifican con otros comandos, registrados en el historial): criterio 6 (determinismo entre
dos cargas), el estado del contenedor del #4 y el hash de data/raw.
Los valores esperados vienen del prompt de la Fase 3 y no se ajustan.
Código de salida: 0 si todo da OK, 1 si algún control da FALLA.

Uso: python -I src/verificar_db.py   (requiere haber corrido cargar_db.py y exportar_consultas.py)
"""

import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from sqlalchemy import create_engine
from sqlalchemy.engine import URL

PROYECTO = Path(__file__).resolve().parents[1]
PROCESADOS = PROYECTO / "data" / "processed"
CONSULTAS = PROCESADOS / "consultas"
CLAVES_ENV = ["POSTGRES_USER", "POSTGRES_PASSWORD", "POSTGRES_DB", "POSTGRES_HOST", "POSTGRES_PORT"]

# tabla: (CSV de origen, columnas de la clave primaria, filas esperadas)
TABLAS = {
    "dim_rama": ("dim_rama.csv", ["codigo_rama"], 68),
    "dim_anio": (None, ["anio"], 22),
    "hechos_vab": ("vab_largo.csv", ["codigo_rama", "medida", "anio", "periodo"], 33456),
    "participaciones": ("participaciones.csv", ["codigo_rama", "anio"], 1088),
    "descomp_anual": ("descomp_anual.csv", ["codigo_rama", "anio"], 1020),
    "descomp_periodos": ("descomp_periodos.csv", ["codigo_rama", "periodo"], 340),
    "contribuciones": ("contribuciones.csv", ["codigo_rama", "anio"], 1020),
    "crecimiento": ("crecimiento.csv", ["anio"], 15),
    "valor_retenido": ("valor_retenido.csv", ["codigo_rama", "anio"], 1088),
}
VISTAS = {
    "vw_participacion": 1088,
    "vw_descomp_anual": 1020,
    "vw_descomp_periodos": 340,
    "vw_contrib_grupos": 60,
    "vw_valor_retenido": 1088,
}

# anio: {grupo: (principal, control)}; "Total" = suma de los cuatro grupos
ESP_GRUPOS = {
    2011: {"Ganadería (A02)": (0.0312, 0.0550), "Hidrocarburos (C01)": (-0.2053, -0.1979), "Minería metalífera (C02)": (-0.0546, -0.0723), "Resto de la economía": (5.6502, 5.5222), "Total": (5.4215, 5.3070)},
    2020: {"Ganadería (A02)": (0.0200, 0.0202), "Hidrocarburos (C01)": (-0.3433, -0.4260), "Minería metalífera (C02)": (-0.0451, -0.0641), "Resto de la economía": (-9.5362, -9.4476), "Total": (-9.9045, -9.9175)},
    2025: {"Ganadería (A02)": (0.0470, 0.0615), "Hidrocarburos (C01)": (0.3397, 0.3162), "Minería metalífera (C02)": (0.0394, 0.0580), "Resto de la economía": (3.1684, 3.4204), "Total": (3.5945, 3.8561)},
}
ESP_Q1 = [  # (codigo_rama, delta, volumen, precio), en este orden
    ("G", 2.7623, -0.6831, 3.4454), ("K", 2.5568, 1.7232, 0.8337), ("J", 1.4959, 0.8122, 0.6838),
    ("H", 1.0170, 0.2277, 0.7893), ("E", 0.4833, 0.2065, 0.2768), ("N", 0.4695, 0.9273, -0.4579),
    ("M", 0.0408, 1.0815, -1.0408), ("B", 0.0169, 0.0694, -0.0525), ("C", -0.0500, 0.4462, -0.4962),
    ("P", -0.2158, -0.0290, -0.1868), ("L", -0.4131, 1.1321, -1.5452), ("O", -0.5980, -0.6274, 0.0293),
    ("F", -0.9573, -0.7094, -0.2479), ("I", -1.4935, 0.2382, -1.7317), ("A", -2.0550, -0.3998, -1.6553),
    ("D", -3.0597, -3.4492, 0.3895),
]
ESP_Q2 = {"A02": 14, "C01": 9, "C02": 9}
ESP_Q3 = {  # rama: (año alza, alza, año baja, baja)
    "A02": (2020, 0.5793, 2016, -0.5643),
    "C01": (2018, 1.0227, 2020, -0.9991),
    "C02": (2019, 0.1919, 2013, -0.2169),
}
ESP_Q5 = {"A02": 0.4448, "C01": 0.8719, "C02": -0.0373}

resultados = []


def control(criterio, nombre, medido, tolerancia, ok):
    estado = "OK" if ok else "FALLA"
    resultados.append((criterio, nombre, estado))
    print(f"[{estado}] criterio {criterio} | {nombre} | medido: {medido} | tolerancia: {tolerancia}")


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


def consultar(conn, sql):
    r = conn.exec_driver_sql(sql)
    return pd.DataFrame(r.fetchall(), columns=list(r.keys()))


def esperado_dim_anio():
    anios = list(range(2004, 2026))
    estado = ["definitivo" if a <= 2023 else ("provisorio" if a == 2024 else "preliminar") for a in anios]
    return pd.DataFrame({"anio": anios, "estado_dato": estado})


def cargar_origen(nombre_csv, tabla):
    if tabla == "dim_anio":
        return esperado_dim_anio()
    if tabla == "dim_rama":
        d = pd.read_csv(PROCESADOS / nombre_csv, keep_default_na=False, float_precision="round_trip")
        d["codigo_padre"] = d["codigo_padre"].where(d["codigo_padre"] != "", None)
        return d
    return pd.read_csv(PROCESADOS / nombre_csv, float_precision="round_trip")


def celdas_distintas(db, csv, clave):
    """Cuenta celdas distintas entre dos tablas con las mismas columnas, comparando valor por valor (exacto)."""
    db = db.sort_values(clave).reset_index(drop=True)
    csv = csv[list(db.columns)].sort_values(clave).reset_index(drop=True)
    if db.shape != csv.shape:
        return None
    total = 0
    for col in db.columns:
        a = db[col].to_numpy(dtype=object)
        b = csv[col].to_numpy(dtype=object)
        # Dos nulos (None o NaN) cuentan como iguales; con el tipo texto de pandas el NULL llega como NaN.
        iguales = np.array([(pd.isna(x) and pd.isna(y)) or (x == y) for x, y in zip(a, b)])
        total += int((~iguales).sum())
    return total


def controles_tablas(conn):
    for tabla, (csv, clave, esperadas) in TABLAS.items():
        db = consultar(conn, f"SELECT * FROM sectores.{tabla}")
        control(3, f"filas de {tabla}", len(db), f"= {esperadas}", len(db) == esperadas)
        origen = cargar_origen(csv, tabla)
        dif = celdas_distintas(db, origen, clave)
        etiqueta = csv if csv else "valores generados (dim_anio)"
        control(3, f"{tabla} contra {etiqueta}: celdas distintas", dif, "= 0", dif == 0)
    nulos = consultar(conn, "SELECT codigo_rama FROM sectores.dim_rama WHERE codigo_padre IS NULL")["codigo_rama"].tolist()
    control(3, "dim_rama: ramas con codigo_padre NULL", nulos, "= ['TOTAL']", nulos == ["TOTAL"])


def controles_vistas(conn):
    for vista, esperadas in VISTAS.items():
        n = conn.exec_driver_sql(f"SELECT COUNT(*) FROM sectores.{vista}").scalar()
        control(4, f"filas de {vista}", n, f"= {esperadas}", n == esperadas)
    sumas = consultar(
        conn,
        "SELECT g.anio, SUM(g.contrib_principal) - k.crec_oficial AS dif_principal, "
        "SUM(g.contrib_control) - k.suma_control_16 AS dif_control "
        "FROM sectores.vw_contrib_grupos g JOIN sectores.crecimiento k ON k.anio = g.anio "
        "GROUP BY g.anio, k.crec_oficial, k.suma_control_16",
    )
    m = float(max(sumas["dif_principal"].abs().max(), sumas["dif_control"].abs().max()))
    control(4, "vw_contrib_grupos: |suma de los 4 grupos - total del año| (máx.)", repr(m), "<= 1e-12", m <= 1e-12)
    grupos = consultar(conn, "SELECT anio, grupo, contrib_principal, contrib_control FROM sectores.vw_contrib_grupos")
    for anio, esp in ESP_GRUPOS.items():
        d = grupos[grupos["anio"] == anio].set_index("grupo")
        for grupo, (p, c) in esp.items():
            if grupo == "Total":
                obt = (float(d["contrib_principal"].sum()), float(d["contrib_control"].sum()))
            else:
                obt = (float(d.loc[grupo, "contrib_principal"]), float(d.loc[grupo, "contrib_control"]))
            dif = max(abs(obt[0] - p), abs(obt[1] - c))
            control(4, f"{anio} {grupo} [principal, control]", list(obt), f"esperado {[p, c]}, dif máx. {dif:.2e} <= 1e-4", dif <= 1e-4)


def controles_consultas():
    q1 = pd.read_csv(CONSULTAS / "q1.csv", float_precision="round_trip")
    orden = q1["codigo_rama"].tolist()
    control(5, "Q1 orden de los 16 sectores", orden, f"esperado {[e[0] for e in ESP_Q1]}", orden == [e[0] for e in ESP_Q1])
    for i, (cod, d, v, p) in enumerate(ESP_Q1):
        fila = q1.iloc[i]
        obt = [float(fila["delta_part"]), float(fila["efecto_volumen"]), float(fila["efecto_precio"])]
        dif = max(abs(obt[0] - d), abs(obt[1] - v), abs(obt[2] - p))
        control(5, f"Q1 {cod} [delta, volumen, precio]", obt, f"esperado {[d, v, p]}, dif máx. {dif:.2e} <= 1e-4", fila["codigo_rama"] == cod and dif <= 1e-4)
    q2 = pd.read_csv(CONSULTAS / "q2.csv").set_index("codigo_rama")
    for rama, esp in ESP_Q2.items():
        obt = (int(q2.loc[rama, "anios_precio_mayor"]), int(q2.loc[rama, "anios_totales"]))
        control(5, f"Q2 {rama} [años con |precio| > |volumen|, años]", list(obt), f"esperado [{esp}, 15]", obt == (esp, 15))
    q3 = pd.read_csv(CONSULTAS / "q3.csv", float_precision="round_trip").set_index("codigo_rama")
    for rama, (a_alza, alza, a_baja, baja) in ESP_Q3.items():
        f = q3.loc[rama]
        obt = [int(f["anio_mayor_alza"]), float(f["mayor_alza"]), int(f["anio_mayor_baja"]), float(f["mayor_baja"])]
        dif = max(abs(obt[1] - alza), abs(obt[3] - baja))
        ok = obt[0] == a_alza and obt[2] == a_baja and dif <= 1e-4
        control(5, f"Q3 {rama} [año alza, alza, año baja, baja]", obt, f"esperado {[a_alza, alza, a_baja, baja]}, dif máx. {dif:.2e} <= 1e-4", ok)
    q4 = pd.read_csv(CONSULTAS / "q4.csv", float_precision="round_trip")
    for _, f in q4.iterrows():
        v = float(f["max_abs_diferencia"])
        control(5, f"Q4 {f['tabla']}: máx. |delta - volumen - precio|", repr(v), "<= 1e-12", v <= 1e-12)
    q5 = pd.read_csv(CONSULTAS / "q5.csv", float_precision="round_trip").set_index("codigo_rama")
    for rama, esp in ESP_Q5.items():
        v = float(q5.loc[rama, "suma_contrib_principal"])
        control(5, f"Q5 {rama} suma de contrib_principal", repr(v), f"esperado {esp}, dif {abs(v - esp):.2e} <= 1e-4", abs(v - esp) <= 1e-4)


def git(*args):
    return subprocess.run(["git", *args], cwd=PROYECTO, capture_output=True, check=True).stdout


def controles_seguridad(contrasena):
    ignorado = subprocess.run(["git", "check-ignore", "-q", ".env"], cwd=PROYECTO).returncode == 0
    control(7, ".env ignorado por git (git check-ignore)", ignorado, "= True", ignorado)
    clave = contrasena.encode("utf-8")
    archivos = git("ls-files", "--cached", "--others", "--exclude-standard", "-z").split(b"\0")
    en_archivos = 0
    revisados = 0
    for nombre in archivos:
        if not nombre:
            continue
        ruta = PROYECTO / nombre.decode("utf-8")
        if ruta.is_file():
            revisados += 1
            en_archivos += ruta.read_bytes().count(clave)
    control(7, f"apariciones de la contraseña en archivos no ignorados ({revisados} archivos)", en_archivos, "= 0", en_archivos == 0)
    en_log = git("log", "-p", "--all").count(clave)
    control(7, 'apariciones de la contraseña en "git log -p --all"', en_log, "= 0", en_log == 0)


def main():
    env = leer_env(PROYECTO / ".env")
    engine = crear_engine(env)
    with engine.connect() as conn:
        controles_tablas(conn)
        controles_vistas(conn)
    controles_consultas()
    controles_seguridad(env["POSTGRES_PASSWORD"])
    fallas = [r for r in resultados if r[2] == "FALLA"]
    print()
    print(f"Controles: {len(resultados)} | OK: {len(resultados) - len(fallas)} | FALLA: {len(fallas)}")
    sys.exit(1 if fallas else 0)


if __name__ == "__main__":
    main()
