"""P-Sectores, Fase 2: cálculos.

Entrada (solo estos dos archivos, leídos con float_precision="round_trip"):
    data/processed/vab_largo.csv
    data/processed/dim_rama.csv

Salidas en data/processed/ (UTF-8 sin BOM, fin de línea LF, coma de campo, punto decimal,
sin índice, floats sin redondear):
    participaciones.csv   part_corr, part_vol y precio_rel (2010-2025)
    descomp_anual.csv     descomposición LMDI año contra año (2011-2025)
    descomp_periodos.csv  descomposición LMDI por bloques, total y robustez
    contribuciones.csv    contribución al crecimiento real, principal y de control (2011-2025)
    crecimiento.csv       crecimiento oficial del VAB y suma de las contribuciones de los 16 sectores
    valor_retenido.csv    VAB / VBP a precios corrientes y a precios de 2004 (2010-2025)

Definiciones (S en %, es decir 100 × rama / TOTAL):
    part_corr   = 100 × vab_corr(rama) / vab_corr(TOTAL)
    part_vol    = 100 × vab_const(rama) / vab_const(TOTAL)
    precio_rel  = part_corr / part_vol                (índice, 2004 = 1)
    L(a, b)     = (a - b) / (ln a - ln b);  L(a, a) = a
    LMDI entre t0 y t1:
        delta_part     = part_corr(t1) - part_corr(t0)
        efecto_volumen = L(part_corr(t1), part_corr(t0)) × ln(part_vol(t1) / part_vol(t0))
        efecto_precio  = L(part_corr(t1), part_corr(t0)) × ln(precio_rel(t1) / precio_rel(t0))
    contrib_principal(i, t) = 100 × (vab_const(i, t) - vab_const(i, t-1)) / vab_const(TOTAL, t-1)
    contrib_control(i, t)   = part_corr(i, t-1) × (vab_const(i, t) / vab_const(i, t-1) - 1)

Descriptivo: no hay explicación causal de ningún resultado.
"""

from pathlib import Path

import numpy as np
import pandas as pd

PROYECTO = Path(__file__).resolve().parents[1]
PROCESADOS = PROYECTO / "data" / "processed"

ANIOS_PART = list(range(2010, 2026))  # participaciones y valor retenido
ANIOS_VAR = list(range(2011, 2026))  # descomposición anual y contribuciones
BLOQUES = [
    ("2010-2015", "bloque", 2010, 2015),
    ("2015-2020", "bloque", 2015, 2020),
    ("2020-2025", "bloque", 2020, 2025),
    ("2010-2025", "total", 2010, 2025),
]
ROBUSTEZ = ("2010-2012 a 2023-2025", "robustez", [2010, 2011, 2012], [2023, 2024, 2025])


def media_log(a, b):
    """Media logarítmica L(a, b). Si ln a == ln b devuelve a, sin evaluar la división."""
    a = np.asarray(a, dtype=float)
    b = np.asarray(b, dtype=float)
    salida = a.copy()
    with np.errstate(all="raise"):
        log_a = np.log(a)
        log_b = np.log(b)
        distintos = log_a != log_b
        salida[distintos] = (a[distintos] - b[distintos]) / (log_a[distintos] - log_b[distintos])
    return salida


def lmdi(pc0, pc1, pv0, pv1, pr0, pr1):
    """Devuelve (delta_part, efecto_volumen, efecto_precio) entre dos momentos."""
    pc0, pc1, pv0, pv1, pr0, pr1 = (np.asarray(x, dtype=float) for x in (pc0, pc1, pv0, pv1, pr0, pr1))
    delta = pc1 - pc0
    peso = media_log(pc1, pc0)
    with np.errstate(all="raise"):
        efecto_vol = peso * np.log(pv1 / pv0)
        efecto_precio = peso * np.log(pr1 / pr0)
    return delta, efecto_vol, efecto_precio


def leer_entradas():
    dim = pd.read_csv(PROCESADOS / "dim_rama.csv", keep_default_na=False, float_precision="round_trip")
    largo = pd.read_csv(PROCESADOS / "vab_largo.csv", float_precision="round_trip")
    return dim, largo


def matriz(largo, medida, orden):
    """DataFrame rama × año (solo periodo ANUAL) para una medida, con las ramas en el orden de dim_rama."""
    d = largo[(largo["periodo"] == "ANUAL") & (largo["medida"] == medida)]
    m = d.pivot(index="codigo_rama", columns="anio", values="valor").reindex(orden)
    if m.isna().any().any():
        raise ValueError(f"Hay nulos en la matriz de {medida}")
    return m


def a_largo(orden, anios, **columnas):
    """Arma una tabla larga ordenada por rama (según dim_rama) y luego por año, desde matrices 2D."""
    n = len(anios)
    tabla = pd.DataFrame({"codigo_rama": np.repeat(orden, n), "anio": np.tile(anios, len(orden))})
    for nombre, arr in columnas.items():
        tabla[nombre] = np.asarray(arr, dtype=float).reshape(-1)
    return tabla


def calcular_participaciones(vab_corr, vab_const):
    # Se calcula 100 × (rama / TOTAL), no (100 × rama) / TOTAL: así TOTAL da exactamente 100
    # (con el otro orden, 100 × x / x puede dar 100,00000000000001 por redondeo, y TOTAL
    # dejaría de tener efectos exactamente 0).
    part_corr = 100 * (vab_corr / vab_corr.loc["TOTAL"])
    part_vol = 100 * (vab_const / vab_const.loc["TOTAL"])
    precio_rel = part_corr / part_vol
    return part_corr, part_vol, precio_rel


def calcular_descomp_anual(orden, part_corr, part_vol, precio_rel):
    anios = np.array(ANIOS_VAR)
    pc0, pc1 = part_corr[anios - 1].to_numpy(), part_corr[anios].to_numpy()
    pv0, pv1 = part_vol[anios - 1].to_numpy(), part_vol[anios].to_numpy()
    pr0, pr1 = precio_rel[anios - 1].to_numpy(), precio_rel[anios].to_numpy()
    delta, e_vol, e_precio = lmdi(pc0, pc1, pv0, pv1, pr0, pr1)
    return a_largo(orden, ANIOS_VAR, delta_part=delta, efecto_volumen=e_vol, efecto_precio=e_precio)


def calcular_descomp_periodos(orden, part_corr, part_vol, precio_rel):
    partes = []

    def agregar(periodo, tipo, anio_ini, anio_fin, pc0, pc1, pv0, pv1, pr0, pr1):
        delta, e_vol, e_precio = lmdi(pc0, pc1, pv0, pv1, pr0, pr1)
        partes.append(
            pd.DataFrame(
                {
                    "codigo_rama": orden,
                    "periodo": periodo,
                    "tipo": tipo,
                    "anio_ini": anio_ini,
                    "anio_fin": anio_fin,
                    "part_ini": np.asarray(pc0, dtype=float),
                    "part_fin": np.asarray(pc1, dtype=float),
                    "delta_part": delta,
                    "efecto_volumen": e_vol,
                    "efecto_precio": e_precio,
                }
            )
        )

    for periodo, tipo, a0, a1 in BLOQUES:
        agregar(
            periodo, tipo, a0, a1,
            part_corr[a0].to_numpy(), part_corr[a1].to_numpy(),
            part_vol[a0].to_numpy(), part_vol[a1].to_numpy(),
            precio_rel[a0].to_numpy(), precio_rel[a1].to_numpy(),
        )

    # Robustez: promedios simples de 3 años en cada extremo; el precio relativo de cada extremo
    # es el cociente de los promedios de part_corr y part_vol.
    periodo, tipo, ini, fin = ROBUSTEZ
    pc0, pc1 = part_corr[ini].mean(axis=1).to_numpy(), part_corr[fin].mean(axis=1).to_numpy()
    pv0, pv1 = part_vol[ini].mean(axis=1).to_numpy(), part_vol[fin].mean(axis=1).to_numpy()
    agregar(periodo, tipo, 2010, 2025, pc0, pc1, pv0, pv1, pc0 / pv0, pc1 / pv1)

    tabla = pd.concat(partes, ignore_index=True)
    # Orden: por rama (según dim_rama) y, dentro de cada rama, los 5 períodos en el orden definido.
    orden_rama = {c: i for i, c in enumerate(orden)}
    orden_periodo = {p: i for i, p in enumerate([b[0] for b in BLOQUES] + [ROBUSTEZ[0]])}
    clave = tabla["codigo_rama"].map(orden_rama) * 10 + tabla["periodo"].map(orden_periodo)
    return tabla.assign(_clave=clave).sort_values("_clave", kind="stable").drop(columns="_clave").reset_index(drop=True)


def calcular_contribuciones(orden, sectores, part_corr, vab_const):
    anios = np.array(ANIOS_VAR)
    v0, v1 = vab_const[anios - 1].to_numpy(), vab_const[anios].to_numpy()
    total0 = vab_const.loc["TOTAL", anios - 1].to_numpy()
    principal = 100 * (v1 - v0) / total0
    control = part_corr[anios - 1].to_numpy() * (v1 / v0 - 1)
    contrib = a_largo(orden, ANIOS_VAR, contrib_principal=principal, contrib_control=control)

    es_sector = np.isin(orden, sectores)
    n = len(ANIOS_VAR)
    suma_principal = principal[es_sector].sum(axis=0)
    suma_control = control[es_sector].sum(axis=0)
    crecimiento = pd.DataFrame(
        {
            "anio": ANIOS_VAR,
            "crec_oficial": 100 * (vab_const.loc["TOTAL", anios].to_numpy() / vab_const.loc["TOTAL", anios - 1].to_numpy() - 1),
            "suma_principal_16": suma_principal,
            "suma_control_16": suma_control,
        }
    )
    assert len(crecimiento) == n
    return contrib, crecimiento


def calcular_valor_retenido(orden, largo):
    vab_corr = matriz(largo, "vab_corr", orden)
    vab_const = matriz(largo, "vab_const", orden)
    vbp_corr = matriz(largo, "vbp_corr", orden)
    vbp_const = matriz(largo, "vbp_const", orden)
    anios = ANIOS_PART
    return a_largo(
        orden,
        anios,
        vab_vbp_corr=(vab_corr / vbp_corr)[anios].to_numpy(),
        vab_vbp_const=(vab_const / vbp_const)[anios].to_numpy(),
    )


def verificar_finitos(nombre, tabla):
    numericas = tabla.select_dtypes(include="number")
    if numericas.isna().any().any() or not np.isfinite(numericas.to_numpy()).all():
        raise ValueError(f"{nombre}: hay nulos o valores no finitos")


def escribir(nombre, tabla):
    verificar_finitos(nombre, tabla)
    tabla.to_csv(PROCESADOS / nombre, index=False, lineterminator="\n", encoding="utf-8")
    print(f"{nombre}: {len(tabla)} filas x {tabla.shape[1]} columnas")


def main():
    dim, largo = leer_entradas()
    orden = dim.sort_values("fila_origen")["codigo_rama"].tolist()
    sectores = dim.loc[dim["nivel"] == "sector", "codigo_rama"].tolist()
    print(f"Ramas: {len(orden)} (sectores: {len(sectores)})")

    vab_corr = matriz(largo, "vab_corr", orden)
    vab_const = matriz(largo, "vab_const", orden)
    part_corr, part_vol, precio_rel = calcular_participaciones(vab_corr, vab_const)

    participaciones = a_largo(
        orden, ANIOS_PART,
        part_corr=part_corr[ANIOS_PART].to_numpy(),
        part_vol=part_vol[ANIOS_PART].to_numpy(),
        precio_rel=precio_rel[ANIOS_PART].to_numpy(),
    )
    contribuciones, crecimiento = calcular_contribuciones(orden, sectores, part_corr, vab_const)

    escribir("participaciones.csv", participaciones)
    escribir("descomp_anual.csv", calcular_descomp_anual(orden, part_corr, part_vol, precio_rel))
    escribir("descomp_periodos.csv", calcular_descomp_periodos(orden, part_corr, part_vol, precio_rel))
    escribir("contribuciones.csv", contribuciones)
    escribir("crecimiento.csv", crecimiento)
    escribir("valor_retenido.csv", calcular_valor_retenido(orden, largo))


if __name__ == "__main__":
    main()
