"""P-Sectores, Fase 4a: validación ESTRUCTURAL del proyecto Power BI (dashboard/pbip/).

Esto NO prueba que el informe se vea bien ni que abra: la prueba real es abrirlo en Power BI Desktop
(Fase 4b). Comprueba e imprime, con OK/FALLA:
  C1  todos los .json son JSON válido; los .tmdl existen y no están vacíos
  C2  6 páginas con los nombres y el orden de la sección 3 del prompt
  C3  cada campo o medida que usa un visual existe en el modelo (tabla y nombre)
  C4  cada título, subtítulo y texto aprobado (sección 4 del prompt) aparece literalmente en el informe
  C5  ninguna de las palabras prohibidas aparece en los textos del informe
  C6  contraseña de .env con 0 apariciones en dashboard/ (sin imprimirla) y sin rutas absolutas de Windows
  C7  escala vertical fija de 0 a 4,5 en los dos gráficos de participación de la página 2
  C8  UTF-8 sin BOM y sin CR en MEDIDAS.txt, TEXTOS.md y este script
  N1 a N7 (corrección de la Fase 4a): medidas protegidas con HASONEVALUE, formatos, selectores de selección única,
  tablas sin totales, .gitignore, determinismo del generador (regenera dashboard/ dos veces) y TEXTOS.md sin cambios.
  H1 a H5 (corrección 3): sin subtítulo automático, eje de años 2010/2011 a 2025, posiciones de S4, guía actualizada.
  G1 a G10 (corrección 2): posiciones, letras, títulos, colores por serie, tarjetas y selectores, tipos estándar, tablas,
  T3 a T6, medida Aporte acumulado, GUIA_DISENO.md; G11 es el control N6 (determinismo); G12 son C6 y C8 (sin credenciales ni
  rutas absolutas; UTF-8 sin BOM y sin CR, incluidos GUIA_DISENO.md y los dos scripts).
  Extra (criterio 3): las 17 medidas y la columna calculada están en el modelo y en MEDIDAS.txt; los textos están en
  TEXTOS.md; ningún .pbix; los visuales de cada página caben en 1280 x 720 y no se superponen.
Los textos esperados se leen del prompt (fuente de verdad), no del generador.

Cierre de la fase 4: la fuente de verdad del tablero es el .pbip que guardó Power BI Desktop en dashboard/pbip/,
no el generador. Por eso:
  - G1 y H3 (posiciones del generador) y N6/H5 (determinismo del generador) se informan como
    "NO APLICA AL .pbip FINAL" en el modo normal. Siguen en el código y corren con --contra-generador, que genera el
    tablero en una carpeta temporal fuera del repo, lo controla ahí y la borra al terminar. Ningún modo escribe en dashboard/.
  - J1 a J8 controlan el .pbip final: textos literales de TEXTOS.md (J1), palabras prohibidas (J2), medidas del TMDL
    iguales a MEDIDAS.txt (J3), visuales dentro de 1280 x 720 y sin superposiciones nuevas (J4), sin subtítulos automáticos
    (J5), sin la contraseña de .env (J6, también dentro del .pbix descomprimido en una carpeta temporal), sin rutas
    absolutas (J7) y tamaños del .pbix y del PDF (J8).

Cierre de la fase 4, corrección 1 (decisión de Diego, 2026-11-28): el tablero final es exactamente el que Diego guardó en
Desktop y su diseño está aprobado. En el modo normal:
  - Los valores esperados de C1, C6, Extra, N4, G2, G3, G5, G7, G10/H4 y J4 describen el .pbip final (cada cambio lleva su
    causa en un comentario). Ningún control compara el .pbip final contra el generador.
  - Estados: OK, FALLA, INFO, NO APLICA AL .pbip FINAL y ACEPTADO (diseño aceptado por Diego; no es una falla).
  - J1, J2, J3, J5, J6, J7, J8 y los hashes de TEXTOS.md no se relajan.
Con --contra-generador corren G0, G1, H3 y N6 y además C1, G2, G3, G5, G7, N4 y G10/H4 con sus valores esperados
ORIGINALES, sobre el tablero generado en una carpeta temporal: el generador sigue verificado contra su propia especificación.
Código de salida: 0 si ningún control da FALLA, 1 si alguno da FALLA.

Uso: python -I src/verificar_pbip.py                     (controles sobre el .pbip final de dashboard/)
     python -I src/verificar_pbip.py --contra-generador  (controles del generador, en una carpeta temporal)
"""

import argparse
import hashlib
import json
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

PROYECTO = Path(__file__).resolve().parents[1]
DASHBOARD = PROYECTO / "dashboard"
PBIP = DASHBOARD / "pbip"
REPORT = PBIP / "P-Sectores.Report"
MODELO = PBIP / "P-Sectores.SemanticModel"
PROMPT = PROYECTO.parent / "RED NEURONAL" / "P-Sectores" / "prompts" / "fase-4a.txt"

PAGINAS_ESPERADAS = ["Respuesta", "Participación", "Año por año", "Motores del crecimiento", "Valor retenido", "Método y límites"]
MEDIDAS_ESPERADAS = [
    "Cambio total (pp)", "Efecto volumen (pp)", "Efecto precio (pp)", "Cambio anual (pp)", "Volumen anual (pp)",
    "Precio anual (pp)", "Participación corriente (%)", "Participación en volumen (%)",
    "Índice de precio relativo (2004 = 1)", "Años con precio dominante", "Aporte (pp)",
    "Suma de aportes 2011-2025 (pp)", "Aporte acumulado (pp)", "Crecimiento del año (%)", "Valor retenido corriente",
    "Valor retenido constante", "Control de la identidad",
]
TMDL_ESPERADOS = [
    "database.tmdl", "model.tmdl", "expressions.tmdl", "relationships.tmdl", "cultures/es-AR.tmdl",
    "tables/dim_rama.tmdl", "tables/dim_anio.tmdl", "tables/vw_participacion.tmdl", "tables/vw_descomp_anual.tmdl",
    "tables/vw_descomp_periodos.tmdl", "tables/vw_contrib_grupos.tmdl", "tables/crecimiento.tmdl",
    "tables/vw_valor_retenido.tmdl", "tables/Calculo.tmdl", "tables/Medidas.tmdl",
]
# C1 en el modo normal: Power BI Desktop renombró tables/Calculo.tmdl a tables/Cálculo.tmdl al guardar (cierre de la fase 4).
TMDL_ESPERADOS_FINAL = [t if t != "tables/Calculo.tmdl" else "tables/Cálculo.tmdl" for t in TMDL_ESPERADOS]
# Textos de cuadros de texto que la guía de diseño (sección 1.5 de la corrección 2) agrega a la sección 4.
TEXTOS_GUIA = {"P1": {"Cambio total", "Efecto volumen", "Efecto precio"}}
PALABRAS_PROHIBIDAS =["porque", "debido a", "gracias a", "causó", "provocó", "impulsado por"]
CLAVES_ENV = ["POSTGRES_PASSWORD"]

resultados = []
# True: controles sobre el .pbip final (valores esperados del cierre). False: --contra-generador (valores originales).
MODO_FINAL = True
ACEPTADO_POR = "Aceptado por decisión de Diego, 2026-11-28"


def control(codigo, nombre, medido, esperado, ok):
    estado = "OK" if ok else "FALLA"
    resultados.append((codigo, nombre, estado))
    print(f"[{estado}] {codigo} | {nombre} | medido: {medido} | esperado: {esperado}")


def info(codigo, texto):
    resultados.append((codigo, texto, "INFO"))
    print(f"[INFO] {codigo} | {texto}")


def aceptado(codigo, nombre, medido):
    """Diseño aprobado por Diego (decisión D2): se informa, no es una falla."""
    resultados.append((codigo, nombre, "ACEPTADO"))
    print(f"[ACEPTADO] {codigo} | {nombre} | medido: {medido} | {ACEPTADO_POR}")


# ------------------------------------------------------------------ utilidades
def leer_textos_aprobados():
    """Devuelve {'P1': [(etiqueta, parrafo_completo), ...], ...} leído de la sección 4 del prompt."""
    lineas = PROMPT.read_text(encoding="utf-8").splitlines()
    ini = next(i for i, l in enumerate(lineas) if l.startswith("4. TEXTOS APROBADOS"))
    fin = next(i for i, l in enumerate(lineas) if l.startswith("Copiar también estos textos"))
    textos, pagina = {}, None
    for linea in lineas[ini + 1:fin]:
        if re.fullmatch(r"P[1-6]", linea.strip()):
            pagina = linea.strip()
            textos[pagina] = []
            continue
        m = re.match(r"^\s{2}([^:]+): (.*)$", linea)
        if pagina and m:
            etiqueta, valor = m.group(1), m.group(2)
            parrafo = valor if etiqueta in ("Título", "Subtítulo") else f"{etiqueta}: {valor}"
            textos[pagina].append((etiqueta, parrafo))
    return textos


def cargar_json(ruta):
    return json.loads(ruta.read_text(encoding="utf-8"))


def desquotar(nombre):
    nombre = nombre.strip()
    if nombre.startswith("'") and nombre.endswith("'"):
        return nombre[1:-1].replace("''", "'")
    return nombre


def leer_modelo():
    """Devuelve ({tabla: {'columnas': set, 'medidas': set}})."""
    tablas = {}
    for ruta in (MODELO / "definition" / "tables").glob("*.tmdl"):
        actual = None
        for linea in ruta.read_text(encoding="utf-8").splitlines():
            m = re.match(r"^table (.+)$", linea)
            if m:
                actual = desquotar(m.group(1))
                tablas[actual] = {"columnas": set(), "medidas": set()}
                continue
            # El nombre puede ir entre comillas simples y traer " = " adentro (por ejemplo "(2004 = 1)").
            m = re.match(r"^\tcolumn ('(?:[^']|'')+'|\S+)(?: = .*)?$", linea)
            if m and actual:
                tablas[actual]["columnas"].add(desquotar(m.group(1)))
                continue
            m = re.match(r"^\tmeasure ('(?:[^']|'')+'|\S+) = ", linea)
            if m and actual:
                tablas[actual]["medidas"].add(desquotar(m.group(1)))
    return tablas


def campos_de_visual(nodo, alias=None, salida=None):
    """Recorre un JSON y devuelve [(entidad, propiedad, 'Column'|'Measure')] de todos los campos usados."""
    if salida is None:
        salida = []
    alias = dict(alias or {})
    if isinstance(nodo, dict):
        if isinstance(nodo.get("From"), list):
            for f in nodo["From"]:
                alias[f["Name"]] = f["Entity"]
        for tipo in ("Column", "Measure"):
            if tipo in nodo and isinstance(nodo[tipo], dict) and "Expression" in nodo[tipo]:
                ref = nodo[tipo]["Expression"].get("SourceRef", {})
                entidad = ref.get("Entity") or alias.get(ref.get("Source"))
                salida.append((entidad, nodo[tipo]["Property"], tipo))
        for valor in nodo.values():
            campos_de_visual(valor, alias, salida)
    elif isinstance(nodo, list):
        for v in nodo:
            campos_de_visual(v, alias, salida)
    return salida


def literales_texto(nodo, salida=None):
    """Todos los literales de texto ('...') de un JSON de visual."""
    if salida is None:
        salida = []
    if isinstance(nodo, dict):
        for k, v in nodo.items():
            if k == "Value" and isinstance(v, str) and v.startswith("'") and v.endswith("'"):
                salida.append(v[1:-1])
            else:
                literales_texto(v, salida)
    elif isinstance(nodo, list):
        for v in nodo:
            literales_texto(v, salida)
    return salida


def parrafos_textbox(visual):
    if visual["visual"].get("visualType") != "textbox":
        return []
    props = visual["visual"]["objects"]["general"][0]["properties"]
    return ["".join(r["value"] for r in p["textRuns"]) for p in props["paragraphs"]]


def paginas():
    orden = cargar_json(REPORT / "definition" / "pages" / "pages.json")["pageOrder"]
    resultado = []
    for nombre in orden:
        base = REPORT / "definition" / "pages" / nombre
        pagina = cargar_json(base / "page.json")
        visuales = [cargar_json(r) for r in sorted((base / "visuals").glob("*/visual.json"))]
        resultado.append((pagina, visuales))
    return resultado


# ------------------------------------------------------------------ controles
def c1():
    jsons = [r for r in PBIP.rglob("*") if r.is_file() and (r.suffix in (".json", ".pbip", ".pbir", ".pbism") or r.name == ".platform")]
    invalidos = []
    for r in jsons:
        try:
            json.loads(r.read_text(encoding="utf-8"))
        except Exception as e:  # noqa: BLE001
            invalidos.append(f"{r.relative_to(PBIP)}: {e}")
    control("C1", "archivos JSON válidos", f"{len(jsons) - len(invalidos)} de {len(jsons)}", "todos", not invalidos)
    for i in invalidos:
        print("   ", i)
    faltan = []
    esperados = TMDL_ESPERADOS_FINAL if MODO_FINAL else TMDL_ESPERADOS
    for t in esperados:
        ruta = MODELO / "definition" / t
        if not ruta.is_file() or ruta.stat().st_size == 0:
            faltan.append(t)
    control("C1", f"archivos .tmdl existentes y no vacíos ({len(esperados)} esperados)", f"faltan o vacíos: {faltan}", "ninguno", not faltan)


def c2():
    nombres = [p["displayName"] for p, _ in paginas()]
    control("C2", "páginas y orden", nombres, PAGINAS_ESPERADAS, nombres == PAGINAS_ESPERADAS)
    ok = all(p["width"] == 1280 and p["height"] == 720 for p, _ in paginas())
    if MODO_FINAL and not ok:
        # Intento 5 del cierre: Diego decidió (2026-11-28 21:34) dejar P5 como está; una página de otro tamaño queda ACEPTADA.
        distintas = [(p["displayName"], p["width"], p["height"]) for p, _ in paginas() if (p["width"], p["height"]) != (1280, 720)]
        aceptado("C2", "tamaño de página 1280 x 720", f"páginas de otro tamaño: {distintas}")
        return
    control("C2", "tamaño de página 1280 x 720", ok, True, ok)


def c3(modelo):
    sin_modelo = []
    total = 0
    for pagina, visuales in paginas():
        for v in visuales:
            for entidad, prop, tipo in campos_de_visual(v):
                total += 1
                t = modelo.get(entidad)
                existe = t is not None and prop in (t["columnas"] if tipo == "Column" else t["medidas"])
                if not existe:
                    sin_modelo.append((pagina["displayName"], entidad, prop, tipo))
    control("C3", f"campos de visuales que existen en el modelo ({total} usos)", f"inexistentes: {sin_modelo}", "ninguno", not sin_modelo)
    # Relaciones: tablas y columnas existentes
    rel = (MODELO / "definition" / "relationships.tmdl").read_text(encoding="utf-8")
    malas = []
    for lado in re.findall(r"^\t(?:fromColumn|toColumn): (.+)$", rel, flags=re.MULTILINE):
        m = re.match(r"^('(?:[^']|'')+'|[^.]+)\.(.+)$", lado.strip())
        t, c = desquotar(m.group(1)), desquotar(m.group(2))
        if t not in modelo or c not in modelo[t]["columnas"]:
            malas.append(lado)
    n_rel = len(re.findall(r"^relationship ", rel, flags=re.MULTILINE))
    control("C3", f"relaciones con tablas y columnas existentes ({n_rel} relaciones)", f"inexistentes: {malas}", "ninguna", not malas)


def c4(textos):
    todos_parrafos = {}
    for (pagina, visuales), clave in zip(paginas(), ["P1", "P2", "P3", "P4", "P5", "P6"]):
        todos_parrafos[clave] = [p for v in visuales for p in parrafos_textbox(v)]
    faltan = []
    total = 0
    for clave, lista in textos.items():
        for etiqueta, parrafo in lista:
            total += 1
            if parrafo not in todos_parrafos[clave]:
                faltan.append((clave, etiqueta))
    control("C4", f"textos aprobados presentes de forma literal ({total} esperados)", f"faltan: {faltan}", "ninguno", not faltan)
    extra = []
    for clave, parrafos in todos_parrafos.items():
        esperados = {p for _, p in textos[clave]} | TEXTOS_GUIA.get(clave, set())
        for p in parrafos:
            if p.strip() and p not in esperados:
                extra.append((clave, p[:60]))
    control("C4", "textos de cuadros de texto que no están en la sección 4 (salvo los 3 encabezados de columna de P1 de la guía 1.5)",
            extra, "ninguno", not extra)
    # Textos que no son de la sección 4 (solo informativo): títulos de visuales, ejes y leyendas.
    otros = {}
    for (pagina, visuales), clave in zip(paginas(), ["P1", "P2", "P3", "P4", "P5", "P6"]):
        for v in visuales:
            if v["visual"].get("visualType") == "textbox":
                continue
            for t in literales_texto(v):
                otros.setdefault(clave, set()).add(t)
    for clave in sorted(otros):
        info("C4", f"{clave}: otros literales de texto en visuales (títulos, ejes, selectores, filtros): {sorted(otros[clave])}")


def c5():
    hallados = []
    for (pagina, visuales) in paginas():
        for v in visuales:
            textos = parrafos_textbox(v) + literales_texto(v)
            for t in textos:
                for palabra in PALABRAS_PROHIBIDAS:
                    if re.search(rf"\b{re.escape(palabra)}\b", t, flags=re.IGNORECASE):
                        hallados.append((pagina["displayName"], palabra))
    control("C5", "palabras prohibidas en textos del informe", hallados, "ninguna", not hallados)


def leer_contrasena():
    for linea in (PROYECTO / ".env").read_text(encoding="utf-8").splitlines():
        if linea.startswith("POSTGRES_PASSWORD="):
            return linea.split("=", 1)[1].strip().strip('"').strip("'")
    raise SystemExit("No se encontró POSTGRES_PASSWORD en .env")


def c6():
    clave = leer_contrasena().encode("utf-8")
    archivos = [r for r in DASHBOARD.rglob("*") if r.is_file()]
    apariciones = sum(r.read_bytes().count(clave) for r in archivos)
    control("C6", f"apariciones de la contraseña en dashboard/ ({len(archivos)} archivos)", apariciones, 0, apariciones == 0)
    if MODO_FINAL:
        # C6a: el patrón viejo da falsos positivos en los bytes comprimidos de PNG y PDF; lo reemplaza J7 (cierre de la fase 4).
        no_aplica("C6a", 'rutas absolutas de Windows ("C:\\") en dashboard/ con el patrón viejo',
                  "lo reemplaza J7, que evita los falsos positivos en binarios")
        # C6b: el .pbix pasó a ser entregable en la fase 4; se espera exactamente uno, dashboard/P-Sectores.pbix.
        pbix = sorted(r.relative_to(PROYECTO).as_posix() for r in PROYECTO.rglob("*.pbix") if ".venv" not in r.parts)
        control("C6b", "archivos .pbix en P-Sectores", pbix, ["dashboard/P-Sectores.pbix"], pbix == ["dashboard/P-Sectores.pbix"])
        return
    rutas = []
    for r in archivos:
        texto = r.read_bytes().decode("utf-8", errors="replace")
        if re.search(r"[A-Za-z]:\\", texto):
            rutas.append(str(r.relative_to(DASHBOARD)))
    control("C6", 'rutas absolutas de Windows ("C:\\") en dashboard/', rutas, "ninguna", not rutas)
    pbix = [str(r.relative_to(PROYECTO)) for r in PROYECTO.rglob("*.pbix") if ".venv" not in r.parts]
    control("C6", "archivos .pbix en P-Sectores", pbix, "ninguno", not pbix)


def c7():
    _, visuales = paginas()[1]
    lineas = [v for v in visuales if v["visual"].get("visualType") == "lineChart"]
    participacion = []
    for v in lineas:
        medidas = [c[1] for c in campos_de_visual(v["visual"]["query"]) if c[2] == "Measure"]
        if medidas and medidas[0] in ("Participación corriente (%)", "Participación en volumen (%)"):
            participacion.append(v)
    ok_n = len(participacion) == 2
    control("C7", "gráficos de líneas de participación en la página 2", len(participacion), 2, ok_n)
    for v in participacion:
        props = v["visual"]["objects"]["valueAxis"][0]["properties"]
        ini = props.get("start", {}).get("expr", {}).get("Literal", {}).get("Value")
        fin = props.get("end", {}).get("expr", {}).get("Literal", {}).get("Value")
        nombre = [c[1] for c in campos_de_visual(v["visual"]["query"]) if c[2] == "Measure"][0]
        control("C7", f"escala vertical de {nombre}", f"inicio={ini}, fin={fin}", "inicio=0D, fin=4.5D", ini == "0D" and fin == "4.5D")


def c8():
    for ruta in [DASHBOARD / "MEDIDAS.txt", DASHBOARD / "TEXTOS.md", DASHBOARD / "GUIA_DISENO.md",
                 Path(__file__).resolve(), Path(__file__).resolve().with_name("generar_pbip.py")]:
        b = ruta.read_bytes()
        b.decode("utf-8")
        ok = b[:3] != b"\xef\xbb\xbf" and b.count(b"\r") == 0
        control("C8", f"{ruta.name}: UTF-8 estricto, sin BOM y sin CR", f"bytes={len(b)}, BOM={b[:3] == b'\xef\xbb\xbf'}, CR={b.count(b'\r')}", "sin BOM y CR=0", ok)


def extra(modelo, textos):
    medidas_modelo = modelo["Medidas"]["medidas"]
    faltan_modelo = [m for m in MEDIDAS_ESPERADAS if m not in medidas_modelo]
    control("Extra", "las 17 medidas (16 de B4 + Aporte acumulado) están en el modelo", f"faltan: {faltan_modelo}", "ninguna", not faltan_modelo)
    txt = (DASHBOARD / "MEDIDAS.txt").read_text(encoding="utf-8")
    faltan_txt = [m for m in MEDIDAS_ESPERADAS if f"Nombre: {m}\n" not in txt]
    control("Extra", "las 17 medidas están en MEDIDAS.txt", f"faltan: {faltan_txt}", "ninguna", not faltan_txt)
    col = "nombre_corto" in modelo["dim_rama"]["columnas"] and "Nombre: nombre_corto\n" in txt
    control("Extra", "columna calculada nombre_corto en dim_rama y en MEDIDAS.txt", col, True, col)
    md = (DASHBOARD / "TEXTOS.md").read_text(encoding="utf-8")
    faltan_md = [(c, e) for c, lista in textos.items() for e, parrafo in lista
                 if (parrafo if e in ("Título", "Subtítulo") else parrafo.split(": ", 1)[1]) not in md]
    control("Extra", "los textos aprobados están en TEXTOS.md", f"faltan: {faltan_md}", "ninguno", not faltan_md)
    if MODO_FINAL:
        # Cierre de la fase 4: posiciones y superposiciones del .pbip final las informa J4 (diseño aprobado por Diego).
        no_aplica("Extra", "visuales dentro de 1280 x 720 y sin superposiciones", "lo reemplaza J4")
        return
    problemas = []
    for pagina, visuales in paginas():
        rects = []
        for v in visuales:
            p = v["position"]
            rects.append((v["name"], p["x"], p["y"], p["x"] + p["width"], p["y"] + p["height"]))
        for n, x0, y0, x1, y1 in rects:
            if x0 < 0 or y0 < 0 or x1 > 1280 or y1 > 720:
                problemas.append((pagina["displayName"], n, "fuera de la página"))
        for i in range(len(rects)):
            for j in range(i + 1, len(rects)):
                a, b = rects[i], rects[j]
                if a[1] < b[3] and b[1] < a[3] and a[2] < b[4] and b[2] < a[4]:
                    problemas.append((pagina["displayName"], a[0], b[0], "superposición"))
    control("Extra", "visuales dentro de 1280 x 720 y sin superposiciones", problemas, "ninguno", not problemas)


# ------------------------------------------------------------------ controles de la corrección (N1 a N7)
def _protegida(tabla, columna, eje="anio"):
    return (f"IF ( HASONEVALUE ( {tabla}[codigo_rama] ) && HASONEVALUE ( {tabla}[{eje}] ), "
            f"SUM ( {tabla}[{columna}] ) )")


# Expresiones de la sección 1 del prompt de la corrección (escritas aquí a mano, independientes del generador).
EXPRESIONES_PROTEGIDAS = {
    "Cambio total (pp)": _protegida("vw_descomp_periodos", "delta_part", "periodo"),
    "Efecto volumen (pp)": _protegida("vw_descomp_periodos", "efecto_volumen", "periodo"),
    "Efecto precio (pp)": _protegida("vw_descomp_periodos", "efecto_precio", "periodo"),
    "Cambio anual (pp)": _protegida("vw_descomp_anual", "delta_part"),
    "Volumen anual (pp)": _protegida("vw_descomp_anual", "efecto_volumen"),
    "Precio anual (pp)": _protegida("vw_descomp_anual", "efecto_precio"),
    "Participación corriente (%)": _protegida("vw_participacion", "part_corr"),
    "Participación en volumen (%)": _protegida("vw_participacion", "part_vol"),
    "Índice de precio relativo (2004 = 1)": _protegida("vw_participacion", "precio_rel"),
    "Valor retenido corriente": _protegida("vw_valor_retenido", "vab_vbp_corr"),
    "Valor retenido constante": _protegida("vw_valor_retenido", "vab_vbp_const"),
    "Años con precio dominante": (
        "IF ( HASONEVALUE ( vw_descomp_anual[codigo_rama] ), COUNTROWS ( FILTER ( vw_descomp_anual, "
        "ABS ( vw_descomp_anual[efecto_precio] ) > ABS ( vw_descomp_anual[efecto_volumen] ) ) ) )"
    ),
}
FORMATOS_ESPERADOS = {
    **{m: "+0.00;-0.00;0.00" for m in [
        "Cambio total (pp)", "Efecto volumen (pp)", "Efecto precio (pp)", "Cambio anual (pp)", "Volumen anual (pp)",
        "Precio anual (pp)", "Aporte (pp)", "Suma de aportes 2011-2025 (pp)", "Aporte acumulado (pp)",
        "Crecimiento del año (%)"]},
    **{m: "0.00" for m in [
        "Participación corriente (%)", "Participación en volumen (%)", "Índice de precio relativo (2004 = 1)",
        "Valor retenido corriente", "Valor retenido constante"]},
    "Años con precio dominante": "0",
    "Control de la identidad": "0.0E+00",
}
# SHA-256 de dashboard/TEXTOS.md tal como quedó en la Fase 4a (medido antes de la corrección).
HASH_TEXTOS_4A = "b4bb94e708bee7e3ffe5f3a33f51ffb3e59b35569af58c7903648e2508e04db1"


def sin_espacios(s):
    return re.sub(r"\s+", "", s)


def leer_medidas_tmdl():
    """{nombre: {'expresion': str, 'formato': str}} de dashboard/pbip/.../tables/Medidas.tmdl."""
    medidas, actual = {}, None
    for linea in (MODELO / "definition" / "tables" / "Medidas.tmdl").read_text(encoding="utf-8").splitlines():
        m = re.match(r"^\tmeasure ('(?:[^']|'')+'|\S+) = (.*)$", linea)
        if m:
            actual = desquotar(m.group(1))
            medidas[actual] = {"expresion": m.group(2), "formato": None}
            continue
        m = re.match(r"^\t\tformatString: (.*)$", linea)
        if m and actual:
            medidas[actual]["formato"] = m.group(1).strip()
        if re.match(r"^\tcolumn ", linea):
            actual = None
    return medidas


def n1(medidas):
    malas = []
    for nombre, esperada in EXPRESIONES_PROTEGIDAS.items():
        real = medidas.get(nombre, {}).get("expresion", "")
        if sin_espacios(real) != sin_espacios(esperada) or "HASONEVALUE" not in real:
            malas.append(nombre)
    control("N1", f"medidas protegidas con HASONEVALUE y la columna indicada ({len(EXPRESIONES_PROTEGIDAS)} comprobadas)",
            f"distintas: {malas}", "ninguna", not malas)
    info("N1", "el prompt habla de 13 medidas protegidas, pero la sección 1 define 12 (3 + 3 + 3 + 2 + 1); se comprobaron las 12 de la sección 1")
    # Las cuatro que NO se tocan deben seguir como estaban en la Fase 4a (sin HASONEVALUE).
    sin_cambio = [m for m in ("Aporte (pp)", "Suma de aportes 2011-2025 (pp)", "Crecimiento del año (%)", "Control de la identidad")
                  if "HASONEVALUE" in medidas.get(m, {}).get("expresion", "")]
    control("N1", "medidas que no se protegen (Aporte, Suma de aportes, Crecimiento, Control) sin HASONEVALUE", sin_cambio, "ninguna", not sin_cambio)


def n2(medidas):
    malos = {m: (medidas.get(m, {}).get("formato"), esperado) for m, esperado in FORMATOS_ESPERADOS.items()
             if medidas.get(m, {}).get("formato") != esperado}
    control("N2", f"formato de cada medida según la sección 2 ({len(FORMATOS_ESPERADOS)} medidas)", f"distintos: {malos}", "ninguno", not malos)
    faltan = [m for m in MEDIDAS_ESPERADAS if m not in FORMATOS_ESPERADOS]
    control("N2", "las 17 medidas tienen un formato definido", f"sin formato esperado: {faltan}", "ninguna", not faltan)


def n3():
    esperado = {"Período": "vw_descomp_periodos.periodo", "Rama": "dim_rama.nombre_corto", "Cálculo": "Cálculo.Cálculo"}
    for titulo, campo in esperado.items():
        hallado = None
        for _, visuales in paginas():
            for v in visuales:
                if v["visual"].get("visualType") != "slicer":
                    continue
                t = v["visual"].get("visualContainerObjects", {}).get("title", [{}])[0].get("properties", {}).get("text", {}).get("expr", {}).get("Literal", {}).get("Value")
                if t == f"'{titulo}'":
                    hallado = v
        if hallado is None:
            control("N3", f"selector {titulo}", "no encontrado", "selección única obligatoria", False)
            continue
        props = hallado["visual"]["objects"]["selection"][0]["properties"]
        unica = props.get("singleSelect", {}).get("expr", {}).get("Literal", {}).get("Value")
        estricta = props.get("strictSingleSelect", {}).get("expr", {}).get("Literal", {}).get("Value")
        usa = [f"{e}.{p}" for e, p, _ in campos_de_visual(hallado["visual"]["query"])]
        ok = unica == "true" and estricta == "true" and campo in usa
        control("N3", f"selector {titulo} ({campo})", f"singleSelect={unica}, strictSingleSelect={estricta}, campo={usa}",
                "singleSelect=true, strictSingleSelect=true", ok)


def n4():
    for indice, nombre, clave in [(2, "P3 Año por año", "tabla_periodos"), (4, "P5 Valor retenido", "tabla_2025")]:
        _, visuales = paginas()[indice]
        # Corrección 2 (T2): las tablas pasan de tableEx a pivotTable (formato de P-Inflation); este control ya no es de tableEx.
        tablas = [v for v in visuales if v["visual"].get("visualType") in ("tableEx", "pivotTable")]
        for v in tablas:
            total = v["visual"].get("objects", {}).get("total", [{}])[0].get("properties", {}).get("totals", {}).get("expr", {}).get("Literal", {}).get("Value")
            if MODO_FINAL:
                # Cierre de la fase 4: Desktop quitó la propiedad total.totals; se acepta ausente o "false" (nunca "true"),
                # con subTotals.rowSubtotals en "false". La fila de total se revisa además en las capturas (historial).
                sub = lv(props(v, "subTotals").get("rowSubtotals"))
                control("N4", f"tabla de {nombre} sin totales", f"total.totals={total}, subTotals.rowSubtotals={sub}",
                        "total.totals ausente o false, subTotals.rowSubtotals=false", total in (None, "false") and sub == "false")
                continue
            control("N4", f"tabla de {nombre} sin totales", f"total.totals={total}", "total.totals=false", total == "false")
        control("N4", f"{nombre}: cantidad de tablas", len(tablas), 1, len(tablas) == 1)


def n5():
    lineas = (PROYECTO / ".gitignore").read_text(encoding="utf-8").splitlines()
    requeridas = ["dashboard/pbip/**/.pbi/localSettings.json", "dashboard/pbip/**/.pbi/cache.abf"]
    faltan = [r for r in requeridas if r not in lineas]
    control("N5", ".gitignore con las dos líneas de O1", f"faltan: {faltan}", "ninguna", not faltan)
    ejemplos = ["dashboard/pbip/P-Sectores.Report/.pbi/localSettings.json",
                "dashboard/pbip/P-Sectores.SemanticModel/.pbi/localSettings.json",
                "dashboard/pbip/P-Sectores.SemanticModel/.pbi/cache.abf"]
    for ruta in ejemplos:
        r = subprocess.run(["git", "check-ignore", "-v", ruta], cwd=PROYECTO, capture_output=True, text=True)
        control("N5", f"git check-ignore {ruta}", (r.stdout.strip() or "no ignorado"), "ignorado", r.returncode == 0)
    r = subprocess.run(["git", "check-ignore", "-q", "dashboard/pbip/P-Sectores.Report/definition/report.json"], cwd=PROYECTO)
    control("N5", "un archivo normal del informe (report.json) NO queda ignorado", f"código de salida {r.returncode}", "1 (no ignorado)", r.returncode == 1)


def arbol_hashes():
    salida = {}
    for r in sorted(DASHBOARD.rglob("*")):
        if r.is_file():
            salida[str(r.relative_to(DASHBOARD)).replace("\\", "/")] = hashlib.sha256(r.read_bytes()).hexdigest()
    return salida


def generar_en_temporal(raiz):
    """Copia el generador y los dos prompts que lee a una réplica de la estructura dentro de `raiz` (carpeta temporal fuera
    del repo) y lo ejecuta ahí. El generador calcula sus rutas desde su propia ubicación, así que escribe en
    <raiz>/P-Sectores/dashboard/ y nunca en el dashboard/ del proyecto. Devuelve (código de salida, stderr, carpeta dashboard)."""
    src = raiz / "P-Sectores" / "src"
    prompts = raiz / "RED NEURONAL" / "P-Sectores" / "prompts"
    src.mkdir(parents=True, exist_ok=True)
    prompts.mkdir(parents=True, exist_ok=True)
    shutil.copy2(PROYECTO / "src" / "generar_pbip.py", src / "generar_pbip.py")
    for nombre in ("fase-4a.txt", "fase-4a-correccion2.txt"):
        shutil.copy2(PROMPT.parent / nombre, prompts / nombre)
    r = subprocess.run([sys.executable, "-I", str(src / "generar_pbip.py")], cwd=raiz / "P-Sectores", capture_output=True, text=True)
    return r.returncode, r.stderr, raiz / "P-Sectores" / "dashboard"


def n6():
    """Determinismo del generador: dos corridas en dos carpetas temporales distintas, con hashes de todos los archivos.
    No toca dashboard/ del proyecto (cierre de la fase 4, R1)."""
    arboles = []
    for _ in range(2):
        tmp = Path(tempfile.mkdtemp(prefix="psectores_gen_"))
        try:
            codigo, err, dash = generar_en_temporal(tmp)
            if codigo != 0:
                control("N6", "el generador corre sin error", err[-300:], "exit 0", False)
                return
            arboles.append({str(r.relative_to(dash)).replace("\\", "/"): hashlib.sha256(r.read_bytes()).hexdigest()
                            for r in sorted(dash.rglob("*")) if r.is_file()})
        finally:
            shutil.rmtree(tmp, ignore_errors=True)
    ok = arboles[0] == arboles[1]
    control("N6", f"determinismo (G11/H5): dos corridas del generador en carpetas temporales, hashes de {len(arboles[0])} archivos",
            "idénticos" if ok else "distintos", "idénticos", ok)


def n7():
    h = hashlib.sha256((DASHBOARD / "TEXTOS.md").read_bytes()).hexdigest()
    control("N7", "TEXTOS.md byte a byte igual al de la Fase 4a", h, HASH_TEXTOS_4A, h == HASH_TEXTOS_4A)


# ------------------------------------------------------------------ controles de la corrección 2 (G1 a G12)
PROMPT_GUIA = PROYECTO.parent / "RED NEURONAL" / "P-Sectores" / "prompts" / "fase-4a-correccion2.txt"
FUENTE = "Segoe UI"
TEXTO, GRIS = "#252423", "#605E5C"
TIPOS_ESTANDAR = {
    "barChart", "clusteredBarChart", "columnChart", "clusteredColumnChart", "hundredPercentStackedBarChart",
    "hundredPercentStackedColumnChart", "lineChart", "areaChart", "stackedAreaChart", "lineStackedColumnComboChart",
    "lineClusteredColumnComboChart", "ribbonChart", "waterfallChart", "funnel", "scatterChart", "pieChart",
    "donutChart", "treemap", "map", "filledMap", "shapeMap", "gauge", "card", "multiRowCard", "kpi", "slicer",
    "tableEx", "pivotTable", "textbox", "image", "shape", "actionButton", "pageNavigator", "decompositionTreeVisual",
    "keyDriversVisual", "qnaVisual", "scriptVisual", "pythonVisual", "rdlVisual",
}
CLAVES_PAGINA = ["P1", "P2", "P3", "P4", "P5", "P6"]
FOCOS_COD = [("A02", "Ganadería"), ("C01", "Hidrocarburos"), ("C02", "Minería metalífera")]
GRUPOS_FOCO = ["Ganadería (A02)", "Hidrocarburos (C01)", "Minería metalífera (C02)"]
COLOR_RAMA = {"Ganadería": "#2A78D6", "Hidrocarburos": "#EB6834", "Minería metalífera": "#1BAF7A",
              "Total a precios básicos": "#9A9A96"}
COLOR_GRUPO = {"Ganadería (A02)": "#2A78D6", "Hidrocarburos (C01)": "#EB6834", "Minería metalífera (C02)": "#1BAF7A",
               "Resto de la economía": "#9A9A96"}
VOLUMEN, PRECIO = "#6A4C93", "#D4A017"

# Posiciones de las secciones 1.2 y 1.5 del prompt (x, y, ancho, alto), escritas a mano; clave = la del generador.
LATERALES = {"como_leerlo": (920, 126, 336, 277), "para_tener_en_cuenta": (920, 419, 336, 277)}
POSICIONES = {
    "P1": {
        # Corrección 3 (S4): selector, encabezados, tarjetas y barras con las posiciones nuevas.
        "selector_periodo": (24, 126, 880, 60),
        "encabezado_cambio_total": (24, 194, 280, 20), "encabezado_efecto_volumen": (324, 194, 280, 20),
        "encabezado_efecto_precio": (624, 194, 280, 20),
        **{f"tarjeta_{c}_{j}": (24 + 300 * j, 218 + 88 * i, 280, 80) for i, (c, _) in enumerate(FOCOS_COD) for j in range(3)},
        "barras_apiladas": (24, 490, 880, 206), **LATERALES,
    },
    "P2": {"corriente": (24, 126, 432, 275), "volumen": (472, 126, 432, 275),
           "indice_precio_relativo": (24, 417, 880, 279), **LATERALES},
    "P3": {"selector_rama": (24, 126, 592, 80), "tarjeta_anios_precio": (632, 126, 272, 80),
           "combinado_anual": (24, 222, 880, 250), "tabla_periodos": (24, 488, 880, 208), **LATERALES},
    "P4": {"selector_calculo": (24, 126, 280, 80),
           **{f"tarjeta_suma_{c}": (320 + 200 * i, 126, 184, 80) for i, (c, _) in enumerate(FOCOS_COD)},
           "columnas_aportes": (24, 222, 880, 230), "lineas_acumulado": (24, 468, 880, 228), **LATERALES},
    "P5": {"lineas_valor_retenido": (24, 126, 880, 330), "tabla_2025": (24, 472, 880, 224), **LATERALES},
    "P6": {"texto_metodo": (24, 126, 880, 570), "tarjeta_control": (920, 126, 336, 100)},
}
for _p in POSICIONES.values():
    _p["titulo"], _p["subtitulo"] = (24, 16, 1232, 72), (24, 92, 1232, 22)

# Títulos de la sección 1.6 (literales). Para tarjetas por rama, el título es el nombre de la rama.
TITULOS = {
    "P1": {"selector_periodo": "Período", "barras_apiladas": "Efecto volumen y efecto precio por rama (pp)",
           **{f"tarjeta_{c}_{j}": n for c, n in FOCOS_COD for j in range(3)}},
    "P2": {"corriente": "Participación a precios corrientes (% del VAB)",
           "volumen": "Participación en volumen, precios de 2004 (% del VAB)",
           "indice_precio_relativo": "Índice de precio relativo (2004 = 1)"},
    "P3": {"selector_rama": "Rama", "tarjeta_anios_precio": "Años con precio dominante (de 15)",
           "combinado_anual": "Cambio anual de la participación (pp)",
           "tabla_periodos": "Efectos acumulados por período (pp)"},
    "P4": {"selector_calculo": "Cálculo", **{f"tarjeta_suma_{c}": n for c, n in FOCOS_COD},
           "columnas_aportes": "Aporte al crecimiento real (pp) y crecimiento del año (%)",
           "lineas_acumulado": "Aporte acumulado desde 2011 (pp), solo las tres ramas"},
    "P5": {"lineas_valor_retenido": "Valor agregado / valor de producción, precios corrientes",
           "tabla_2025": "2025: valor retenido por rama"},
    "P6": {"tarjeta_control": "Control de la identidad"},
}
EXPRESION_ACUMULADO = """
VAR anioActual = MAX ( dim_anio[anio] )
RETURN
  IF ( HASONEVALUE ( vw_contrib_grupos[grupo] ),
       CALCULATE ( [Aporte (pp)],
                   FILTER ( ALL ( dim_anio[anio] ),
                            dim_anio[anio] >= 2011 && dim_anio[anio] <= anioActual ) ) )
"""


def nombre_visual(pagina, clave):
    return hashlib.sha1("|".join(("visual", pagina, clave)).encode("utf-8")).hexdigest()[:20]


def lv(nodo):
    """Valor de un literal de PBIR: {'expr': {'Literal': {'Value': v}}} -> v (o None)."""
    if not isinstance(nodo, dict):
        return None
    return nodo.get("expr", {}).get("Literal", {}).get("Value")


def color_de(nodo):
    return lv(((nodo or {}).get("solid") or {}).get("color"))


def props(visual, objeto, indice=0):
    lista = visual["visual"].get("objects", {}).get(objeto, [])
    return lista[indice]["properties"] if len(lista) > indice else {}


def props_cont(visual, objeto):
    lista = visual["visual"].get("visualContainerObjects", {}).get(objeto, [])
    return lista[0]["properties"] if lista else {}


def visuales_por_clave():
    """{pagina: {clave: visual}}, identificando cada visual por el nombre que deriva de su clave."""
    salida = {}
    for clave_p, (_, visuales) in zip(CLAVES_PAGINA, paginas()):
        por_nombre = {v["name"]: v for v in visuales}
        esperados = {nombre_visual(clave_p, k) for k in POSICIONES[clave_p]}
        salida[clave_p] = {k: por_nombre.get(nombre_visual(clave_p, k)) for k in POSICIONES[clave_p]}
        salida[clave_p]["__extra__"] = [n for n in por_nombre if n not in esperados]
    return salida


def g1(vis):
    malos = []
    total = 0
    for clave_p, esperado in POSICIONES.items():
        for k, pos in esperado.items():
            v = vis[clave_p][k]
            total += 1
            if v is None:
                malos.append((clave_p, k, "no existe"))
                continue
            p = v["position"]
            real = (p["x"], p["y"], p["width"], p["height"])
            if real != pos:
                malos.append((clave_p, k, real, pos))
        if vis[clave_p]["__extra__"]:
            malos.append((clave_p, "visuales no previstos", vis[clave_p]["__extra__"]))
    control("G1", f"posición y tamaño exactos de {total} visuales (secciones 1.2 y 1.5), sin visuales de más",
            malos, "ninguna diferencia", not malos)
    fondos = []
    for pagina, _ in paginas():
        bg = pagina.get("objects", {}).get("background", [{}])[0].get("properties", {})
        fondos.append((pagina["displayName"], color_de(bg.get("color")), lv(bg.get("transparency"))))
    ok = all(c == "'#FFFFFF'" and t == "0D" for _, c, t in fondos)
    control("G1", "fondo de página blanco #FFFFFF en las 6 páginas", fondos, "'#FFFFFF' y transparencia 0D", ok)


def corrida(run):
    e = run["textStyle"]
    return (e.get("fontFamily"), e.get("fontSize"), e.get("fontWeight") == "bold", e.get("color"))


def corridas(visual):
    return [r for p in visual["visual"]["objects"]["general"][0]["properties"]["paragraphs"] for r in p["textRuns"]]


def sin_mayusculas(x):
    """G2 en el modo normal: colores comparados sin distinguir mayúsculas (Desktop escribió #605e5c en vez de #605E5C)."""
    if isinstance(x, str) and x.lstrip("'").startswith("#"):
        return x.lower()
    if isinstance(x, (list, tuple)):
        return type(x)(sin_mayusculas(y) for y in x)
    return x


def g2(vis):
    malos = []
    n = 0
    # Modo normal (cierre de la fase 4, retoques de Diego y escritura de Desktop): colores sin distinguir mayúsculas, opciones de
    # los selectores sin tamaño de letra propio (valor por defecto de Desktop) y título de la tarjeta de P6 en 14 pt.
    igual = (lambda a, b: sin_mayusculas(a) == sin_mayusculas(b)) if MODO_FINAL else (lambda a, b: a == b)
    for clave_p in CLAVES_PAGINA:
        d = vis[clave_p]
        esperado_runs = {"titulo": [(FUENTE, "20pt", True, TEXTO)], "subtitulo": [(FUENTE, "11pt", False, GRIS)]}
        for k in ("como_leerlo", "para_tener_en_cuenta"):
            if k in d:
                esperado_runs[k] = [(FUENTE, "10pt", True, TEXTO), (FUENTE, "10pt", False, TEXTO)]
        if clave_p == "P1":
            for k in ("encabezado_cambio_total", "encabezado_efecto_volumen", "encabezado_efecto_precio"):
                esperado_runs[k] = [(FUENTE, "10pt", True, GRIS)]
        for k, esp in esperado_runs.items():
            n += 1
            real = [corrida(r) for r in corridas(d[k])]
            if not igual(real, esp):
                malos.append((clave_p, k, real, esp))
        if clave_p == "P6":
            n += 1
            runs = [r for r in corridas(d["texto_metodo"]) if r["value"]]
            for i, r in enumerate(runs):
                esp = (FUENTE, "11pt", i % 2 == 0, TEXTO)  # encabezado en negrita, texto normal
                if not igual(corrida(r), esp):
                    malos.append((clave_p, "texto_metodo", i, corrida(r), esp))
        for k, v in d.items():
            if k == "__extra__" or v["visual"]["visualType"] == "textbox":
                continue
            tipo = v["visual"]["visualType"]
            tam_titulo = {"card": 10, "slicer": 10}.get(tipo, 11)
            if MODO_FINAL and clave_p == "P6" and k == "tarjeta_control":
                tam_titulo = 14  # título de la tarjeta de P6 en 14 pt (retoque de Diego)
            t = props_cont(v, "title")
            n += 1
            real = (lv(t.get("fontFamily")), lv(t.get("fontSize")), lv(t.get("bold")), color_de(t.get("fontColor")))
            if not igual(real, (f"'{FUENTE}'", f"{tam_titulo}D", "true", f"'{TEXTO}'")):
                malos.append((clave_p, k, "título", real))
            if tipo == "card":
                e = props(v, "labels")
                real = (lv(e.get("fontFamily")), lv(e.get("fontSize")), lv(e.get("bold")), color_de(e.get("color")))
                n += 1
                if not igual(real, (f"'{FUENTE}'", "20D", "true", f"'{TEXTO}'")):
                    malos.append((clave_p, k, "valor de tarjeta", real))
            if tipo in ("lineChart", "barChart", "lineStackedColumnComboChart"):
                for obj in ("categoryAxis", "valueAxis", "legend"):
                    e = props(v, obj)
                    real = (lv(e.get("fontFamily")), lv(e.get("fontSize")), color_de(e.get("labelColor")))
                    n += 1
                    if not igual(real, (f"'{FUENTE}'", "9D", f"'{GRIS}'")):
                        malos.append((clave_p, k, obj, real))
            if tipo == "pivotTable":
                for obj, negrita in (("columnHeaders", "true"), ("rowHeaders", "false"), ("values", "false")):
                    e = props(v, obj)
                    real = (lv(e.get("fontFamily")), lv(e.get("fontSize")), lv(e.get("bold")), color_de(e.get("fontColor")))
                    n += 1
                    if not igual(real, (f"'{FUENTE}'", "10D", negrita, f"'{TEXTO}'")):
                        malos.append((clave_p, k, obj, real))
            if tipo == "slicer":
                e = props(v, "items")
                real = (lv(e.get("fontFamily")), lv(e.get("fontSize")), lv(e.get("bold")), color_de(e.get("fontColor")))
                n += 1
                tam_opciones = None if MODO_FINAL else "10D"  # sin tamaño propio en el .pbip final (valor por defecto de Desktop)
                if not igual(real, (f"'{FUENTE}'", tam_opciones, "false", f"'{TEXTO}'")):
                    malos.append((clave_p, k, "opciones del selector", real))
    control("G2", f"letra (Segoe UI), tamaño, negrita y color según 1.3 ({n} comprobaciones)", malos, "ninguna diferencia", not malos)


def g3(vis):
    malos = []
    n = 0
    for clave_p, mapa in TITULOS.items():
        for k, titulo in mapa.items():
            if MODO_FINAL and (clave_p, k) == ("P6", "tarjeta_control"):
                titulo = "Volumen + precio = cambio total"  # guía 1.6 actualizada en el cierre de la fase 4
            t = props_cont(vis[clave_p][k], "title")
            n += 1
            if lv(t.get("show")) != "true" or lv(t.get("text")) != f"'{titulo}'":
                malos.append((clave_p, k, lv(t.get("text")), titulo))
    control("G3", f"títulos de la sección 1.6 presentes literalmente ({n})", malos, "ninguna diferencia", not malos)
    con_titulo_eje = []
    graficos = 0
    for clave_p in CLAVES_PAGINA:
        for k, v in vis[clave_p].items():
            if k == "__extra__" or v["visual"]["visualType"] not in ("lineChart", "barChart", "lineStackedColumnComboChart"):
                continue
            graficos += 1
            for obj in ("categoryAxis", "valueAxis"):
                e = props(v, obj)
                if lv(e.get("showAxisTitle")) != "false" or "titleText" in e:
                    con_titulo_eje.append((clave_p, k, obj))
    control("G3", f"ejes sin título en los {graficos} gráficos (la unidad va en el título del gráfico)", con_titulo_eje, "ninguno",
            not con_titulo_eje)


def colores_de(visual):
    """{clave: color}: clave = valor de la serie (scopeId) o 'Medidas.X' (metadata)."""
    salida = {}
    for e in visual["visual"].get("objects", {}).get("dataPoint", []):
        sel = e.get("selector", {})
        if "metadata" in sel:
            clave = sel["metadata"]
        else:
            clave = sel["data"][0]["scopeId"]["Comparison"]["Right"]["Literal"]["Value"].strip("'")
        salida[clave] = color_de(e["properties"].get("fill"))
    return salida


def g4(vis):
    ramas3 = {k: f"'{COLOR_RAMA[k]}'" for k in ("Ganadería", "Hidrocarburos", "Minería metalífera")}
    esperado = {
        ("P1", "barras_apiladas"): {"Medidas.Efecto volumen (pp)": f"'{VOLUMEN}'", "Medidas.Efecto precio (pp)": f"'{PRECIO}'"},
        ("P2", "corriente"): ramas3,
        ("P2", "volumen"): ramas3,
        ("P2", "indice_precio_relativo"): ramas3,
        ("P3", "combinado_anual"): {"Medidas.Volumen anual (pp)": f"'{VOLUMEN}'", "Medidas.Precio anual (pp)": f"'{PRECIO}'",
                                    "Medidas.Cambio anual (pp)": f"'{TEXTO}'"},
        ("P4", "columnas_aportes"): {**{k: f"'{c}'" for k, c in COLOR_GRUPO.items()},
                                     "Medidas.Crecimiento del año (%)": f"'{TEXTO}'"},
        ("P4", "lineas_acumulado"): {k: f"'{COLOR_GRUPO[k]}'" for k in GRUPOS_FOCO},
        ("P5", "lineas_valor_retenido"): {k: f"'{c}'" for k, c in COLOR_RAMA.items()},
    }
    malos = []
    for (p, k), esp in esperado.items():
        real = colores_de(vis[p][k])
        if real != esp:
            malos.append((p, k, real, esp))
    control("G4", f"colores fijos por serie en {len(esperado)} gráficos (ramas, volumen, precio, grupos, crecimiento)", malos,
            "ninguna diferencia", not malos)
    ls = vis["P5"]["lineas_valor_retenido"]["visual"]["objects"]["lineStyles"]
    punteadas = [e["selector"]["data"][0]["scopeId"]["Comparison"]["Right"]["Literal"]["Value"] for e in ls[1:]
                 if lv(e["properties"].get("lineStyle")) == "'dotted'"]
    control("G4", "el Total (P5) va en línea punteada y es la única serie punteada", punteadas, ["'Total a precios básicos'"],
            punteadas == ["'Total a precios básicos'"])
    fondos = []
    for clave_p in CLAVES_PAGINA:
        for k, v in vis[clave_p].items():
            if k == "__extra__":
                continue
            tipo = v["visual"]["visualType"]
            if tipo in ("lineChart", "barChart", "lineStackedColumnComboChart", "card", "pivotTable"):
                bg, bd, sh = props_cont(v, "background"), props_cont(v, "border"), props_cont(v, "dropShadow")
                real = (lv(bg.get("show")), color_de(bg.get("color")), lv(bd.get("show")), color_de(bd.get("color")),
                        lv(bd.get("width")), lv(sh.get("show")))
                if real != ("true", "'#FFFFFF'", "true", "'#E1DFDD'", "1D", "false"):
                    fondos.append((clave_p, k, real))
            if tipo == "textbox" and k in ("como_leerlo", "para_tener_en_cuenta", "texto_metodo"):
                bg, bd = props_cont(v, "background"), props_cont(v, "border")
                real = (lv(bg.get("show")), color_de(bg.get("color")), lv(bd.get("show")))
                if real != ("true", "'#F3F2F1'", "false"):
                    fondos.append((clave_p, k, real))
    control("G4", "fondos: gráficos, tablas y tarjetas blancos con borde #E1DFDD de 1 px y sin sombra; cuadros de texto #F3F2F1 sin borde",
            fondos, "ninguna diferencia", not fondos)


def g5(vis):
    malos = []
    n = 0
    for clave_p in CLAVES_PAGINA:
        for k, v in vis[clave_p].items():
            if k == "__extra__":
                continue
            tipo = v["visual"]["visualType"]
            if tipo == "card":
                n += 1
                cat = props(v, "categoryLabels")
                if lv(cat.get("show")) != "false":
                    malos.append((clave_p, k, "categoría de la tarjeta visible", cat))
            if tipo == "slicer":
                n += 1
                enc = props(v, "header")
                ori = lv(props(v, "general").get("orientation"))
                # Modo normal: selectores en vertical (0D), botones de radio (decisión de Diego, cierre de la fase 4).
                ori_esperada = "0D" if MODO_FINAL else "1L"
                if lv(enc.get("show")) != "false" or ori != ori_esperada:
                    malos.append((clave_p, k, "encabezado/orientación", lv(enc.get("show")), ori))
    sentido = "en vertical" if MODO_FINAL else "en horizontal"
    control("G5", f"tarjetas con la categoría apagada y selectores sin encabezado y {sentido} ({n} visuales)", malos,
            "ninguna diferencia", not malos)


def g6(vis):
    tipos = sorted({v["visual"]["visualType"] for _, vs in paginas() for v in vs})
    fuera = [t for t in tipos if t not in TIPOS_ESTANDAR]
    control("G6", "todos los tipos de visual son estándar de Power BI", f"usados: {tipos}; fuera de la lista: {fuera}", "ninguno fuera",
            not fuera)
    tipo_barras = vis["P1"]["barras_apiladas"]["visual"]["visualType"]
    control("G6", "ningún visual de tipo stackedBarChart; P1 usa barChart", tipo_barras, "barChart",
            "stackedBarChart" not in tipos and tipo_barras == "barChart")


def campos_roles(visual):
    """{rol: [(entidad.propiedad, displayName)]} de la consulta de un visual."""
    salida = {}
    for rol, d in visual["visual"]["query"]["queryState"].items():
        salida[rol] = []
        for pr in d["projections"]:
            ent, prop, _ = campos_de_visual(pr["field"])[0]
            salida[rol].append((f"{ent}.{prop}", pr.get("displayName")))
    return salida


def g7(vis):
    esperado = {
        ("P3", "tabla_periodos"): {
            "Rows": [("vw_descomp_periodos.periodo", "Período")],
            "Values": [("Medidas.Cambio total (pp)", "Cambio total"), ("Medidas.Efecto volumen (pp)", "Efecto volumen"),
                       ("Medidas.Efecto precio (pp)", "Efecto precio")]},
        ("P5", "tabla_2025"): {
            "Rows": [("dim_rama.nombre_corto", "Rama")],
            "Values": [("Medidas.Valor retenido corriente", "Corriente"), ("Medidas.Valor retenido constante", "Precios de 2004")]},
    }
    for (p, k), esp in esperado.items():
        v = vis[p][k]
        real = campos_roles(v)
        control("G7", f"{p} {k}: tipo pivotTable y columnas Rows/Values con las medidas y los encabezados indicados",
                f"{v['visual']['visualType']} {real}", f"pivotTable {esp}", v["visual"]["visualType"] == "pivotTable" and real == esp)
    filtros = vis["P5"]["tabla_2025"].get("filterConfig", {}).get("filters", [])
    anios = [x["filter"]["Where"][0]["Condition"]["In"]["Values"] for x in filtros if x["field"]["Column"]["Property"] == "anio"]
    esp_anio = [[[{"Literal": {"Value": "2025L"}}]]]
    control("G7", "P5: tabla filtrada a anio = 2025", anios, esp_anio, anios == esp_anio)
    sin_tot = []
    for p, k in esperado:
        v = vis[p][k]
        real = (lv(props(v, "total").get("totals")), lv(props(v, "subTotals").get("rowSubtotals")))
        # Modo normal: Desktop quitó total.totals; se acepta ausente o "false" (nunca "true"), con subTotals en "false".
        ok = real[0] in (None, "false") and real[1] == "false" if MODO_FINAL else real == ("false", "false")
        if not ok:
            sin_tot.append((p, k, real))
    nombre = ("tablas sin filas de totales (total.totals ausente o false y subTotals en false)" if MODO_FINAL
              else "tablas sin filas de totales (total.totals y subTotals en false)")
    control("G7", nombre, sin_tot, "ninguna", not sin_tot)


def g8(vis):
    e = props(vis["P3"]["combinado_anual"], "lineStyles")
    real = (lv(e.get("strokeWidth")), lv(e.get("showMarker")), lv(e.get("markerSize")), color_de(e.get("markerColor")),
            lv(e.get("lineChartType")))
    esp = ("0D", "true", "6D", f"'{TEXTO}'", "'linear'")
    control("G8", "T3: P3 cambio anual solo con puntos (sin línea, marcadores de 6 px #252423)", real, esp, real == esp)
    for p, k, valor in (("P2", "indice_precio_relativo", "1D"), ("P4", "lineas_acumulado", "0D")):
        r = vis[p][k]["visual"]["objects"].get("y1AxisReferenceLine", [{}])[0].get("properties", {})
        real = (lv(r.get("show")), lv(r.get("value")), color_de(r.get("lineColor")), lv(r.get("style")))
        esp = ("true", valor, f"'{GRIS}'", "'dotted'")
        control("G8", f"T4: {p} {k}: línea constante en {valor[:-1]} (gris #605E5C, punteada)", real, esp, real == esp)
    malos = []
    for p, k in (("P2", "corriente"), ("P2", "volumen"), ("P2", "indice_precio_relativo"), ("P4", "columnas_aportes"),
                 ("P4", "lineas_acumulado"), ("P5", "lineas_valor_retenido")):
        e = props(vis[p][k], "lineStyles")
        real = (lv(e.get("lineChartType")), lv(e.get("strokeWidth")))
        if real != ("'linear'", "2D"):
            malos.append((p, k, real))
    control("G8", "T5: lineChartType 'linear' y 2 px en las líneas de P2, P4 (dos gráficos) y P5", malos, "ninguna diferencia", not malos)
    c = colores_de(vis["P5"]["lineas_valor_retenido"]).get("Total a precios básicos")
    control("G8", "T6: P5 Total a precios básicos en gris #9A9A96 (el punteado, en G4)", c, "'#9A9A96'", c == "'#9A9A96'")
    malos = []
    for p, k, eje in (("P2", "corriente", "Scalar"), ("P2", "volumen", "Scalar"), ("P2", "indice_precio_relativo", "Scalar"),
                      ("P4", "lineas_acumulado", "Scalar"), ("P5", "lineas_valor_retenido", "Scalar"),
                      ("P3", "combinado_anual", "Categorical"), ("P4", "columnas_aportes", "Categorical"),
                      ("P1", "barras_apiladas", "Categorical")):
        real = lv(props(vis[p][k], "categoryAxis").get("axisType"))
        if real != f"'{eje}'":
            malos.append((p, k, real, eje))
    control("G8", "eje de años continuo en las líneas y categórico en columnas y barras", malos, "ninguna diferencia", not malos)
    malos = []
    for p, k in (("P4", "columnas_aportes"), ("P4", "lineas_acumulado")):
        cat = campos_roles(vis[p][k])["Category"]
        if [c[0] for c in cat] != ["dim_anio.anio"]:
            malos.append((p, k, cat))
    control("G8", "P4: el eje de años de los dos gráficos usa dim_anio[anio]", malos, "ninguno", not malos)
    f = vis["P4"]["lineas_acumulado"]["filterConfig"]["filters"][0]["filter"]["Where"][0]["Condition"]["In"]["Values"]
    grupos = [x[0]["Literal"]["Value"] for x in f]
    esp = [f"'{g}'" for g in GRUPOS_FOCO]
    control("G8", "P4 acumulado: filtro de visual con los tres grupos de ramas (sin el resto)", grupos, esp, grupos == esp)
    medidas = [c[0] for c in campos_roles(vis["P4"]["lineas_acumulado"])["Y"]]
    control("G8", "P4 acumulado: la serie es la medida Aporte acumulado (pp), que depende de [Aporte (pp)] y del selector Cálculo",
            medidas, ["Medidas.Aporte acumulado (pp)"], medidas == ["Medidas.Aporte acumulado (pp)"])


def g9(medidas):
    m = medidas.get("Aporte acumulado (pp)", {})
    real = sin_espacios(m.get("expresion", ""))
    esp = sin_espacios(EXPRESION_ACUMULADO)
    control("G9", "medida Aporte acumulado (pp) con la expresión de la sección 3 (sin espacios)", real, esp, real == esp)
    control("G9", "formato de Aporte acumulado (pp)", m.get("formato"), "+0.00;-0.00;0.00", m.get("formato") == "+0.00;-0.00;0.00")
    txt = (DASHBOARD / "MEDIDAS.txt").read_text(encoding="utf-8")
    esta = "Nombre: Aporte acumulado (pp)\n" in txt
    control("G9", "Aporte acumulado (pp) en MEDIDAS.txt", esta, True, esta)


# Corrección 3: cambios de la guía (S4 y S5), escritos a mano aquí (independientes del generador).
CAMBIOS_GUIA = {
    "    Selector Período ......................... 24, 126, 880, 40": "    Selector Período ......................... 24, 126, 880, 60",
    '    Encabezados de columna (3 cuadros de texto, 20 de alto, y = 178): "Cambio total" (x 24),':
        '    Encabezados de columna (3 cuadros de texto, 20 de alto, y = 194): "Cambio total" (x 24),',
    "    Tarjetas 3 x 3, ancho 280, alto 76, x = 24 / 324 / 624, y = 202 / 290 / 378":
        "    Tarjetas 3 x 3, ancho 280, alto 80, x = 24 / 324 / 624, y = 218 / 306 / 394",
    "    Barras horizontales apiladas ............. 24, 470, 880, 226": "    Barras horizontales apiladas ............. 24, 490, 880, 206",
    "    Selector Rama ............................ 24, 126, 592, 70": "    Selector Rama ............................ 24, 126, 592, 80",
    "    Tarjeta Años con precio dominante ........ 632, 126, 272, 70": "    Tarjeta Años con precio dominante ........ 632, 126, 272, 80",
    "    Gráfico combinado ........................ 24, 212, 880, 290": "    Gráfico combinado ........................ 24, 222, 880, 250",
    "    Tabla de períodos ........................ 24, 518, 880, 178": "    Tabla de períodos ........................ 24, 488, 880, 208",
    "    Selector Cálculo ......................... 24, 126, 280, 70": "    Selector Cálculo ......................... 24, 126, 280, 80",
    "    Tarjetas (3), ancho 184, alto 70 ......... x = 320 / 520 / 720, y = 126":
        "    Tarjetas (3), ancho 184, alto 80 ......... x = 320 / 520 / 720, y = 126",
    "    Gráfico combinado (barras + línea) ....... 24, 212, 880, 300": "    Gráfico combinado (barras + línea) ....... 24, 222, 880, 230",
    "    Líneas de aporte acumulado (NUEVO) ....... 24, 528, 880, 168": "    Líneas de aporte acumulado (NUEVO) ....... 24, 468, 880, 228",
}
REGLA_ANTERIOR = "  - Sin barras de desplazamiento visibles en títulos ni cuadros."
REGLA_NUEVA = "  - Sin subtítulo automático en gráficos ni tablas; eje de años de 2010 (o 2011) a 2025."
PIE_GUIA = "Ajustes del 2026-11-24 tras la revisión en Power BI Desktop (corrección 3)."


# G10/H4 en el modo normal (cierre de la fase 4): la guía describe el tablero final, no el generado. Etiquetas de la sección 1.5
# de GUIA_DISENO.md (una línea por visual) y la clave del visual al que corresponden.
ETIQUETAS_GUIA = {
    "P1": {"Título de página": "titulo", "Subtítulo": "subtitulo", "Selector Período": "selector_periodo",
           'Encabezado "Cambio total"': "encabezado_cambio_total", 'Encabezado "Efecto volumen"': "encabezado_efecto_volumen",
           'Encabezado "Efecto precio"': "encabezado_efecto_precio",
           **{f"Tarjeta {n}, {col}": f"tarjeta_{c}_{j}" for c, n in FOCOS_COD
              for j, col in enumerate(("cambio total", "efecto volumen", "efecto precio"))},
           "Barras horizontales apiladas": "barras_apiladas",
           '"Cómo leerlo"': "como_leerlo", '"Para tener en cuenta"': "para_tener_en_cuenta"},
    "P2": {"Título de página": "titulo", "Subtítulo": "subtitulo", "Líneas, participación corriente": "corriente",
           "Líneas, participación en volumen": "volumen", "Líneas, índice de precio relativo": "indice_precio_relativo",
           '"Cómo leerlo"': "como_leerlo", '"Para tener en cuenta"': "para_tener_en_cuenta"},
    "P3": {"Título de página": "titulo", "Subtítulo": "subtitulo", "Gráfico combinado": "combinado_anual",
           "Tabla de períodos": "tabla_periodos", "Selector Rama": "selector_rama",
           "Tarjeta Años con precio dominante": "tarjeta_anios_precio",
           '"Cómo leerlo"': "como_leerlo", '"Para tener en cuenta"': "para_tener_en_cuenta"},
    "P4": {"Título de página": "titulo", "Subtítulo": "subtitulo", "Gráfico combinado (barras + línea)": "columnas_aportes",
           "Líneas de aporte acumulado": "lineas_acumulado", "Selector Cálculo": "selector_calculo",
           **{f"Tarjeta {n}": f"tarjeta_suma_{c}" for c, n in FOCOS_COD},
           '"Cómo leerlo"': "como_leerlo", '"Para tener en cuenta"': "para_tener_en_cuenta"},
    "P5": {"Título de página": "titulo", "Subtítulo": "subtitulo", "Líneas": "lineas_valor_retenido", "Tabla 2025": "tabla_2025",
           '"Cómo leerlo"': "como_leerlo", '"Para tener en cuenta"': "para_tener_en_cuenta"},
    "P6": {"Título de página": "titulo", "Subtítulo": "subtitulo", "Cuadro de texto principal": "texto_metodo",
           "Tarjeta de control": "tarjeta_control"},
}
# Intento 5: reemplaza a "no se superponen con el subtítulo", que el .pbip contradice por menos de 1 px.
REGLA_TITULO = "  - Los cuadros de título no tapan el texto del subtítulo."
REGLA_SUPERPOSICIONES = "  - Superposiciones restantes aceptadas: ver RETOQUES_MANUALES.md."
PIE_CIERRE = ("Posiciones finales tomadas del .pbip guardado por Diego (cierre de la fase 4, 2026-11-28 21:22). "
              "Ver dashboard/RETOQUES_MANUALES.md.")


def seccion(guia, inicio, fin):
    a = next((i for i, l in enumerate(guia) if l.startswith(inicio)), None)
    b = next((i for i, l in enumerate(guia) if l.startswith(fin)), None)
    return guia[a + 1:b] if a is not None and b is not None else []


def paginas_sin_encabezado_compacto(vis):
    """Páginas en las que el subtítulo empieza más abajo de donde termina el cuadro del título (px redondeados)."""
    salida = []
    for clave_p in CLAVES_PAGINA:
        t, s = vis[clave_p]["titulo"]["position"], vis[clave_p]["subtitulo"]["position"]
        if round(s["y"]) > round(t["y"] + t["height"]):
            salida.append(clave_p)
    return salida


def regla_encabezado(sin_compacto):
    salvo = f" salvo {' y '.join(sin_compacto)}" if sin_compacto else ""
    return f"  - Encabezado compacto en todas las páginas{salvo}: título y subtítulo juntos, sin espacio intermedio."


def g10_final(vis):
    ruta = DASHBOARD / "GUIA_DISENO.md"
    guia = ruta.read_text(encoding="utf-8").splitlines()
    # 1.5: una línea por visual, con la posición del .pbip final redondeada a px enteros.
    listadas, malas, pagina = {}, [], None
    for linea in seccion(guia, "1.5 ", "1.6 "):
        m = re.match(r"^  (P[1-6]) ", linea)
        if m:
            pagina = m.group(1)
            continue
        m = re.match(r"^    (\S.*?) \.{2,} (\d+), (\d+), (\d+), (\d+)\b", linea)
        if m and pagina:
            listadas.setdefault(pagina, {})[m.group(1)] = tuple(int(x) for x in m.group(2, 3, 4, 5))
    n = 0
    for clave_p, etiquetas in ETIQUETAS_GUIA.items():
        for etiqueta, k in etiquetas.items():
            n += 1
            q = vis[clave_p][k]["position"]
            real = tuple(round(q[c]) for c in ("x", "y", "width", "height"))
            if listadas.get(clave_p, {}).get(etiqueta) != real:
                malas.append((clave_p, etiqueta, listadas.get(clave_p, {}).get(etiqueta), real))
        sobran = sorted(set(listadas.get(clave_p, {})) - set(etiquetas))
        if sobran:
            malas.append((clave_p, "líneas sin visual", sobran))
    sin_listar = [(p, x) for p in CLAVES_PAGINA for x in vis[p]["__extra__"]]
    control("G10/H4", f"GUIA_DISENO.md 1.5: posiciones del .pbip final redondeadas a px enteros, una línea por visual ({n} visuales)",
            f"diferencias: {malas}; visuales sin clave: {sin_listar}", "ninguna", not malas and not sin_listar)
    # 1.4: reglas de la sección 3 del prompt de corrección del cierre.
    reglas = seccion(guia, "1.4 ", "1.5 ")
    sin_compacto = paginas_sin_encabezado_compacto(vis)
    a, b, c = datos_j4()
    requeridas = [regla_encabezado(sin_compacto), REGLA_TITULO] + ([REGLA_SUPERPOSICIONES] if b or c else [])
    faltan = [r.strip() for r in requeridas if r not in reglas]
    sobra = [REGLA_SUPERPOSICIONES.strip()] if REGLA_SUPERPOSICIONES in reglas and not (b or c) else []
    horizontal = [l.strip() for l in reglas if "opciones en horizontal" in l]
    control("G10/H4", "GUIA_DISENO.md 1.4: reglas del cierre (encabezado según el .pbip final, títulos, superposiciones según J4) "
            "y sin «opciones en horizontal»", f"faltan: {faltan}; sobran: {sobra}; con «opciones en horizontal»: {horizontal}",
            "ninguna", not faltan and not sobra and not horizontal)
    pie = [l for l in guia if l.strip()][-1] == PIE_CIERRE
    control("G10/H4", "GUIA_DISENO.md termina con el pie del cierre (fecha del guardado final de Diego)", pie, True, pie)
    h = hashlib.sha256((DASHBOARD / "TEXTOS.md").read_bytes()).hexdigest()
    control("G10/H4", "TEXTOS.md byte a byte igual al de la Fase 4a", h, HASH_TEXTOS_4A, h == HASH_TEXTOS_4A)


def g10():
    """GUIA_DISENO.md = sección 1 de la corrección 2 + los cambios de S4 y S5 de la corrección 3 (H4)."""
    lineas = PROMPT_GUIA.read_text(encoding="utf-8").splitlines()
    ini = next(i for i, l in enumerate(lineas) if l.startswith("1. GUÍA DE DISEÑO"))
    fin = next(i for i, l in enumerate(lineas) if l.startswith("2. ARREGLOS TÉCNICOS")) - 1
    original = [l for l in lineas[ini:fin] if l.strip()]
    esperado = []
    for l in original:
        esperado.append(CAMBIOS_GUIA.get(l, l))
        if l == REGLA_ANTERIOR:
            esperado.append(REGLA_NUEVA)
    ruta = DASHBOARD / "GUIA_DISENO.md"
    existe = ruta.is_file()
    guia = ruta.read_text(encoding="utf-8").splitlines() if existe else []
    if "```text" in guia and "```" in guia[guia.index("```text") + 1:]:
        a = guia.index("```text") + 1
        bloque = [l for l in guia[a:a + guia[a:].index("```")] if l.strip()]
    else:
        bloque = []
    cambiadas_ok = sum(1 for n in CAMBIOS_GUIA.values() if n in bloque)
    viejas_fuera = [v for v in CAMBIOS_GUIA if v in bloque]
    control("G10/H4", f"GUIA_DISENO.md: sección 1 completa ({len(original)} líneas no vacías) con las {len(CAMBIOS_GUIA)} posiciones de S4 y la regla nueva de 1.4, en orden",
            f"existe={existe}, bloque_igual={bloque == esperado}, posiciones_nuevas={cambiadas_ok}, posiciones_viejas_que_quedan={len(viejas_fuera)}",
            f"existe=True, bloque_igual=True, posiciones_nuevas={len(CAMBIOS_GUIA)}, posiciones_viejas_que_quedan=0",
            existe and bloque == esperado and cambiadas_ok == len(CAMBIOS_GUIA) and not viejas_fuera)
    pie = bool(guia) and [l for l in guia if l.strip()][-1] == PIE_GUIA
    control("G10/H4", "GUIA_DISENO.md termina con el pie de la corrección 3", pie, True, pie)
    h = hashlib.sha256((DASHBOARD / "TEXTOS.md").read_bytes()).hexdigest()
    control("G10/H4", "TEXTOS.md byte a byte igual al de la Fase 4a", h, HASH_TEXTOS_4A, h == HASH_TEXTOS_4A)


# ------------------------------------------------------------------ controles de la corrección 3 (H1 a H5)
def h1(vis):
    """Ningún gráfico ni tabla con subtítulo visible."""
    tipos = ("lineChart", "barChart", "lineStackedColumnComboChart", "pivotTable")
    n, malos = 0, []
    for clave_p in CLAVES_PAGINA:
        for k, v in vis[clave_p].items():
            if k == "__extra__" or v["visual"]["visualType"] not in tipos:
                continue
            n += 1
            sub = props_cont(v, "subTitle")
            if lv(sub.get("show")) != "false":
                malos.append((clave_p, k, sub))
    control("H1", f"subtítulo automático apagado (subTitle.show = false) en los {n} gráficos y tablas", malos, "ninguno visible", not malos and n == 10)


def h2(vis):
    """Rango del eje de años de los 5 gráficos de líneas con eje continuo."""
    esperado = {("P2", "corriente"): (2010, 2025), ("P2", "volumen"): (2010, 2025), ("P2", "indice_precio_relativo"): (2010, 2025),
                ("P5", "lineas_valor_retenido"): (2010, 2025), ("P4", "lineas_acumulado"): (2011, 2025)}
    malos = []
    for (p, k), (ini, fin) in esperado.items():
        e = props(vis[p][k], "categoryAxis")
        real = (lv(e.get("axisType")), lv(e.get("start")), lv(e.get("end")))
        if real != ("'Scalar'", f"{ini}D", f"{fin}D"):
            malos.append((p, k, real, (ini, fin)))
    control("H2", "eje de años continuo con inicio 2010 (2011 en el acumulado de P4) y fin 2025 en los 5 gráficos de líneas",
            malos, "ninguna diferencia", not malos)
    e = props(vis["P4"]["lineas_acumulado"], "categoryAxis")
    real = (lv(e.get("show")), lv(e.get("fontSize")), color_de(e.get("labelColor")))
    control("H2/S3", "P4 acumulado: etiquetas de años visibles en el eje (categoryAxis.show = true, 9 pt, #605E5C)", real,
            ("true", "9D", f"'{GRIS}'"), real == ("true", "9D", f"'{GRIS}'"))


# Posiciones de S4 (x, y, ancho, alto), escritas de nuevo a mano a partir de la sección 1 del prompt de la corrección 3.
S4 = {
    "P1": {"selector_periodo": (24, 126, 880, 60), "encabezado_cambio_total": (24, 194, 280, 20),
           "encabezado_efecto_volumen": (324, 194, 280, 20), "encabezado_efecto_precio": (624, 194, 280, 20),
           "tarjeta_A02_0": (24, 218, 280, 80), "tarjeta_A02_1": (324, 218, 280, 80), "tarjeta_A02_2": (624, 218, 280, 80),
           "tarjeta_C01_0": (24, 306, 280, 80), "tarjeta_C01_1": (324, 306, 280, 80), "tarjeta_C01_2": (624, 306, 280, 80),
           "tarjeta_C02_0": (24, 394, 280, 80), "tarjeta_C02_1": (324, 394, 280, 80), "tarjeta_C02_2": (624, 394, 280, 80),
           "barras_apiladas": (24, 490, 880, 206)},
    "P3": {"selector_rama": (24, 126, 592, 80), "tarjeta_anios_precio": (632, 126, 272, 80),
           "combinado_anual": (24, 222, 880, 250), "tabla_periodos": (24, 488, 880, 208)},
    "P4": {"selector_calculo": (24, 126, 280, 80), "tarjeta_suma_A02": (320, 126, 184, 80),
           "tarjeta_suma_C01": (520, 126, 184, 80), "tarjeta_suma_C02": (720, 126, 184, 80),
           "columnas_aportes": (24, 222, 880, 230), "lineas_acumulado": (24, 468, 880, 228)},
}


def h3(vis):
    malos, n = [], 0
    for p, mapa in S4.items():
        for k, pos in mapa.items():
            v = vis[p][k]
            n += 1
            q = v["position"]
            real = (q["x"], q["y"], q["width"], q["height"])
            if real != pos:
                malos.append((p, k, real, pos))
    control("H3", f"posiciones de S4 exactas ({n} visuales)", malos, "ninguna diferencia", not malos)
    # (que ningún visual quede fuera de 1280 x 720 ni superpuesto lo comprueba el control "Extra" de arriba, sobre todos los visuales)


# ------------------------------------------------------------------ cierre de la fase 4 (J1 a J8, sobre el .pbip final)
TIPOS_GRAFICO_TABLA = ("lineChart", "barChart", "lineStackedColumnComboChart", "pivotTable", "tableEx")
LIMITE_BYTES = 50 * 1024 * 1024
NUEVOS = ["dashboard/RETOQUES_MANUALES.md", "dashboard/MEDIDAS.txt", "dashboard/GUIA_DISENO.md", "src/exportar_capturas.py",
          "src/verificar_pbip.py"]


def no_aplica(codigo, nombre, razon):
    resultados.append((codigo, nombre, "NO APLICA AL .pbip FINAL"))
    print(f"[NO APLICA AL .pbip FINAL] {codigo} | {nombre} | {razon}")


def normalizar(s):
    return s.replace("\r\n", "\n").replace("\r", "\n")


def leer_textos_md():
    """{'P1': [parrafo, ...]} de dashboard/TEXTOS.md: Título y Subtítulo tal cual; el resto como 'Etiqueta: texto'."""
    textos, pagina = {}, None
    for linea in normalizar((DASHBOARD / "TEXTOS.md").read_text(encoding="utf-8")).split("\n"):
        m = re.match(r"^## (P[1-6])\. ", linea)
        if m:
            pagina = m.group(1)
            textos[pagina] = []
            continue
        m = re.match(r"^\*\*([^*]+):\*\* (.*)$", linea)
        if pagina and m:
            etiqueta, valor = m.group(1), m.group(2)
            textos[pagina].append(valor if etiqueta in ("Título", "Subtítulo") else f"{etiqueta}: {valor}")
    return textos


def j1():
    aprobados = leer_textos_md()
    faltan, sobran, n_cuadros = [], [], 0
    for (pagina, visuales), clave in zip(paginas(), CLAVES_PAGINA):
        parrafos = []
        for v in visuales:
            if v["visual"].get("visualType") == "textbox":
                n_cuadros += 1
                parrafos += [normalizar(p) for p in parrafos_textbox(v) if p.strip()]
        for t in aprobados.get(clave, []):
            if t not in parrafos:
                faltan.append((clave, t[:50]))
        permitidos = set(aprobados.get(clave, [])) | TEXTOS_GUIA.get(clave, set())
        sobran += [(clave, p[:50]) for p in parrafos if p not in permitidos]
    total = sum(len(x) for x in aprobados.values())
    control("J1", f"los {total} textos de TEXTOS.md están literales (carácter a carácter) en los {n_cuadros} cuadros de texto",
            f"faltan: {faltan}", "ninguno", not faltan)
    control("J1", "cuadros de texto sin párrafos fuera de TEXTOS.md (salvo los 3 encabezados de columna de P1 de la guía 1.5)",
            f"sobran: {sobran}", "ninguno", not sobran)


def literales_dax(expresion):
    return re.findall(r'"([^"]*)"', expresion)


def j2(medidas):
    hallados, n = [], 0
    visibles = []
    for (pagina, visuales), clave in zip(paginas(), CLAVES_PAGINA):
        for v in visuales:
            visibles += [(clave, t) for t in parrafos_textbox(v) + literales_texto(v)]
    # Textos que muestran las medidas de texto (tarjeta de P6).
    for nombre in ("Control (texto)", "Control (detalle)"):
        visibles += [("P6", t) for t in literales_dax(medidas.get(nombre, {}).get("expresion", ""))]
    for clave, t in visibles:
        n += 1
        for palabra in PALABRAS_PROHIBIDAS:
            if re.search(rf"\b{re.escape(palabra)}\b", t, flags=re.IGNORECASE):
                hallados.append((clave, palabra, t[:60]))
    control("J2", f"palabras prohibidas en {n} textos visibles (cuadros, títulos, subtítulos, encabezados, tarjeta de P6)", hallados,
            "ninguna", not hallados)


def leer_medidas_todas():
    """{nombre: {'tabla', 'expresion', 'formato'}} de todas las tablas del TMDL (Medidas y Cálculo)."""
    medidas = {}
    for ruta in sorted((MODELO / "definition" / "tables").glob("*.tmdl")):
        tabla, actual = None, None
        for linea in normalizar(ruta.read_text(encoding="utf-8")).split("\n"):
            m = re.match(r"^table (.+)$", linea)
            if m:
                tabla = desquotar(m.group(1))
                continue
            m = re.match(r"^\tmeasure ('(?:[^']|'')+'|\S+) = (.*)$", linea)
            if m:
                actual = desquotar(m.group(1))
                medidas[actual] = {"tabla": tabla, "expresion": m.group(2), "formato": None}
                continue
            m = re.match(r"^\t\tformatString: (.*)$", linea)
            if m and actual:
                medidas[actual]["formato"] = m.group(1).strip()
            if re.match(r"^\t(column|partition|measure) ", linea) and not linea.startswith("\tmeasure"):
                actual = None
    return medidas


def leer_medidas_txt():
    """{nombre: {'tabla', 'expresion', 'formato'}} de las medidas de MEDIDAS.txt (la columna calculada queda afuera)."""
    texto = normalizar((DASHBOARD / "MEDIDAS.txt").read_text(encoding="utf-8"))
    texto = texto[texto.index("\nMEDIDAS (tabla Medidas"):]
    medidas = {}
    for bloque in re.split(r"\n(?=Nombre: )", texto):
        m = re.search(r"^Nombre: (.+)$", bloque, flags=re.MULTILINE)
        if not m:
            continue
        tabla = re.search(r"^Tabla: (.+)$", bloque, flags=re.MULTILINE).group(1)
        expr = re.search(r"^Expresión DAX: (.+)$", bloque, flags=re.MULTILINE).group(1)
        fmt = re.search(r"\(formatString (.+)\)\s*$", re.search(r"^Formato: (.+)$", bloque, flags=re.MULTILINE).group(1))
        medidas[m.group(1)] = {"tabla": tabla, "expresion": expr, "formato": fmt.group(1) if fmt else None}
    return medidas


def j3(medidas_tmdl):
    txt = leer_medidas_txt()
    control("J3", "cantidad de medidas: TMDL (todas las tablas) y MEDIDAS.txt", f"TMDL={len(medidas_tmdl)}, MEDIDAS.txt={len(txt)}",
            "iguales (19)", len(medidas_tmdl) == len(txt) == 19)
    nombres = (sorted(set(medidas_tmdl) - set(txt)), sorted(set(txt) - set(medidas_tmdl)))
    control("J3", "mismos nombres en el TMDL y en MEDIDAS.txt", f"solo TMDL: {nombres[0]}; solo MEDIDAS.txt: {nombres[1]}", "ninguno",
            not nombres[0] and not nombres[1])
    distintas = []
    for nombre in sorted(set(medidas_tmdl) & set(txt)):
        a, b = medidas_tmdl[nombre], txt[nombre]
        for campo in ("tabla", "expresion", "formato"):
            if a[campo] != b[campo]:
                distintas.append((nombre, campo, a[campo], b[campo]))
    control("J3", "tabla, DAX (literal, sin normalizar espacios) y formatString idénticos en el TMDL y en MEDIDAS.txt", distintas,
            "ninguna diferencia", not distintas)
    malas = [n for n, esperada in EXPRESIONES_PROTEGIDAS.items()
             if "HASONEVALUE" not in medidas_tmdl.get(n, {}).get("expresion", "")
             or sin_espacios(medidas_tmdl.get(n, {}).get("expresion", "")) != sin_espacios(esperada)]
    control("J3", f"las {len(EXPRESIONES_PROTEGIDAS)} medidas protegidas siguen con HASONEVALUE y la expresión de la corrección",
            f"distintas: {malas}", "ninguna", not malas)
    signo = [n for n, f in FORMATOS_ESPERADOS.items() if f == "+0.00;-0.00;0.00" and medidas_tmdl.get(n, {}).get("formato") != f]
    control("J3", 'formato "+0.00;-0.00;0.00" en las 10 medidas que lo llevan', f"distintas: {signo}", "ninguna", not signo)


def rectangulos(lista_paginas):
    salida = []
    for pagina, visuales in lista_paginas:
        rects = []
        for v in visuales:
            p = v["position"]
            rects.append((v["name"], p["x"], p["y"], p["x"] + p["width"], p["y"] + p["height"]))
        salida.append((pagina["displayName"], rects))
    return salida


def superposiciones(rects):
    pares = set()
    for i in range(len(rects)):
        for j in range(i + 1, len(rects)):
            a, b = rects[i], rects[j]
            if a[1] < b[3] and b[1] < a[3] and a[2] < b[4] and b[2] < a[4]:
                pares.add(tuple(sorted((a[0], b[0]))))
    return pares


def describir_visual(clave_p, v):
    """(página, id, tipo, título o primer texto, coordenadas x0, y0, x1, y1 sin redondear a enteros)."""
    tipo = v["visual"].get("visualType")
    titulo = lv(props_cont(v, "title").get("text"))
    texto = titulo.strip("'") if titulo else next((p for p in parrafos_textbox(v) if p.strip()), "")[:45]
    p = v["position"]
    coords = (round(p["x"], 2), round(p["y"], 2), round(p["x"] + p["width"], 2), round(p["y"] + p["height"], 2))
    return (clave_p, v["name"], tipo, texto, coords)


def datos_j4():
    """J4 sobre el .pbip final (cierre de la fase 4, decisión D2; ya no compara contra el generador):
    (a) cuadro de título de página superpuesto con el subtítulo o con otro visual; (b) otras superposiciones;
    (c) visuales fuera de 1280 x 720 (posiciones sin redondear)."""
    a, b, c = [], [], []
    for clave_p, (pagina, visuales) in zip(CLAVES_PAGINA, paginas()):
        por_nombre = {v["name"]: v for v in visuales}
        titulo = nombre_visual(clave_p, "titulo")
        rects = rectangulos([(pagina, visuales)])[0][1]
        for n, x0, y0, x1, y1 in rects:
            if x0 < 0 or y0 < 0 or x1 > 1280 or y1 > 720:
                c.append(describir_visual(clave_p, por_nombre[n]))
        for par in sorted(superposiciones(rects)):
            caso = (describir_visual(clave_p, por_nombre[par[0]]), describir_visual(clave_p, por_nombre[par[1]]))
            (a if titulo in par else b).append(caso)
    return a, b, c


def j4():
    a, b, c = datos_j4()
    for linea, nombre, casos in (
            ("(a)", "cuadro de título de página superpuesto con el subtítulo o con otro visual", a),
            ("(b)", "otras superposiciones entre visuales", b),
            ("(c)", "visuales fuera de 1280 x 720 (posiciones sin redondear; x0, y0, x1, y1)", c)):
        if casos:
            aceptado("J4", f"{linea} {nombre}", f"{len(casos)}: {casos}")
        else:
            control("J4", f"{linea} {nombre}", "ninguno", "ninguno", True)


def j5():
    malos, n = [], 0
    for (pagina, visuales), clave in zip(paginas(), CLAVES_PAGINA):
        for v in visuales:
            tipo = v["visual"].get("visualType")
            if tipo == "textbox":
                continue
            n += 1
            sub = props_cont(v, "subTitle")
            texto = (sub.get("text") or {}).get("expr", {})
            if tipo in TIPOS_GRAFICO_TABLA:
                if lv(sub.get("show")) != "false":
                    malos.append((clave, v["name"], tipo, "subTitle.show", lv(sub.get("show"))))
                continue
            es_control = clave == "P6" and tipo == "card" and texto.get("Measure", {}).get("Property") == "Control (detalle)"
            if es_control:
                continue
            if lv(sub.get("show")) == "true" or texto:
                malos.append((clave, v["name"], tipo, "subtítulo", sub))
    control("J5", f"sin subtítulos automáticos en {n} visuales (gráficos y tablas con subTitle.show = false; el único subtítulo es la "
            "medida Control (detalle) de la tarjeta de P6)", malos, "ninguno", not malos)


def archivos_pbix_extraidos(destino):
    with zipfile.ZipFile(DASHBOARD / "P-Sectores.pbix") as z:
        z.extractall(destino)
    return [r for r in sorted(destino.rglob("*")) if r.is_file()]


def contiene(datos, texto):
    return texto.encode("utf-8") in datos or texto.encode("utf-16-le") in datos


def j6():
    clave = leer_contrasena()
    grupos = {
        ".pbip (dashboard/pbip/, todos los archivos)": [r for r in sorted(PBIP.rglob("*")) if r.is_file()],
        "archivos nuevos o modificados en este cierre": [PROYECTO / x for x in NUEVOS]
                                                       + sorted((DASHBOARD / "capturas").glob("*.png")),
        "PDF": [DASHBOARD / "P-Sectores.pdf"],
    }
    tmp = Path(tempfile.mkdtemp(prefix="psectores_pbix_"))
    try:
        grupos[".pbix descomprimido (carpeta temporal)"] = archivos_pbix_extraidos(tmp)
        encontrados = []
        for grupo, archivos in grupos.items():
            hallados = [r for r in archivos if contiene(r.read_bytes(), clave)]
            encontrados += hallados
            print(f"[J6] {grupo}: {len(archivos)} archivos; encontrada: {'sí' if hallados else 'no'}")
            for r in hallados:
                print(f"[J6]   encontrada: sí | {r}")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    control("J6", "contraseña de .env (UTF-8 y UTF-16) en el .pbip, el .pbix descomprimido, el PDF y los archivos nuevos",
            f"archivos con la contraseña: {len(encontrados)}", 0, not encontrados)


# Ruta de Windows con al menos dos componentes de caracteres de nombre de archivo ASCII (unidad:\carpeta\otra o con /).
# Corrida 1: el patrón aceptaba cualquier carácter después de "X:\" y daba falsos positivos dentro de los datos
# comprimidos de los PNG y del PDF (secuencias de bytes al azar); ver el historial del cierre de la fase 4.
PATRON_RUTA = re.compile(r"\b[A-Za-z]:[\\/][A-Za-z0-9 _.()\-]{1,60}(?:[\\/][A-Za-z0-9 _.()\-]{1,60})+")


def rutas_en(datos):
    hallazgos = set()
    for codif in ("latin-1", "utf-16-le"):
        for m in PATRON_RUTA.finditer(datos.decode(codif, errors="ignore")):
            hallazgos.add(m.group(0)[:100])
    return sorted(hallazgos)


def j7():
    a_commitear = []
    for r in sorted(PBIP.rglob("*")):
        if r.is_file():
            rel = str(r.relative_to(PROYECTO)).replace("\\", "/")
            if subprocess.run(["git", "check-ignore", "-q", rel], cwd=PROYECTO).returncode != 0:
                a_commitear.append(r)
    a_commitear += [PROYECTO / x for x in NUEVOS] + sorted((DASHBOARD / "capturas").glob("*.png"))
    a_commitear += [DASHBOARD / "P-Sectores.pdf", DASHBOARD / "TEXTOS.md"]
    hallados = []
    for r in a_commitear:
        if r.name == "verificar_pbip.py":
            info("J7", f"{r.name} no se revisa: contiene los patrones de búsqueda de rutas como texto del propio control")
            continue
        for ruta in rutas_en(r.read_bytes()):
            hallados.append((str(r.relative_to(PROYECTO)).replace("\\", "/"), ruta))
    tmp = Path(tempfile.mkdtemp(prefix="psectores_pbix_"))
    try:
        for r in archivos_pbix_extraidos(tmp):
            for ruta in rutas_en(r.read_bytes()):
                hallados.append(("P-Sectores.pbix::" + str(r.relative_to(tmp)).replace("\\", "/"), ruta))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    for archivo, ruta in hallados:
        print(f"[J7]   {archivo}: {ruta}")
    control("J7", f"rutas absolutas de Windows (X:\\...) en los {len(a_commitear)} archivos a commitear y en el .pbix descomprimido",
            f"hallazgos: {len(hallados)}", 0, not hallados)


def j8():
    for nombre in ("P-Sectores.pbix", "P-Sectores.pdf"):
        tam = (DASHBOARD / nombre).stat().st_size
        control("J8", f"tamaño de {nombre} por debajo de 50 MB", f"{tam} bytes", f"< {LIMITE_BYTES} bytes", tam < LIMITE_BYTES)


def configurar(dashboard):
    """Apunta los controles a otra carpeta dashboard/ (la temporal de --contra-generador)."""
    global DASHBOARD, PBIP, REPORT, MODELO
    DASHBOARD = dashboard
    PBIP = DASHBOARD / "pbip"
    REPORT = PBIP / "P-Sectores.Report"
    MODELO = PBIP / "P-Sectores.SemanticModel"


def main_contra_generador():
    """Sobre el tablero que genera src/generar_pbip.py, en una carpeta temporal que se borra al terminar: G0, G1, H3 y N6 (H5),
    y además C1, N4, G2, G3, G5, G7 y G10/H4 con sus valores esperados ORIGINALES (MODO_FINAL = False)."""
    global MODO_FINAL
    MODO_FINAL = False
    tmp = Path(tempfile.mkdtemp(prefix="psectores_gen_"))
    try:
        codigo, err, dash = generar_en_temporal(tmp)
        control("G0", "el generador corre sin error en la carpeta temporal", f"exit {codigo} {err[-200:]}", "exit 0", codigo == 0)
        if codigo == 0:
            configurar(dash)
            vis = visuales_por_clave()
            g1(vis)
            h3(vis)
            c1()
            n4()
            g2(vis)
            g3(vis)
            g5(vis)
            g7(vis)
            g10()
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
        configurar(PROYECTO / "dashboard")
    n6()


def resumen():
    """Cantidad de líneas por estado; código de salida 1 solo si hay alguna FALLA."""
    estados = ["OK", "ACEPTADO", "NO APLICA AL .pbip FINAL", "INFO", "FALLA"]
    cuenta = {e: sum(1 for r in resultados if r[2] == e) for e in estados}
    print()
    print(f"Controles: {len(resultados)} | " + " | ".join(f"{e}: {cuenta[e]}" for e in estados))
    return cuenta["FALLA"]


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--contra-generador", action="store_true",
                        help="controles del generador (valores originales) en una carpeta temporal (no toca dashboard/)")
    if parser.parse_args().contra_generador:
        main_contra_generador()
        sys.exit(1 if resumen() else 0)
    textos = leer_textos_aprobados()
    modelo = leer_modelo()
    c1()
    c2()
    c3(modelo)
    c4(textos)
    c5()
    c6()
    c7()
    c8()
    extra(modelo, textos)
    medidas = leer_medidas_tmdl()
    n1(medidas)
    n2(medidas)
    n3()
    n4()
    n5()
    n7()
    vis = visuales_por_clave()
    no_aplica("G1", "posición y tamaño exactos de los visuales según el generador (secciones 1.2 y 1.5 de la corrección 2)",
              "el .pbip final tiene las posiciones retocadas por Diego en Desktop (ver dashboard/RETOQUES_MANUALES.md); "
              "las posiciones finales se controlan con J4. Corre con --contra-generador.")
    g2(vis)
    g3(vis)
    g4(vis)
    g5(vis)
    g6(vis)
    g7(vis)
    g8(vis)
    g9(medidas)
    g10_final(vis)
    h1(vis)
    h2(vis)
    no_aplica("H3", "posiciones de S4 (corrección 3) según el generador",
              "posiciones retocadas en Desktop; ver J4 y RETOQUES_MANUALES.md. Corre con --contra-generador.")
    no_aplica("N6/H5", "determinismo del generador (dos corridas, hashes idénticos)",
              "el .pbip final no sale del generador. Corre con --contra-generador, en carpetas temporales.")
    medidas_todas = leer_medidas_todas()
    j1()
    j2(medidas_todas)
    j3(medidas_todas)
    j4()
    j5()
    j6()
    j7()
    j8()
    fallas = resumen()
    print("Recordatorio: esto valida solo la estructura; la prueba real es abrir el .pbip en Power BI Desktop (Fase 4b).")
    sys.exit(1 if fallas else 0)


if __name__ == "__main__":
    main()
