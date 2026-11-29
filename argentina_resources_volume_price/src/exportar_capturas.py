"""P-Sectores, Fase 4 (cierre): exporta las 6 páginas del PDF del tablero a PNG para el README.

Uso: python -I src/exportar_capturas.py <entrada.pdf> <carpeta_salida>
Ejemplo: python -I src/exportar_capturas.py dashboard/P-Sectores.pdf dashboard/capturas

- Ancho fijo de 1600 px (el alto sale de la proporción de cada página).
- Determinista: misma entrada y misma versión de PyMuPDF dan los mismos bytes (sin metadatos de fecha en el PNG).
- No edita ni recorta las imágenes. Requiere pymupdf (versión fija en requirements.txt).
"""

import hashlib
import sys
from pathlib import Path

import pymupdf

ANCHO = 1600
NOMBRES = ["p1_respuesta.png", "p2_participacion.png", "p3_anio_por_anio.png", "p4_motores.png",
           "p5_valor_retenido.png", "p6_metodo.png"]


def main():
    if len(sys.argv) != 3:
        raise SystemExit("Uso: python -I src/exportar_capturas.py <entrada.pdf> <carpeta_salida>")
    entrada, salida = Path(sys.argv[1]), Path(sys.argv[2])
    doc = pymupdf.open(entrada)
    if doc.page_count != len(NOMBRES):
        raise SystemExit(f"El PDF tiene {doc.page_count} páginas; se esperaban {len(NOMBRES)}.")
    salida.mkdir(parents=True, exist_ok=True)
    for pagina, nombre in zip(doc, NOMBRES):
        escala = ANCHO / pagina.rect.width
        pix = pagina.get_pixmap(matrix=pymupdf.Matrix(escala, escala), alpha=False)
        ruta = salida / nombre
        pix.save(ruta)
        print(f"{ruta.as_posix()}: {pix.width} x {pix.height} px, sha256 {hashlib.sha256(ruta.read_bytes()).hexdigest()}")
    doc.close()


if __name__ == "__main__":
    main()
