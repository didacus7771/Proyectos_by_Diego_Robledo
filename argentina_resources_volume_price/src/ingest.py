"""Ingesta del Excel de VBP y VAB del INDEC a dos tablas limpias en formato largo.

Salidas (en data/processed/):
  - dim_rama.csv:   una fila por rama (68).
  - vab_largo.csv:  una fila por rama, cuadro, año y período.

Reglas que respeta este script:
  - data/raw/ es de solo lectura: solo se lee.
  - Los valores trimestrales vienen anualizados: el año sale de la columna "Total",
    nunca se suman trimestres.
  - La identidad de una rama es su fila de origen, no su nombre.
"""
import hashlib
import re
import sys
from pathlib import Path

import pandas as pd

PROYECTO = Path(__file__).resolve().parents[1]
RAW = PROYECTO / "data" / "raw" / "sh_VBP_VAB_09_26.xls"
PROCESSED = PROYECTO / "data" / "processed"
SHA256_ESPERADO = "6c9677e2f8b953648a9b2a2f3377c8e440d9921cb262fbd5d53877dd36a2a396"

# Cuadro -> medida
MEDIDAS = {
    1: "vbp_const",
    2: "vbp_corr",
    3: "vab_const",
    4: "vab_corr",
    5: "ivf",
    6: "ipi",
}
CUADROS_ANUALES = (1, 2)  # solo valores anuales
ETIQUETAS_PERIODO = {
    "1º trimestre": "T1",
    "2º trimestre": "T2",
    "3º trimestre": "T3",
    "4º trimestre": "T4",
    "Total": "ANUAL",
}
ORDEN_PERIODO = {"T1": 1, "T2": 2, "T3": 3, "T4": 4, "ANUAL": 5}

FILA_TOTAL = 6
FILA_ULTIMA = 74
# fila -> código de sector
SECTORES = {
    8: "A", 15: "B", 16: "C", 19: "D", 44: "E", 48: "F", 49: "G", 50: "H",
    53: "I", 56: "J", 60: "K", 63: "L", 64: "M", 67: "N", 70: "O", 74: "P",
}


def sha256_archivo(ruta: Path) -> str:
    h = hashlib.sha256()
    with open(ruta, "rb") as f:
        for bloque in iter(lambda: f.read(1 << 20), b""):
            h.update(bloque)
    return h.hexdigest()


def anio_de(valor) -> int:
    """Extrae los 4 dígitos del año ('2024 (1)', 2004, 2004.0)."""
    m = re.search(r"\d{4}", str(valor))
    if m is None:
        raise ValueError(f"No se pudo extraer el año de {valor!r}")
    return int(m.group())


def estado_dato(anio: int) -> str:
    if anio <= 2023:
        return "definitivo"
    if anio == 2024:
        return "provisorio"
    return "preliminar"  # 2025 y 2026


def construir_dim_rama(cuadro3: pd.DataFrame) -> pd.DataFrame:
    """68 ramas: 1 total, 16 sectores, 51 subramas (nombres del Cuadro 3)."""
    filas = [
        i for i in range(FILA_TOTAL, FILA_ULTIMA + 1) if pd.notna(cuadro3.iat[i, 0])
    ]
    registros = []
    sector_actual = None
    orden = 0
    for i in filas:
        nombre = str(cuadro3.iat[i, 0]).strip()
        if i == FILA_TOTAL:
            registros.append((i, "TOTAL", "Total a precios básicos", "total", ""))
        elif i in SECTORES:
            sector_actual = SECTORES[i]
            orden = 0
            registros.append((i, sector_actual, nombre, "sector", "TOTAL"))
        else:
            orden += 1
            registros.append(
                (i, f"{sector_actual}{orden:02d}", nombre, "subrama", sector_actual)
            )
    return pd.DataFrame(
        registros,
        columns=["fila_origen", "codigo_rama", "nombre_rama", "nivel", "codigo_padre"],
    )


def columnas_periodo(hoja: pd.DataFrame, cuadro: int) -> list:
    """Lista de (columna, año, período) de un cuadro."""
    if cuadro in CUADROS_ANUALES:
        cols = []
        for c in range(1, hoja.shape[1]):
            v = hoja.iat[3, c]
            if pd.notna(v):
                cols.append((c, anio_de(v), "ANUAL"))
        return cols
    cols = []
    anio = None
    for c in range(1, hoja.shape[1]):
        if pd.notna(hoja.iat[3, c]):
            anio = anio_de(hoja.iat[3, c])  # el año solo está en la 1ª columna del bloque
        etiqueta = hoja.iat[4, c]
        if pd.isna(etiqueta):
            continue  # columna separadora
        cols.append((c, anio, ETIQUETAS_PERIODO[str(etiqueta).strip()]))
    return cols


def construir_largo(hojas: dict, dim: pd.DataFrame) -> pd.DataFrame:
    partes = []
    for cuadro, medida in MEDIDAS.items():
        hoja = hojas[f"Cuadro {cuadro}"]
        columnas = columnas_periodo(hoja, cuadro)
        for fila, codigo in zip(dim["fila_origen"], dim["codigo_rama"]):
            for col, anio, periodo in columnas:
                partes.append(
                    (codigo, fila, cuadro, medida, anio, periodo,
                     hoja.iat[fila, col], estado_dato(anio))
                )
    largo = pd.DataFrame(
        partes,
        columns=["codigo_rama", "fila_origen", "cuadro", "medida", "anio",
                 "periodo", "valor", "estado_dato"],
    )
    largo["valor"] = pd.to_numeric(largo["valor"], errors="raise").astype("float64")
    largo["_orden"] = largo["periodo"].map(ORDEN_PERIODO)
    largo = (
        largo.sort_values(["cuadro", "fila_origen", "anio", "_orden"], kind="stable")
        .drop(columns="_orden")
        .reset_index(drop=True)
    )
    return largo


def escribir_csv(df: pd.DataFrame, ruta: Path) -> None:
    # UTF-8 sin BOM, LF, coma como separador, punto decimal, sin índice.
    df.to_csv(ruta, index=False, encoding="utf-8", lineterminator="\n", sep=",")


def main() -> int:
    sha = sha256_archivo(RAW)
    print(f"SHA-256 de RAW: {sha}")
    if sha != SHA256_ESPERADO:
        print("BLOQUEADO: el SHA-256 de RAW no coincide con el esperado.")
        return 1

    hojas = pd.read_excel(RAW, sheet_name=None, header=None, engine="xlrd")

    dim = construir_dim_rama(hojas["Cuadro 3"])
    largo = construir_largo(hojas, dim)

    PROCESSED.mkdir(parents=True, exist_ok=True)
    escribir_csv(dim, PROCESSED / "dim_rama.csv")
    escribir_csv(largo, PROCESSED / "vab_largo.csv")
    print(f"dim_rama.csv: {len(dim)} filas")
    print(f"vab_largo.csv: {len(largo)} filas")
    return 0


if __name__ == "__main__":
    sys.exit(main())
