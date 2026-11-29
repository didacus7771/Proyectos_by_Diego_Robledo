"""Verificación de la ingesta (Fase 1): criterios 1 a 8 del prompt.

Lee SOLO los CSV de data/processed (el Excel de RAW se toca únicamente para
calcular su SHA-256). Cada control imprime: valor medido, tolerancia y OK/FALLA.
Termina con código 1 si algún control falla.
"""
import hashlib
import sys
from pathlib import Path

import numpy as np
import pandas as pd

PROYECTO = Path(__file__).resolve().parents[1]
RAW = PROYECTO / "data" / "raw" / "sh_VBP_VAB_09_26.xls"
PROC = PROYECTO / "data" / "processed"
SHA256_ESPERADO = "6c9677e2f8b953648a9b2a2f3377c8e440d9921cb262fbd5d53877dd36a2a396"

fallas = []


def control(nombre, medido, tolerancia, ok):
    estado = "OK" if ok else "FALLA"
    print(f"[{estado}] {nombre} | medido: {medido} | tolerancia: {tolerancia}")
    if not ok:
        fallas.append(nombre)


def sha256_archivo(ruta):
    h = hashlib.sha256()
    with open(ruta, "rb") as f:
        for bloque in iter(lambda: f.read(1 << 20), b""):
            h.update(bloque)
    return h.hexdigest()


def reldif(a, b):
    return (a - b).abs() / b.abs()


def main():
    # ---------------- Criterio 1: RAW sin cambios ----------------
    print("== Criterio 1: SHA-256 de RAW")
    sha = sha256_archivo(RAW)
    control("SHA-256 de RAW", sha, "igual a " + SHA256_ESPERADO, sha == SHA256_ESPERADO)

    dim = pd.read_csv(PROC / "dim_rama.csv", keep_default_na=False)
    largo = pd.read_csv(PROC / "vab_largo.csv")

    # ---------------- Criterio 2: dim_rama ----------------
    print("== Criterio 2: dim_rama.csv")
    control("filas de dim_rama", len(dim), "= 68", len(dim) == 68)
    niveles = dim["nivel"].value_counts().to_dict()
    control("niveles (total, sector, subrama)",
            (niveles.get("total"), niveles.get("sector"), niveles.get("subrama")),
            "= (1, 16, 51)",
            (niveles.get("total"), niveles.get("sector"), niveles.get("subrama")) == (1, 16, 51))
    filas_foco = dim.set_index("codigo_rama")["fila_origen"].to_dict()
    for codigo, fila in (("A02", 10), ("C01", 17), ("C02", 18)):
        control(f"fila de {codigo}", filas_foco.get(codigo), f"= {fila}", filas_foco.get(codigo) == fila)
    control("codigo_rama únicos", dim["codigo_rama"].is_unique, "= True", dim["codigo_rama"].is_unique)
    control("fila_origen únicas", dim["fila_origen"].is_unique, "= True", dim["fila_origen"].is_unique)

    # ---------------- Criterio 3: vab_largo ----------------
    print("== Criterio 3: vab_largo.csv")
    control("filas de vab_largo", len(largo), "= 33456", len(largo) == 33456)
    esperado = {"vbp_const": 1496, "vbp_corr": 1496, "vab_const": 7616,
                "vab_corr": 7616, "ivf": 7616, "ipi": 7616}
    por_medida = largo["medida"].value_counts().to_dict()
    for medida, n in esperado.items():
        control(f"filas de {medida}", por_medida.get(medida), f"= {n}", por_medida.get(medida) == n)
    nulos = int(largo["valor"].isna().sum())
    control("valores nulos", nulos, "= 0", nulos == 0)
    control("tipo de 'valor'", str(largo["valor"].dtype), "= float64 (numérico)",
            pd.api.types.is_float_dtype(largo["valor"]))
    control("valores no finitos", int((~np.isfinite(largo["valor"])).sum()), "= 0",
            int((~np.isfinite(largo["valor"])).sum()) == 0)
    control("rango de años", (int(largo["anio"].min()), int(largo["anio"].max())),
            "= (2004, 2026)", (largo["anio"].min(), largo["anio"].max()) == (2004, 2026))
    trim = largo[largo["medida"].isin(["vab_const", "vab_corr", "ivf", "ipi"])]
    p2026 = sorted(trim.loc[trim["anio"] == 2026, "periodo"].unique())
    control("períodos de 2026 en medidas trimestrales", p2026, "= ['T1', 'T2'] (sin ANUAL)",
            p2026 == ["T1", "T2"])
    vbp = largo[largo["medida"].isin(["vbp_const", "vbp_corr"])]
    control("períodos de vbp_*", sorted(vbp["periodo"].unique()), "= ['ANUAL']",
            sorted(vbp["periodo"].unique()) == ["ANUAL"])
    control("años de vbp_*", (int(vbp["anio"].min()), int(vbp["anio"].max())),
            "= (2004, 2025)", (vbp["anio"].min(), vbp["anio"].max()) == (2004, 2025))
    control("claves duplicadas (rama, medida, año, período)",
            int(largo.duplicated(["codigo_rama", "medida", "anio", "periodo"]).sum()), "= 0",
            int(largo.duplicated(["codigo_rama", "medida", "anio", "periodo"]).sum()) == 0)
    estados = largo.groupby("anio")["estado_dato"].agg(lambda s: sorted(set(s))).to_dict()
    ok_estados = all(
        estados[a] == (["definitivo"] if a <= 2023 else ["provisorio"] if a == 2024 else ["preliminar"])
        for a in estados
    )
    control("estado_dato por año", "2004-2023 definitivo, 2024 provisorio, 2025-2026 preliminar",
            "según notas del Excel", ok_estados)

    # ---------------- Criterio 4: aditividad ----------------
    print("== Criterio 4: aditividad")
    clave = ["medida", "anio", "periodo"]
    sectores = dim.loc[dim["nivel"] == "sector", "codigo_rama"]
    max_a, max_a_dato = 0.0, None
    max_b, max_b_dato = 0.0, None
    for medida in ("vbp_const", "vbp_corr", "vab_const", "vab_corr"):
        d = largo[largo["medida"] == medida]
        total = d[d["codigo_rama"] == "TOTAL"].set_index(clave)["valor"]
        suma_sect = d[d["codigo_rama"].isin(sectores)].groupby(clave)["valor"].sum()
        r = reldif(suma_sect, total.reindex(suma_sect.index))
        if r.max() > max_a:
            max_a, max_a_dato = float(r.max()), (medida, r.idxmax())
        # subramas contra su sector
        sub = d.merge(dim[["codigo_rama", "nivel", "codigo_padre"]], on="codigo_rama")
        sub = sub[sub["nivel"] == "subrama"]
        suma_sub = sub.groupby(["codigo_padre"] + clave)["valor"].sum()
        sec = d[d["codigo_rama"].isin(sectores)].rename(columns={"codigo_rama": "codigo_padre"})
        sec = sec.set_index(["codigo_padre"] + clave)["valor"]
        r2 = reldif(suma_sub, sec.reindex(suma_sub.index))
        if r2.max() > max_b:
            max_b, max_b_dato = float(r2.max()), (medida, r2.idxmax())
    control("4a: suma de 16 sectores contra TOTAL, dif. relativa máxima",
            f"{max_a:.3e} en {max_a_dato}", "<= 1e-12", max_a <= 1e-12)
    control("4b: suma de subramas contra su sector, dif. relativa máxima",
            f"{max_b:.3e} en {max_b_dato}", "<= 1e-6", max_b <= 1e-6)

    # ---------------- Criterio 5: consistencia de índices ----------------
    print("== Criterio 5: consistencia de índices")
    ancho = largo.pivot_table(index=["codigo_rama", "anio", "periodo"], columns="medida",
                              values="valor", aggfunc="first")
    ancho = ancho.dropna(subset=["vab_const", "vab_corr", "ivf", "ipi"])
    control("5: ramas cubiertas", ancho.index.get_level_values(0).nunique(), "= 68",
            ancho.index.get_level_values(0).nunique() == 68)
    ipi_calc = ancho["vab_corr"] / ancho["vab_const"] * 100
    r5a = reldif(ancho["ipi"], ipi_calc)
    control("5a: ipi contra vab_corr / vab_const * 100, dif. relativa máxima",
            f"{r5a.max():.3e} en {r5a.idxmax()}", "<= 1e-8", r5a.max() <= 1e-8)
    base = ancho.xs("ANUAL", level="periodo")["vab_const"].xs(2004, level="anio")
    base_alineada = ancho.index.get_level_values("codigo_rama").map(base)
    ivf_calc = ancho["vab_const"] / np.asarray(base_alineada) * 100
    r5b = reldif(ancho["ivf"], ivf_calc)
    control("5b: ivf contra vab_const / vab_const(2004, ANUAL) * 100, dif. relativa máxima",
            f"{r5b.max():.3e} en {r5b.idxmax()}", "<= 1e-8", r5b.max() <= 1e-8)

    # ---------------- Criterio 6: valores esperados ----------------
    print("== Criterio 6: valores esperados")

    def v(codigo, medida, anio, periodo):
        s = largo[(largo["codigo_rama"] == codigo) & (largo["medida"] == medida)
                  & (largo["anio"] == anio) & (largo["periodo"] == periodo)]["valor"]
        return float(s.iloc[0])

    for medida, anio, periodo, esp in (
        ("vab_const", 2004, "ANUAL", 412427.459383),
        ("vab_corr", 2004, "ANUAL", 412427.459383),
        ("vab_const", 2025, "ANUAL", 608096.973573),
        ("vab_corr", 2025, "ANUAL", 721180378.191235),
        ("vab_corr", 2026, "T2", 974263054.140783),
    ):
        m = v("TOTAL", medida, anio, periodo)
        control(f"{medida} TOTAL {anio} {periodo}", repr(m), f"= {esp} +/- 0.001",
                abs(m - esp) <= 0.001)
    participaciones = {
        (2010, "vab_corr"): {"A02": 3.0436, "C01": 3.4458, "C02": 1.1708, "A": 8.2452, "C": 4.6166},
        (2010, "vab_const"): {"A02": 1.7257, "C01": 3.5746, "C02": 0.8835, "A": 9.0256, "C": 4.4581},
        (2025, "vab_corr"): {"A02": 2.9103, "C01": 3.3545, "C02": 1.2121, "A": 6.1901, "C": 4.5666},
        (2025, "vab_const"): {"A02": 2.0179, "C01": 4.1378, "C02": 0.7752, "A": 8.5361, "C": 4.9130},
    }
    for (anio, medida), ramas in participaciones.items():
        tot = v("TOTAL", medida, anio, "ANUAL")
        for codigo, esp in ramas.items():
            m = v(codigo, medida, anio, "ANUAL") / tot * 100
            control(f"participación {codigo} {anio} {medida} (%)", f"{m:.6f}",
                    f"= {esp} +/- 0.0001", abs(m - esp) <= 0.0001)

    # ---------------- Criterio 7: determinismo (hashes actuales) ----------------
    print("== Criterio 7: SHA-256 actuales de los CSV (comparar con la otra corrida de ingest.py)")
    for nombre in ("dim_rama.csv", "vab_largo.csv"):
        print(f"      {sha256_archivo(PROC / nombre)}  {nombre}")

    # ---------------- Criterio 8: codificación ----------------
    print("== Criterio 8: codificación de los archivos de texto nuevos")
    archivos = [PROC / "dim_rama.csv", PROC / "vab_largo.csv",
                PROYECTO / "src" / "ingest.py", PROYECTO / "src" / "verificar_ingesta.py",
                PROYECTO / ".gitignore", PROYECTO / ".gitattributes",
                PROYECTO / "requirements.txt"]
    for ruta in archivos:
        datos = ruta.read_bytes()
        sin_bom = not datos.startswith(b"\xef\xbb\xbf")
        try:
            datos.decode("utf-8")
            utf8 = True
        except UnicodeDecodeError:
            utf8 = False
        extra = ""
        ok = sin_bom and utf8
        if ruta.suffix == ".csv":
            lf = b"\r" not in datos
            ok = ok and lf
            extra = f", sin CR: {lf}"
        control(f"{ruta.name}", f"primeros 3 bytes: {datos[:3].hex()}, UTF-8 válido: {utf8}{extra}",
                "UTF-8 sin BOM", ok)

    print()
    if fallas:
        print(f"RESULTADO: {len(fallas)} control(es) con FALLA:")
        for f in fallas:
            print("  -", f)
        return 1
    print("RESULTADO: todos los controles OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
