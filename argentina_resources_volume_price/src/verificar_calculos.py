"""P-Sectores, Fase 2: verificación de los cálculos.

Lee SOLO los CSV de salida de src/calculos.py (y vab_largo.csv para la identidad del índice de
precios) e imprime cada control con el valor medido, la tolerancia y OK/FALLA.

Cubre los criterios 3 a 8 de la sección 6 del prompt de la Fase 2. Los criterios 1 (git), 2
(notebook), 9 (determinismo) y 10 (alcance) no se pueden comprobar leyendo CSV y se verifican
con otros comandos, que quedan registrados en el historial.

Los valores esperados vienen del prompt de la Fase 2 (calculados en claude.ai). No se ajustan.
Código de salida: 0 si todos los controles dan OK, 1 si alguno da FALLA.
"""

import sys
from pathlib import Path

import numpy as np
import pandas as pd

PROCESADOS = Path(__file__).resolve().parents[1] / "data" / "processed"

FILAS_ESPERADAS = {
    "participaciones.csv": 1088,
    "descomp_anual.csv": 1020,
    "descomp_periodos.csv": 340,
    "contribuciones.csv": 1020,
    "crecimiento.csv": 15,
    "valor_retenido.csv": 1088,
}

# (rama, periodo): (part_ini, part_fin, delta, volumen, precio)
ESP_PERIODOS = {
    ("A02", "2010-2015"): (3.0436, 2.6867, -0.3569, -0.2182, -0.1387),
    ("A02", "2015-2020"): (2.6867, 2.4043, -0.2825, 0.6005, -0.8830),
    ("A02", "2020-2025"): (2.4043, 2.9103, 0.5061, -0.0092, 0.5153),
    ("A02", "2010-2025"): (3.0436, 2.9103, -0.1333, 0.4656, -0.5989),
    ("A02", "2010-2012 a 2023-2025"): (2.7698, 2.7962, 0.0264, 0.4522, -0.4258),
    ("C01", "2010-2015"): (3.4458, 3.0369, -0.4089, -0.5079, 0.0990),
    ("C01", "2015-2020"): (3.0369, 2.8068, -0.2300, -0.0310, -0.1991),
    ("C01", "2020-2025"): (2.8068, 3.3545, 0.5476, 0.9643, -0.4166),
    ("C01", "2010-2025"): (3.4458, 3.3545, -0.0913, 0.4975, -0.5888),
    ("C01", "2010-2012 a 2023-2025"): (3.0662, 3.3664, 0.3002, 0.5048, -0.2046),
    ("C02", "2010-2015"): (1.1708, 0.7564, -0.4144, -0.1173, -0.2971),
    ("C02", "2015-2020"): (0.7564, 0.8967, 0.1403, -0.1132, 0.2535),
    ("C02", "2020-2025"): (0.8967, 1.2121, 0.3154, 0.1362, 0.1792),
    ("C02", "2010-2025"): (1.1708, 1.2121, 0.0413, -0.1558, 0.1972),
    ("C02", "2010-2012 a 2023-2025"): (1.1082, 1.1372, 0.0289, -0.0844, 0.1133),
    ("A", "2010-2025"): (8.2452, 6.1901, -2.0550, -0.3998, -1.6553),
    ("C", "2010-2025"): (4.6166, 4.5666, -0.0500, 0.4462, -0.4962),
}

# (rama, año): (delta, volumen, precio)
ESP_ANUAL = {
    ("A02", 2014): (0.3473, -0.0648, 0.4121),
    ("A02", 2018): (-0.3389, 0.1719, -0.5108),
    ("A02", 2025): (0.2383, -0.0350, 0.2733),
    ("C01", 2014): (0.9111, 0.0554, 0.8557),
    ("C01", 2018): (1.0227, 0.1734, 0.8493),
    ("C01", 2025): (-0.3201, 0.1659, -0.4861),
    ("C02", 2014): (0.0283, 0.0851, -0.0569),
    ("C02", 2018): (0.0164, -0.0245, 0.0409),
    ("C02", 2025): (0.0877, 0.0174, 0.0702),
}

ESP_CRECIMIENTO = {  # año: (crec_oficial, suma_control_16)
    2011: (5.4215, 5.3070),
    2018: (-2.6876, -1.8902),
    2020: (-9.9045, -9.9175),
    2025: (3.5945, 3.8561),
}

ESP_CONTRIB = {  # (rama, año): (principal, control)
    ("A02", 2011): (0.0312, 0.0550),
    ("C01", 2011): (-0.2053, -0.1979),
    ("C02", 2011): (-0.0546, -0.0723),
    ("A02", 2018): (0.1103, 0.1408),
    ("C01", 2018): (0.0728, 0.0732),
    ("C02", 2018): (-0.0432, -0.0428),
    ("C01", 2020): (-0.3433, -0.4260),
    ("C01", 2025): (0.3397, 0.3162),
    ("A02", 2025): (0.0470, 0.0615),
    ("C02", 2025): (0.0394, 0.0580),
}

ESP_RETENIDO = {  # (rama, año): (vab_vbp_corr, vab_vbp_const)
    ("A02", 2010): (0.6143, 0.4454),
    ("A02", 2025): (0.6213, 0.4492),
    ("C01", 2010): (0.5814, 0.6178),
    ("C01", 2025): (0.5334, 0.6202),
    ("C02", 2010): (0.6645, 0.6692),
    ("C02", 2025): (0.6444, 0.6484),
    ("TOTAL", 2010): (0.5110, 0.4882),
    ("TOTAL", 2025): (0.5147, 0.4904),
}

resultados = []


def control(criterio, nombre, medido, tolerancia, ok):
    estado = "OK" if ok else "FALLA"
    resultados.append((criterio, nombre, estado))
    print(f"[{estado}] criterio {criterio} | {nombre} | medido: {medido} | tolerancia: {tolerancia}")


def leer(nombre):
    return pd.read_csv(PROCESADOS / nombre, float_precision="round_trip")


def main():
    t = {n: leer(n) for n in FILAS_ESPERADAS}
    largo = pd.read_csv(PROCESADOS / "vab_largo.csv", float_precision="round_trip")

    # Criterio 3: conteos, nulos, infinitos y TOTAL
    for nombre, esperado in FILAS_ESPERADAS.items():
        control(3, f"filas de {nombre}", len(t[nombre]), f"= {esperado}", len(t[nombre]) == esperado)
    for nombre, tabla in t.items():
        num = tabla.select_dtypes(include="number")
        nulos = int(num.isna().sum().sum())
        no_finitos = int((~np.isfinite(num.to_numpy())).sum())
        control(3, f"nulos e infinitos en {nombre}", f"nulos={nulos}, no finitos={no_finitos}", "= 0", nulos == 0 and no_finitos == 0)
    for nombre in ("descomp_anual.csv", "descomp_periodos.csv"):
        tot = t[nombre][t[nombre]["codigo_rama"] == "TOTAL"]
        m = float(tot[["efecto_volumen", "efecto_precio"]].abs().max().max())
        control(3, f"TOTAL: efecto_volumen y efecto_precio en {nombre} (máx. abs.)", repr(m), "= 0", m == 0.0)

    # Criterio 4a: precio_rel contra ipi rama / ipi TOTAL (vab_largo.csv)
    ipi = largo[(largo["periodo"] == "ANUAL") & (largo["medida"] == "ipi")].pivot(index="codigo_rama", columns="anio", values="valor")
    razon = (ipi / ipi.loc["TOTAL"]).stack()  # serie indexada por (codigo_rama, anio)
    part = t["participaciones.csv"].set_index(["codigo_rama", "anio"])
    ratio = razon.reindex(part.index).to_numpy()
    rel = float(np.max(np.abs(part["precio_rel"].to_numpy() - ratio) / np.abs(ratio)))
    control(4, "a) precio_rel vs ipi rama / ipi TOTAL (diferencia relativa máx.)", repr(rel), "<= 1e-8", rel <= 1e-8)

    # Criterio 4b: la suma de efectos reproduce delta_part
    for nombre in ("descomp_anual.csv", "descomp_periodos.csv"):
        d = t[nombre]
        m = float((d["delta_part"] - d["efecto_volumen"] - d["efecto_precio"]).abs().max())
        control(4, f"b) |delta_part - efecto_volumen - efecto_precio| en {nombre} (máx.)", repr(m), "<= 1e-12", m <= 1e-12)

    # Criterio 4c: la suma principal de los 16 sectores reproduce el crecimiento oficial
    c = t["crecimiento.csv"]
    m = float((c["suma_principal_16"] - c["crec_oficial"]).abs().max())
    control(4, "c) |suma_principal_16 - crec_oficial| (máx.)", repr(m), "<= 1e-10", m <= 1e-10)

    # Criterio 5: descomposición por períodos
    dp = t["descomp_periodos.csv"].set_index(["codigo_rama", "periodo"])
    cols = ["part_ini", "part_fin", "delta_part", "efecto_volumen", "efecto_precio"]
    for (rama, periodo), esp in ESP_PERIODOS.items():
        obt = dp.loc[(rama, periodo), cols].to_numpy(dtype=float)
        dif = float(np.max(np.abs(obt - np.array(esp))))
        control(5, f"{rama} {periodo} {cols}", [float(x) for x in obt], f"esperado {list(esp)}, dif máx. {dif:.2e} <= 1e-4", dif <= 1e-4)

    # Criterio 6: descomposición anual
    da = t["descomp_anual.csv"].set_index(["codigo_rama", "anio"])
    for (rama, anio), esp in ESP_ANUAL.items():
        obt = da.loc[(rama, anio), ["delta_part", "efecto_volumen", "efecto_precio"]].to_numpy(dtype=float)
        dif = float(np.max(np.abs(obt - np.array(esp))))
        control(6, f"{rama} {anio} [delta, volumen, precio]", [float(x) for x in obt], f"esperado {list(esp)}, dif máx. {dif:.2e} <= 1e-4", dif <= 1e-4)

    # Criterio 7: contribuciones y crecimiento
    cr = t["crecimiento.csv"].set_index("anio")
    for anio, esp in ESP_CRECIMIENTO.items():
        obt = cr.loc[anio, ["crec_oficial", "suma_control_16"]].to_numpy(dtype=float)
        dif = float(np.max(np.abs(obt - np.array(esp))))
        control(7, f"{anio} [crec_oficial, suma_control_16]", [float(x) for x in obt], f"esperado {list(esp)}, dif máx. {dif:.2e} <= 1e-4", dif <= 1e-4)
    co = t["contribuciones.csv"].set_index(["codigo_rama", "anio"])
    for (rama, anio), esp in ESP_CONTRIB.items():
        obt = co.loc[(rama, anio), ["contrib_principal", "contrib_control"]].to_numpy(dtype=float)
        dif = float(np.max(np.abs(obt - np.array(esp))))
        control(7, f"{rama} {anio} [principal, control]", [float(x) for x in obt], f"esperado {list(esp)}, dif máx. {dif:.2e} <= 1e-4", dif <= 1e-4)

    # Criterio 8: valor retenido
    vr = t["valor_retenido.csv"]
    vri = vr.set_index(["codigo_rama", "anio"])
    for (rama, anio), esp in ESP_RETENIDO.items():
        obt = vri.loc[(rama, anio), ["vab_vbp_corr", "vab_vbp_const"]].to_numpy(dtype=float)
        dif = float(np.max(np.abs(obt - np.array(esp))))
        control(8, f"{rama} {anio} [vab_vbp_corr, vab_vbp_const]", [float(x) for x in obt], f"esperado {list(esp)}, dif máx. {dif:.2e} <= 1e-4", dif <= 1e-4)
    mn, mx = float(vr["vab_vbp_corr"].min()), float(vr["vab_vbp_corr"].max())
    control(8, "vab_vbp_corr dentro de (0, 1]", f"mín={mn!r}, máx={mx!r}", "0 < x <= 1", mn > 0 and mx <= 1)

    fallas = [r for r in resultados if r[2] == "FALLA"]
    print()
    print(f"Controles: {len(resultados)} | OK: {len(resultados) - len(fallas)} | FALLA: {len(fallas)}")
    sys.exit(1 if fallas else 0)


if __name__ == "__main__":
    main()
