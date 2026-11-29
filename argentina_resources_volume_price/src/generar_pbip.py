"""P-Sectores, Fase 4a: genera el proyecto Power BI (.pbip) en dashboard/pbip/.

Formato: el mismo que P-Inflation/dashboard/pbip (modelo semántico en TMDL, informe en PBIR).
Escribe también dashboard/MEDIDAS.txt, dashboard/TEXTOS.md y dashboard/GUIA_DISENO.md.
Fase 4a-corrección 2: aplica la guía de diseño (sección 1 de fase-4a-correccion2.txt) y los arreglos T1 a T6.

- Los textos de las 6 páginas (sección 4 del prompt fase-4a.txt) NO se escriben a mano aquí: se leen del
  prompt y se copian tal cual, para no reescribirlos.
- Nada de credenciales: Power BI las pide al abrir. Origen: PostgreSQL 127.0.0.1:5434, base "sectores".
- Todo es determinista (los identificadores se derivan de nombres): dos corridas dan archivos idénticos.
- No escribe ningún .pbix (es binario). No toca la carpeta StaticResources/SharedResources (tema base de Microsoft,
  copiado una vez a mano) ni .pbi/ (lo crea Power BI Desktop).

Uso: python -I src/generar_pbip.py
"""

import hashlib
import json
import re
import uuid
from pathlib import Path

PROYECTO = Path(__file__).resolve().parents[1]
DASHBOARD = PROYECTO / "dashboard"
NOMBRE = "P-Sectores"
RAIZ_PBIP = DASHBOARD / "pbip"
REPORT = RAIZ_PBIP / f"{NOMBRE}.Report"
MODELO = RAIZ_PBIP / f"{NOMBRE}.SemanticModel"
PROMPT = PROYECTO.parent / "RED NEURONAL" / "P-Sectores" / "prompts" / "fase-4a.txt"
PROMPT_GUIA = PROYECTO.parent / "RED NEURONAL" / "P-Sectores" / "prompts" / "fase-4a-correccion2.txt"

SERVIDOR = "127.0.0.1:5434"
BASE = "sectores"

# Colores fijos en todas las páginas (los tres primeros siguen la paleta del notebook de la Fase 1).
COLOR_GANADERIA, COLOR_HIDROCARBUROS, COLOR_MINERIA = "#2A78D6", "#EB6834", "#1BAF7A"
COLOR_RESTO = "#9A9A96"  # "Resto de la economía" y TOTAL
COLOR_VOLUMEN, COLOR_PRECIO = "#6A4C93", "#D4A017"
COLOR_TEXTO, COLOR_GRIS = "#252423", "#605E5C"
PALETA = [COLOR_GANADERIA, COLOR_HIDROCARBUROS, COLOR_MINERIA, COLOR_RESTO, COLOR_VOLUMEN, COLOR_PRECIO]

FOCOS = [("A02", "Ganadería"), ("C01", "Hidrocarburos"), ("C02", "Minería metalífera")]

PAGINAS = [
    ("P1", "Respuesta"),
    ("P2", "Participación"),
    ("P3", "Año por año"),
    ("P4", "Motores del crecimiento"),
    ("P5", "Valor retenido"),
    ("P6", "Método y límites"),
]


# ----------------------------------------------------------------------------------------------
# Utilidades
# ----------------------------------------------------------------------------------------------
def hid(*partes, n=20):
    return hashlib.sha1("|".join(partes).encode("utf-8")).hexdigest()[:n]


def guid(*partes):
    return str(uuid.uuid5(uuid.NAMESPACE_URL, "p-sectores/" + "/".join(partes)))


def q(nombre):
    """Cita un nombre de TMDL/DAX si trae caracteres que no son letras ASCII, dígitos o guion bajo."""
    if re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", nombre):
        return nombre
    return "'" + nombre.replace("'", "''") + "'"


def escribir(ruta, texto):
    """UTF-8 sin BOM y fin de línea LF."""
    ruta.parent.mkdir(parents=True, exist_ok=True)
    ruta.write_bytes(texto.replace("\r\n", "\n").encode("utf-8"))


def escribir_json(ruta, datos):
    escribir(ruta, json.dumps(datos, ensure_ascii=False, indent=2) + "\n")


def lit(valor):
    return {"expr": {"Literal": {"Value": valor}}}


def texto_lit(s):
    return lit("'" + s.replace("'", "''") + "'")


# ----------------------------------------------------------------------------------------------
# Textos aprobados (se leen del prompt)
# ----------------------------------------------------------------------------------------------
def leer_textos():
    lineas = PROMPT.read_text(encoding="utf-8").splitlines()
    ini = next(i for i, l in enumerate(lineas) if l.startswith("4. TEXTOS APROBADOS"))
    fin = next(i for i, l in enumerate(lineas) if l.startswith("Copiar también estos textos"))
    textos, pagina = {}, None
    for linea in lineas[ini + 1:fin]:
        if re.fullmatch(r"P[1-6]", linea.strip()):
            pagina = linea.strip()
            textos[pagina] = {}
            continue
        m = re.match(r"^\s{2}([^:]+): (.*)$", linea)
        if pagina and m:
            textos[pagina][m.group(1)] = m.group(2)
    esperados = {"P1": 4, "P2": 4, "P3": 4, "P4": 4, "P5": 4, "P6": 7}
    for p, n in esperados.items():
        if len(textos.get(p, {})) != n:
            raise ValueError(f"{p}: se esperaban {n} textos y se leyeron {len(textos.get(p, {}))}")
    return textos


# ----------------------------------------------------------------------------------------------
# Modelo semántico (TMDL)
# ----------------------------------------------------------------------------------------------
# Cada tabla: columnas (nombre, tipo, opciones) y la consulta SQL (todo decimal con ::float8).
def sql_cols(columnas):
    partes = []
    for nombre, tipo, *_ in columnas:
        partes.append(f"{nombre}::float8 as {nombre}" if tipo == "double" else nombre)
    return ", ".join(partes)


TABLAS = {
    "dim_rama": {
        "origen": "dim_rama",
        "columnas": [("codigo_rama", "string"), ("fila_origen", "int64"), ("nombre_rama", "string"),
                     ("nivel", "string"), ("codigo_padre", "string")],
    },
    "dim_anio": {
        "origen": "dim_anio",
        "columnas": [("anio", "int64"), ("estado_dato", "string")],
    },
    "vw_participacion": {
        "origen": "vw_participacion",
        "columnas": [("codigo_rama", "string"), ("anio", "int64"), ("part_corr", "double"), ("part_vol", "double"),
                     ("precio_rel", "double"), ("nombre_rama", "string"), ("nivel", "string"),
                     ("codigo_padre", "string"), ("estado_dato", "string")],
    },
    "vw_descomp_anual": {
        "origen": "vw_descomp_anual",
        "columnas": [("codigo_rama", "string"), ("anio", "int64"), ("delta_part", "double"),
                     ("efecto_volumen", "double"), ("efecto_precio", "double"), ("nombre_rama", "string"),
                     ("nivel", "string"), ("codigo_padre", "string"), ("estado_dato", "string")],
    },
    "vw_descomp_periodos": {
        "origen": "vw_descomp_periodos",
        "columnas": [("codigo_rama", "string"), ("periodo", "string"), ("tipo", "string"), ("anio_ini", "int64"),
                     ("anio_fin", "int64"), ("part_ini", "double"), ("part_fin", "double"),
                     ("delta_part", "double"), ("efecto_volumen", "double"), ("efecto_precio", "double"),
                     ("nombre_rama", "string"), ("nivel", "string")],
        # Orden de las filas de la tabla de la página 3: bloques, total y robustez (no alfabético).
        "extra_sql": "case periodo when '2010-2015' then 1 when '2015-2020' then 2 when '2020-2025' then 3 "
                     "when '2010-2025' then 4 else 5 end as orden_periodo",
        "extra_columnas": [("orden_periodo", "int64")],
        "ordenar": {"periodo": "orden_periodo"},
        "ocultas": ["orden_periodo"],
    },
    "vw_contrib_grupos": {
        "origen": "vw_contrib_grupos",
        "columnas": [("anio", "int64"), ("grupo", "string"), ("contrib_principal", "double"),
                     ("contrib_control", "double")],
    },
    "crecimiento": {
        "origen": "crecimiento",
        "columnas": [("anio", "int64"), ("crec_oficial", "double"), ("suma_principal_16", "double"),
                     ("suma_control_16", "double")],
    },
    "vw_valor_retenido": {
        "origen": "vw_valor_retenido",
        "columnas": [("codigo_rama", "string"), ("anio", "int64"), ("vab_vbp_corr", "double"),
                     ("vab_vbp_const", "double"), ("nombre_rama", "string"), ("nivel", "string"),
                     ("estado_dato", "string")],
    },
}

NOMBRE_CORTO_DAX = ('SWITCH(dim_rama[codigo_rama], "A02", "Ganadería", "C01", "Hidrocarburos", '
                    '"C02", "Minería metalífera", dim_rama[nombre_rama])')

# (nombre, expresión DAX, formatString del modelo, formato legible, páginas, descripción)
APORTE_CONTROL = "SELECTEDVALUE('Cálculo'[Cálculo], \"Principal\") = \"Control\""
APORTE_ACUMULADO = (
    "VAR anioActual = MAX ( dim_anio[anio] ) "
    "RETURN IF ( HASONEVALUE ( vw_contrib_grupos[grupo] ), "
    "CALCULATE ( [Aporte (pp)], FILTER ( ALL ( dim_anio[anio] ), "
    "dim_anio[anio] >= 2011 && dim_anio[anio] <= anioActual ) ) )"
)
FMT_SIGNO, LEGIBLE_SIGNO = "+0.00;-0.00;0.00", "2 decimales con signo (+0,00;-0,00;0,00)"
FMT_DOS, LEGIBLE_DOS = "0.00", "2 decimales"


def protegida(tabla, columna, eje="anio"):
    """Mide solo cuando hay UNA rama y UN período (o año) en el contexto; en totales o con varios valores, vacío."""
    return (f"IF(HASONEVALUE({tabla}[codigo_rama]) && HASONEVALUE({tabla}[{eje}]), "
            f"SUM({tabla}[{columna}]))")


PROTECCION = "Devuelve vacío si no hay una sola rama y un solo período (o año) en el contexto."
MEDIDAS = [
    ("Cambio total (pp)", protegida("vw_descomp_periodos", "delta_part", "periodo"), FMT_SIGNO, LEGIBLE_SIGNO, "P1, P3",
     "Cambio de la participación corriente en el período elegido (puntos porcentuales). " + PROTECCION),
    ("Efecto volumen (pp)", protegida("vw_descomp_periodos", "efecto_volumen", "periodo"), FMT_SIGNO, LEGIBLE_SIGNO,
     "P1, P3", "Parte del cambio total que corresponde al volumen (período elegido). " + PROTECCION),
    ("Efecto precio (pp)", protegida("vw_descomp_periodos", "efecto_precio", "periodo"), FMT_SIGNO, LEGIBLE_SIGNO,
     "P1, P3", "Parte del cambio total que corresponde al precio relativo (período elegido). " + PROTECCION),
    ("Cambio anual (pp)", protegida("vw_descomp_anual", "delta_part"), FMT_SIGNO, LEGIBLE_SIGNO, "P3",
     "Cambio anual de la participación corriente. " + PROTECCION),
    ("Volumen anual (pp)", protegida("vw_descomp_anual", "efecto_volumen"), FMT_SIGNO, LEGIBLE_SIGNO, "P3",
     "Efecto volumen del año. " + PROTECCION),
    ("Precio anual (pp)", protegida("vw_descomp_anual", "efecto_precio"), FMT_SIGNO, LEGIBLE_SIGNO, "P3",
     "Efecto precio del año. " + PROTECCION),
    ("Participación corriente (%)", protegida("vw_participacion", "part_corr"), FMT_DOS, LEGIBLE_DOS, "P2",
     "Participación en el VAB a precios corrientes. " + PROTECCION),
    ("Participación en volumen (%)", protegida("vw_participacion", "part_vol"), FMT_DOS, LEGIBLE_DOS, "P2",
     "Participación en el VAB a precios de 2004. " + PROTECCION),
    ("Índice de precio relativo (2004 = 1)", protegida("vw_participacion", "precio_rel"), FMT_DOS, LEGIBLE_DOS, "P2",
     "Precio de la rama frente al del total, con 2004 = 1. " + PROTECCION),
    ("Años con precio dominante",
     "IF(HASONEVALUE(vw_descomp_anual[codigo_rama]), COUNTROWS(FILTER(vw_descomp_anual, "
     "ABS(vw_descomp_anual[efecto_precio]) > ABS(vw_descomp_anual[efecto_volumen]))))",
     "0", "entero", "P3",
     "Cantidad de años (2011-2025) con |efecto precio| mayor que |efecto volumen|. Devuelve vacío si no hay una sola rama."),
    ("Aporte (pp)",
     f"IF({APORTE_CONTROL}, SUM(vw_contrib_grupos[contrib_control]), SUM(vw_contrib_grupos[contrib_principal]))",
     FMT_SIGNO, LEGIBLE_SIGNO, "P4",
     "Aporte al crecimiento real: principal o control según 'Cálculo' (Principal por defecto)."),
    ("Suma de aportes 2011-2025 (pp)",
     "CALCULATE([Aporte (pp)], dim_anio[anio] >= 2011, dim_anio[anio] <= 2025)",
     FMT_SIGNO, LEGIBLE_SIGNO, "P4", "Suma de los aportes anuales entre 2011 y 2025."),
    ("Aporte acumulado (pp)", APORTE_ACUMULADO, FMT_SIGNO, LEGIBLE_SIGNO, "P4",
     "Suma de los aportes de cada año desde 2011 hasta el año de cada punto (principal o control según 'Cálculo'). "
     "Devuelve vacío si no hay un solo grupo en el contexto."),
    ("Crecimiento del año (%)",
     f"IF({APORTE_CONTROL}, SUM(crecimiento[suma_control_16]), SUM(crecimiento[crec_oficial]))",
     FMT_SIGNO, LEGIBLE_SIGNO, "P4",
     "Crecimiento del VAB: oficial (principal) o suma de los 16 sectores con control, según 'Cálculo'."),
    ("Valor retenido corriente", protegida("vw_valor_retenido", "vab_vbp_corr"), FMT_DOS, LEGIBLE_DOS, "P5",
     "VAB / VBP a precios corrientes. " + PROTECCION),
    ("Valor retenido constante", protegida("vw_valor_retenido", "vab_vbp_const"), FMT_DOS, LEGIBLE_DOS, "P5",
     "VAB / VBP a precios de 2004. " + PROTECCION),
    ("Control de la identidad",
     "MAX(MAXX(vw_descomp_anual, ABS(vw_descomp_anual[delta_part] - vw_descomp_anual[efecto_volumen] - "
     "vw_descomp_anual[efecto_precio])), MAXX(vw_descomp_periodos, ABS(vw_descomp_periodos[delta_part] - "
     "vw_descomp_periodos[efecto_volumen] - vw_descomp_periodos[efecto_precio])))",
     "0.0E+00", "científico 0,0E+00", "P6",
     "Máximo de |cambio total - efecto volumen - efecto precio| sobre las descomposiciones anual y por períodos."),
]


def tmdl_tabla_importada(nombre, info):
    columnas = info["columnas"] + info.get("extra_columnas", [])
    ocultas = set(info.get("ocultas", []))
    ordenar = info.get("ordenar", {})
    lineas = [f"table {q(nombre)}", f"\tlineageTag: {guid('tabla', nombre)}", ""]
    if nombre == "dim_rama":
        lineas += [
            "\tcolumn nombre_corto = " + NOMBRE_CORTO_DAX,
            "\t\tdataType: string",
            f"\t\tlineageTag: {guid('col', nombre, 'nombre_corto')}",
            "\t\tsummarizeBy: none",
            "",
            "\t\tannotation SummarizationSetBy = Automatic",
            "",
        ]
    for col, tipo, *_ in columnas:
        lineas.append(f"\tcolumn {q(col)}")
        lineas.append(f"\t\tdataType: {tipo}")
        if col in ocultas:
            lineas.append("\t\tisHidden")
        if tipo == "int64":
            lineas.append("\t\tformatString: 0")
        lineas.append(f"\t\tlineageTag: {guid('col', nombre, col)}")
        lineas.append("\t\tsummarizeBy: none")
        lineas.append(f"\t\tsourceColumn: {col}")
        if col in ordenar:
            lineas.append(f"\t\tsortByColumn: {ordenar[col]}")
        lineas += ["", "\t\tannotation SummarizationSetBy = Automatic", ""]
    select = sql_cols(info["columnas"])
    if "extra_sql" in info:
        select += ", " + info["extra_sql"]
    consulta = f"select {select} from {BASE_ESQUEMA}.{info['origen']}"
    lineas += [
        f"\tpartition {q(nombre)} = m",
        "\t\tmode: import",
        "\t\tsource =",
        "\t\t\t\tlet",
        "\t\t\t\t    Origen = PostgreSQL.Database(ServidorPG, BasePG),",
        f"\t\t\t\t    Consulta = Value.NativeQuery(Origen, \"{consulta}\", null)",
        "\t\t\t\tin",
        "\t\t\t\t    Consulta",
        "",
        "\tannotation PBI_ResultType = Table",
        "",
    ]
    return "\n".join(lineas)


BASE_ESQUEMA = "sectores"


def tmdl_tabla_calculo():
    return "\n".join([
        "table 'Cálculo'",
        f"\tlineageTag: {guid('tabla', 'Cálculo')}",
        "",
        "\tcolumn 'Cálculo'",
        "\t\tdataType: string",
        f"\t\tlineageTag: {guid('col', 'Cálculo', 'Cálculo')}",
        "\t\tsummarizeBy: none",
        "\t\tsourceColumn: [Cálculo]",
        "",
        "\t\tannotation SummarizationSetBy = Automatic",
        "",
        "\tpartition 'Cálculo' = calculated",
        "\t\tmode: import",
        "\t\tsource = DATATABLE(\"Cálculo\", STRING, {{\"Principal\"}, {\"Control\"}})",
        "",
    ])


def tmdl_tabla_medidas():
    lineas = ["table Medidas", f"\tlineageTag: {guid('tabla', 'Medidas')}", ""]
    for nombre, expr, formato, _fmt, _pag, descripcion in MEDIDAS:
        lineas += [
            f"\t/// {descripcion}",
            f"\tmeasure {q(nombre)} = {expr}",
            f"\t\tformatString: {formato}",
            "\t\tdisplayFolder: Medidas",
            f"\t\tlineageTag: {guid('medida', nombre)}",
            "",
        ]
    lineas += [
        "\tcolumn Medidas",
        "\t\tdataType: string",
        "\t\tisHidden",
        f"\t\tlineageTag: {guid('col', 'Medidas', 'Medidas')}",
        "\t\tsummarizeBy: none",
        "\t\tsourceColumn: [Medidas]",
        "",
        "\t\tannotation SummarizationSetBy = Automatic",
        "",
        "\tpartition Medidas = calculated",
        "\t\tmode: import",
        "\t\tsource = DATATABLE(\"Medidas\", STRING, {{\"\"}})",
        "",
    ]
    return "\n".join(lineas)


def tmdl_relaciones():
    rels = [
        ("vw_participacion", "codigo_rama", "dim_rama"),
        ("vw_descomp_anual", "codigo_rama", "dim_rama"),
        ("vw_descomp_periodos", "codigo_rama", "dim_rama"),
        ("vw_valor_retenido", "codigo_rama", "dim_rama"),
        ("vw_participacion", "anio", "dim_anio"),
        ("vw_descomp_anual", "anio", "dim_anio"),
        ("vw_contrib_grupos", "anio", "dim_anio"),
        ("crecimiento", "anio", "dim_anio"),
        ("vw_valor_retenido", "anio", "dim_anio"),
    ]
    lineas = []
    for desde, col, hacia in rels:
        lineas += [
            f"relationship {guid('rel', desde, col, hacia)}",
            f"\tfromColumn: {q(desde)}.{q(col)}",
            f"\ttoColumn: {q(hacia)}.{q(col)}",
            "",
        ]
    return "\n".join(lineas)


def generar_modelo():
    defin = MODELO / "definition"
    escribir_json(MODELO / "definition.pbism", {
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/semanticModel/definitionProperties/1.0.0/schema.json",
        "version": "4.2",
        "settings": {},
    })
    escribir_json(MODELO / ".platform", {
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/gitIntegration/platformProperties/2.0.0/schema.json",
        "metadata": {"type": "SemanticModel", "displayName": NOMBRE},
        "config": {"version": "2.0", "logicalId": guid("platform", "modelo")},
    })
    escribir(defin / "database.tmdl", "database\n\tcompatibilityLevel: 1606\n\n")
    tablas = list(TABLAS) + ["Cálculo", "Medidas"]
    modelo = [
        "model Model",
        "\tculture: es-AR",
        "\tdefaultPowerBIDataSourceVersion: powerBI_V3",
        "\tsourceQueryCulture: es-AR",
        "\tvalueFilterBehavior: independent",
        "\tdataAccessOptions",
        "\t\tlegacyRedirects",
        "\t\treturnErrorValuesAsNull",
        "",
        "annotation __PBI_TimeIntelligenceEnabled = 0",
        "",
        'annotation PBI_QueryOrder = ["ServidorPG","BasePG"]',
        "",
        'annotation PBI_ProTooling = ["DevMode"]',
        "",
        "ref expression ServidorPG",
        "ref expression BasePG",
    ] + [f"ref table {q(t)}" for t in tablas] + ["", "ref cultureInfo es-AR", ""]
    escribir(defin / "model.tmdl", "\n".join(modelo))
    escribir(defin / "cultures" / "es-AR.tmdl", "cultureInfo es-AR\n\n")
    escribir(defin / "expressions.tmdl", "\n".join([
        f'expression ServidorPG = "{SERVIDOR}" meta [IsParameterQuery=true, Type="Text", IsParameterQueryRequired=true]',
        f"\tlineageTag: {guid('param', 'ServidorPG')}",
        "",
        "\tannotation PBI_ResultType = Text",
        "",
        f'expression BasePG = "{BASE}" meta [IsParameterQuery=true, Type="Text", IsParameterQueryRequired=true]',
        f"\tlineageTag: {guid('param', 'BasePG')}",
        "",
        "\tannotation PBI_ResultType = Text",
        "",
    ]))
    for nombre, info in TABLAS.items():
        escribir(defin / "tables" / f"{nombre}.tmdl", tmdl_tabla_importada(nombre, info))
    escribir(defin / "tables" / "Calculo.tmdl", tmdl_tabla_calculo())
    escribir(defin / "tables" / "Medidas.tmdl", tmdl_tabla_medidas())
    escribir(defin / "relationships.tmdl", tmdl_relaciones())


# ----------------------------------------------------------------------------------------------
# Informe (PBIR)
# ----------------------------------------------------------------------------------------------
def col(tabla, propiedad):
    return {"Column": {"Expression": {"SourceRef": {"Entity": tabla}}, "Property": propiedad}}


def med(propiedad):
    return {"Measure": {"Expression": {"SourceRef": {"Entity": "Medidas"}}, "Property": propiedad}}


def proj(campo, activo=False, titulo=None):
    clave = campo.get("Column") or campo.get("Measure")
    entidad = clave["Expression"]["SourceRef"]["Entity"]
    prop = clave["Property"]
    p = {"field": campo, "queryRef": f"{entidad}.{prop}", "nativeQueryRef": prop}
    if titulo:
        p["displayName"] = titulo
    if activo:
        p["active"] = True
    return p


def filtro_categorico(clave, tabla, propiedad, valores):
    """Filtro de visual: columna IN valores (cada valor ya viene como literal DAX, por ejemplo "'A02'")."""
    return {
        "name": hid("filtro", clave, propiedad),
        "field": col(tabla, propiedad),
        "type": "Categorical",
        "filter": {
            "Version": 2,
            "From": [{"Name": "t", "Entity": tabla, "Type": 0}],
            "Where": [{
                "Condition": {
                    "In": {
                        "Expressions": [{"Column": {"Expression": {"SourceRef": {"Source": "t"}}, "Property": propiedad}}],
                        "Values": [[{"Literal": {"Value": v}}] for v in valores],
                    }
                }
            }],
        },
    }


# ----------------------------------------------------------------------------------------------
# Elementos comunes (guía de diseño: sección 1 de fase-4a-correccion2.txt, copiada en dashboard/GUIA_DISENO.md)
# ----------------------------------------------------------------------------------------------
FUENTE = "Segoe UI"
COLOR_FONDO, COLOR_BORDE, COLOR_CUADRO = "#FFFFFF", "#E1DFDD", "#F3F2F1"

# Colores por serie (valor de nombre_corto / de grupo): fijos, no dependen del orden del tema.
COLOR_SERIE = {
    "Ganadería": COLOR_GANADERIA,
    "Hidrocarburos": COLOR_HIDROCARBUROS,
    "Minería metalífera": COLOR_MINERIA,
    "Total a precios básicos": COLOR_RESTO,
}
COLOR_GRUPO = {
    "Ganadería (A02)": COLOR_GANADERIA,
    "Hidrocarburos (C01)": COLOR_HIDROCARBUROS,
    "Minería metalífera (C02)": COLOR_MINERIA,
    "Resto de la economía": COLOR_RESTO,
}
NOMBRE_TOTAL = "Total a precios básicos"  # nombre_corto de TOTAL (no hay un nombre más corto en dim_rama)


def color_obj(color):
    return {"solid": {"color": texto_lit(color)}}


def fuente(tam, clave_color, color, negrita=False):
    """Propiedades de letra de un objeto de visual: Segoe UI, tamaño en pt, color y negrita explícitos."""
    return {"fontFamily": texto_lit(FUENTE), "fontSize": lit(f"{tam}D"), clave_color: color_obj(color),
            "bold": lit("true" if negrita else "false")}


def contenedor(titulo=None, tam=11, caja=True, grafico=True):
    """visualContainerObjects: título (oculto si no se indica) y, si caja, fondo blanco con borde de 1 px y sin sombra.
    grafico=True (gráficos y tablas): sin subtítulo automático (corrección 3, S1)."""
    if titulo is None:
        obj = {"title": [{"properties": {"show": lit("false")}}]}
    else:
        obj = {"title": [{"properties": {
            "show": lit("true"), "text": texto_lit(titulo), "alignment": texto_lit("left"),
            **fuente(tam, "fontColor", COLOR_TEXTO, True)}}]}
    if grafico:
        obj["subTitle"] = [{"properties": {"show": lit("false")}}]
    if caja:
        obj["background"] = [{"properties": {"show": lit("true"), "color": color_obj(COLOR_FONDO), "transparency": lit("0D")}}]
        obj["border"] = [{"properties": {"show": lit("true"), "color": color_obj(COLOR_BORDE), "width": lit("1D")}}]
        obj["dropShadow"] = [{"properties": {"show": lit("false")}}]
    return obj


def visual(pagina, clave, x, y, w, h, z, cuerpo, filtros=None):
    datos = {
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/visualContainer/2.14.0/schema.json",
        "name": hid("visual", pagina, clave),
        "position": {"x": x, "y": y, "z": z, "height": h, "width": w, "tabOrder": z},
        "visual": cuerpo,
    }
    if filtros:
        datos["filterConfig"] = {"filters": filtros}
    cuerpo["drillFilterOtherVisuals"] = True
    return datos


def estilo(tam, negrita=False, color=COLOR_TEXTO):
    e = {"fontFamily": FUENTE, "fontSize": f"{tam}pt", "color": color}
    if negrita:
        e["fontWeight"] = "bold"
    return e


def textbox(pagina, clave, x, y, w, h, z, parrafos, fondo=False):
    """parrafos: lista de listas de tramos (texto, estilo). Con fondo: cuadro #F3F2F1 sin borde; sin fondo: transparente."""
    ps = [{"textRuns": [{"value": t, "textStyle": s} for t, s in tramos]} for tramos in parrafos]
    if fondo:
        contenedor_obj = {
            "background": [{"properties": {"show": lit("true"), "color": color_obj(COLOR_CUADRO), "transparency": lit("0D")}}],
            "border": [{"properties": {"show": lit("false")}}],
        }
    else:
        contenedor_obj = {"background": [{"properties": {"transparency": lit("100D")}}]}
    cuerpo = {
        "visualType": "textbox",
        "objects": {"general": [{"properties": {"paragraphs": ps}}]},
        "visualContainerObjects": contenedor_obj,
    }
    return visual(pagina, clave, x, y, w, h, z, cuerpo)


def bloque_texto(pagina, clave, x, y, w, h, z, etiqueta, texto):
    """Cuadro con el encabezado en negrita y el texto aprobado (un solo párrafo: 'Encabezado: texto'), 10 pt."""
    return textbox(pagina, clave, x, y, w, h, z,
                   [[(f"{etiqueta}:", estilo(10, True)), (" " + texto, estilo(10))]], fondo=True)


def encabezado_pagina(pagina, textos, laterales=True):
    """Título, subtítulo y (salvo P6) los dos cuadros de la columna lateral, en la grilla común (sección 1.2)."""
    vis = [
        textbox(pagina, "titulo", 24, 16, 1232, 72, 1000, [[(textos["Título"], estilo(20, True))]]),
        textbox(pagina, "subtitulo", 24, 92, 1232, 22, 1001, [[(textos["Subtítulo"], estilo(11, False, COLOR_GRIS))]]),
    ]
    if laterales:
        vis += [
            bloque_texto(pagina, "como_leerlo", 920, 126, 336, 277, 1100, "Cómo leerlo", textos["Cómo leerlo"]),
            bloque_texto(pagina, "para_tener_en_cuenta", 920, 419, 336, 277, 1101, "Para tener en cuenta",
                         textos["Para tener en cuenta"]),
        ]
    return vis


# ---- gráficos: ejes, leyenda, líneas, colores por serie -----------------------------------------
def eje_categoria(continuo=False, inicio=None, fin=None, etiquetas=False):
    """Eje de categorías sin título. Continuo (Scalar) para líneas de 16 años; categórico para columnas y barras.
    inicio y fin (años) fijan el rango del eje continuo (corrección 3, S2); etiquetas=True fuerza que se vean (S3)."""
    p = {"showAxisTitle": lit("false"), "axisType": texto_lit("Scalar" if continuo else "Categorical"),
         **fuente(9, "labelColor", COLOR_GRIS)}
    if inicio is not None:
        p["start"], p["end"] = lit(f"{inicio}D"), lit(f"{fin}D")
    if etiquetas:
        p["show"] = lit("true")
    return {"categoryAxis": [{"properties": p}]}


def eje_valores(inicio=None, fin=None, ocultar_secundario=False):
    """Eje de valores sin título; opcionalmente con escala fija (inicio, fin) y sin eje secundario."""
    p = {"showAxisTitle": lit("false"), **fuente(9, "labelColor", COLOR_GRIS)}
    if inicio is not None:
        p["start"], p["end"] = lit(f"{inicio}D"), lit(f"{fin}D")
    if ocultar_secundario:
        p["secShow"] = lit("false")
    return {"valueAxis": [{"properties": p}]}


LEYENDA = {"legend": [{"properties": {"show": lit("true"), "position": texto_lit("Top"), "showTitle": lit("false"),
                                      **fuente(9, "labelColor", COLOR_GRIS)}}]}


def selector_serie(tabla, columna, valor):
    """Selector de una serie de un gráfico por el valor de la columna que la define (por ejemplo nombre_corto)."""
    return {"data": [{"scopeId": {"Comparison": {
        "ComparisonKind": 0, "Left": col(tabla, columna),
        "Right": {"Literal": {"Value": "'" + valor.replace("'", "''") + "'"}}}}}]}


def color_serie(tabla, columna, valor, color):
    return {"properties": {"fill": color_obj(color)}, "selector": selector_serie(tabla, columna, valor)}


def color_medida(medida, color):
    return {"properties": {"fill": color_obj(color)}, "selector": {"metadata": f"Medidas.{medida}"}}


def estilo_lineas(grosor=2, marcadores=False, por_serie=None):
    """lineStyles: recta (sin suavizado), grosor en px; marcadores de 6 px #252423 si marcadores (y entonces sin línea)."""
    p = {"lineChartType": texto_lit("linear"), "strokeWidth": lit(f"{grosor}D"),
         "showMarker": lit("true" if marcadores else "false")}
    if marcadores:
        p.update({"markerShape": texto_lit("circle"), "markerSize": lit("6D"), "markerColor": color_obj(COLOR_TEXTO)})
    return {"lineStyles": [{"properties": p}] + (por_serie or [])}


def linea_punteada(tabla, columna, valor):
    """Estilo de línea punteada para una serie (por ejemplo el Total)."""
    return {"properties": {"lineStyle": texto_lit("dotted")}, "selector": selector_serie(tabla, columna, valor)}


def linea_constante(valor):
    """Línea constante de referencia en el eje vertical: gris #605E5C, punteada."""
    return {"y1AxisReferenceLine": [{
        "properties": {"show": lit("true"), "value": lit(f"{valor}D"), "lineColor": color_obj(COLOR_GRIS),
                       "style": texto_lit("dotted"), "transparency": lit("0D"), "position": texto_lit("front"),
                       "dataLabelShow": lit("false")},
        "selector": {"id": "1"},
    }]}


# ---- tarjetas, selectores y tablas ----------------------------------------------------------------
def tarjeta(pagina, clave, x, y, w, h, z, medida, titulo, filtros=None):
    """Tarjeta: título = nombre de la rama o el indicado; valor de 20 pt en negrita; etiqueta de la medida apagada."""
    cuerpo = {
        "visualType": "card",
        "query": {"queryState": {"Values": {"projections": [proj(med(medida))]}}},
        "objects": {
            "labels": [{"properties": fuente(20, "color", COLOR_TEXTO, True)}],
            "categoryLabels": [{"properties": {"show": lit("false")}}],
        },
        "visualContainerObjects": contenedor(titulo, 10, grafico=False),
    }
    return visual(pagina, clave, x, y, w, h, z, cuerpo, filtros)


def segmentador(pagina, clave, x, y, w, h, z, tabla, propiedad, titulo, predeterminado, filtros=None):
    """Selector de selección única, en horizontal, sin encabezado técnico (el título es el del visual)."""
    cuerpo = {
        "visualType": "slicer",
        "query": {"queryState": {"Values": {"projections": [proj(col(tabla, propiedad), activo=True)]}}},
        "objects": {
            "data": [{"properties": {"mode": texto_lit("Basic")}}],
            "general": [{"properties": {"orientation": lit("1L"), "filter": {"filter": {
                "Version": 2,
                "From": [{"Name": "s", "Entity": tabla, "Type": 0}],
                "Where": [{"Condition": {"In": {
                    "Expressions": [{"Column": {"Expression": {"SourceRef": {"Source": "s"}}, "Property": propiedad}}],
                    "Values": [[{"Literal": {"Value": "'" + predeterminado + "'"}}]],
                }}}],
            }}}}],
            "selection": [{"properties": {"singleSelect": lit("true"), "strictSingleSelect": lit("true")}}],
            "header": [{"properties": {"show": lit("false")}}],
            "items": [{"properties": fuente(10, "fontColor", COLOR_TEXTO)}],
        },
        "visualContainerObjects": contenedor(titulo, 10, caja=False, grafico=False),
    }
    return visual(pagina, clave, x, y, w, h, z, cuerpo, filtros)


def tabla(pagina, clave, x, y, w, h, z, titulo, filas, valores, orden=None, filtros=None):
    """Tabla como pivotTable (formato de P-Inflation): columnas de agrupación en Rows y medidas en Values.
    filas: [(campo, encabezado)]; valores: [(medida, encabezado)]. Sin filas de totales."""
    consulta = {"queryState": {
        "Rows": {"projections": [proj(campo, activo=True, titulo=enc) for campo, enc in filas]},
        "Values": {"projections": [proj(med(m), titulo=enc) for m, enc in valores]},
    }}
    if orden:
        consulta["sortDefinition"] = {"sort": [{"field": orden, "direction": "Ascending"}]}
    cuerpo = {
        "visualType": "pivotTable",
        "query": consulta,
        "objects": {
            "columnHeaders": [{"properties": fuente(10, "fontColor", COLOR_TEXTO, True)}],
            "rowHeaders": [{"properties": fuente(10, "fontColor", COLOR_TEXTO)}],
            "values": [{"properties": fuente(10, "fontColor", COLOR_TEXTO)}],
            "subTotals": [{"properties": {"rowSubtotals": lit("false"), "columnSubtotals": lit("false")}}],
            "total": [{"properties": {"totals": lit("false")}}],
        },
        "visualContainerObjects": contenedor(titulo, 11),
    }
    return visual(pagina, clave, x, y, w, h, z, cuerpo, filtros)


def pagina_json(clave, nombre_visible):
    return {
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/page/2.1.0/schema.json",
        "name": hid("pagina", clave),
        "displayName": nombre_visible,
        "displayOption": "FitToPage",
        "height": 720,
        "width": 1280,
        "objects": {"background": [{"properties": {"color": color_obj(COLOR_FONDO), "transparency": lit("0D")}}]},
    }


def filtro_focos(clave):
    return filtro_categorico(clave, "dim_rama", "codigo_rama", [f"'{c}'" for c, _ in FOCOS])


def colores_ramas():
    return [color_serie("dim_rama", "nombre_corto", n, COLOR_SERIE[n]) for n in ("Ganadería", "Hidrocarburos", "Minería metalífera")]


def colores_grupos(grupos):
    return [color_serie("vw_contrib_grupos", "grupo", g, COLOR_GRUPO[g]) for g in grupos]


# --------------------------------- páginas -----------------------------------------------------
def pagina_1(t):
    p = "P1"
    vis = encabezado_pagina(p, t["P1"])
    periodos = ["'2010-2025'", "'2010-2012 a 2023-2025'"]
    vis.append(segmentador(p, "selector_periodo", 24, 126, 880, 60, 2000, "vw_descomp_periodos", "periodo", "Período",
                           "2010-2025", [filtro_categorico("p1_periodos", "vw_descomp_periodos", "periodo", periodos)]))
    for j, (clave, texto) in enumerate([("cambio_total", "Cambio total"), ("efecto_volumen", "Efecto volumen"),
                                        ("efecto_precio", "Efecto precio")]):
        vis.append(textbox(p, f"encabezado_{clave}", 24 + j * 300, 194, 280, 20, 2100 + j,
                           [[(texto, estilo(10, True, COLOR_GRIS))]]))
    z = 3000
    for i, (codigo, nombre) in enumerate(FOCOS):
        for j, medida in enumerate(["Cambio total (pp)", "Efecto volumen (pp)", "Efecto precio (pp)"]):
            vis.append(tarjeta(p, f"tarjeta_{codigo}_{j}", 24 + j * 300, 218 + i * 88, 280, 80, z, medida, nombre,
                               [filtro_categorico(f"p1_{codigo}", "dim_rama", "codigo_rama", [f"'{codigo}'"])]))
            z += 10
    barras = {
        "visualType": "barChart",  # barras horizontales apiladas (tipo estándar de Power BI)
        "query": {"queryState": {
            "Category": {"projections": [proj(col("dim_rama", "nombre_corto"), activo=True)]},
            "Y": {"projections": [proj(med("Efecto volumen (pp)")), proj(med("Efecto precio (pp)"))]},
        }},
        "objects": {
            **eje_categoria(), **eje_valores(), **LEYENDA,
            "dataPoint": [color_medida("Efecto volumen (pp)", COLOR_VOLUMEN), color_medida("Efecto precio (pp)", COLOR_PRECIO)],
        },
        "visualContainerObjects": contenedor("Efecto volumen y efecto precio por rama (pp)"),
    }
    vis.append(visual(p, "barras_apiladas", 24, 490, 880, 206, 4000, barras, [filtro_focos("p1_barras")]))
    return vis


def linea_participacion(p, clave, x, y, w, h, z, medida, titulo):
    cuerpo = {
        "visualType": "lineChart",
        "query": {"queryState": {
            "Category": {"projections": [proj(col("dim_anio", "anio"), activo=True)]},
            "Series": {"projections": [proj(col("dim_rama", "nombre_corto"), activo=True)]},
            "Y": {"projections": [proj(med(medida))]},
        }},
        "objects": {
            **eje_categoria(continuo=True, inicio=2010, fin=2025), **eje_valores(0, 4.5), **LEYENDA, **estilo_lineas(2),
            "dataPoint": colores_ramas(),
        },
        "visualContainerObjects": contenedor(titulo),
    }
    return visual(p, clave, x, y, w, h, z, cuerpo, [filtro_focos(f"{p}_{clave}")])


def pagina_2(t):
    p = "P2"
    vis = encabezado_pagina(p, t["P2"])
    vis.append(linea_participacion(p, "corriente", 24, 126, 432, 275, 2000, "Participación corriente (%)",
                                   "Participación a precios corrientes (% del VAB)"))
    vis.append(linea_participacion(p, "volumen", 472, 126, 432, 275, 2010, "Participación en volumen (%)",
                                   "Participación en volumen, precios de 2004 (% del VAB)"))
    indice = {
        "visualType": "lineChart",
        "query": {"queryState": {
            "Category": {"projections": [proj(col("dim_anio", "anio"), activo=True)]},
            "Series": {"projections": [proj(col("dim_rama", "nombre_corto"), activo=True)]},
            "Y": {"projections": [proj(med("Índice de precio relativo (2004 = 1)"))]},
        }},
        "objects": {
            **eje_categoria(continuo=True, inicio=2010, fin=2025), **eje_valores(), **LEYENDA, **estilo_lineas(2),
            **linea_constante(1),
            "dataPoint": colores_ramas(),
        },
        "visualContainerObjects": contenedor("Índice de precio relativo (2004 = 1)"),
    }
    vis.append(visual(p, "indice_precio_relativo", 24, 417, 880, 279, 2020, indice, [filtro_focos("p2_indice")]))
    return vis


def pagina_3(t):
    p = "P3"
    vis = encabezado_pagina(p, t["P3"])
    vis.append(segmentador(p, "selector_rama", 24, 126, 592, 80, 2000, "dim_rama", "nombre_corto", "Rama", "Ganadería",
                           [filtro_focos("p3_selector")]))
    vis.append(tarjeta(p, "tarjeta_anios_precio", 632, 126, 272, 80, 2010, "Años con precio dominante",
                       "Años con precio dominante (de 15)"))
    combo = {
        "visualType": "lineStackedColumnComboChart",
        "query": {"queryState": {
            "Category": {"projections": [proj(col("dim_anio", "anio"), activo=True)]},
            "Y": {"projections": [proj(med("Volumen anual (pp)")), proj(med("Precio anual (pp)"))]},
            "Y2": {"projections": [proj(med("Cambio anual (pp)"))]},
        }},
        "objects": {
            **eje_categoria(), **eje_valores(ocultar_secundario=True), **LEYENDA,
            **estilo_lineas(0, marcadores=True),  # el cambio anual se ve solo con puntos
            "dataPoint": [color_medida("Volumen anual (pp)", COLOR_VOLUMEN), color_medida("Precio anual (pp)", COLOR_PRECIO),
                          color_medida("Cambio anual (pp)", COLOR_TEXTO)],
        },
        "visualContainerObjects": contenedor("Cambio anual de la participación (pp)"),
    }
    vis.append(visual(p, "combinado_anual", 24, 222, 880, 250, 2020, combo))
    vis.append(tabla(
        p, "tabla_periodos", 24, 488, 880, 208, 2030, "Efectos acumulados por período (pp)",
        filas=[(col("vw_descomp_periodos", "periodo"), "Período")],
        valores=[("Cambio total (pp)", "Cambio total"), ("Efecto volumen (pp)", "Efecto volumen"),
                 ("Efecto precio (pp)", "Efecto precio")],
        orden=col("vw_descomp_periodos", "periodo")))
    return vis


GRUPOS_FOCO = ["Ganadería (A02)", "Hidrocarburos (C01)", "Minería metalífera (C02)"]


def pagina_4(t):
    p = "P4"
    vis = encabezado_pagina(p, t["P4"])
    vis.append(segmentador(p, "selector_calculo", 24, 126, 280, 80, 2000, "Cálculo", "Cálculo", "Cálculo", "Principal"))
    for i, ((codigo, nombre), grupo) in enumerate(zip(FOCOS, GRUPOS_FOCO)):
        vis.append(tarjeta(p, f"tarjeta_suma_{codigo}", 320 + i * 200, 126, 184, 80, 2010 + i * 10,
                           "Suma de aportes 2011-2025 (pp)", nombre,
                           [filtro_categorico(f"p4_{codigo}", "vw_contrib_grupos", "grupo", [f"'{grupo}'"])]))
    combo = {
        "visualType": "lineStackedColumnComboChart",
        "query": {"queryState": {
            "Category": {"projections": [proj(col("dim_anio", "anio"), activo=True)]},
            "Series": {"projections": [proj(col("vw_contrib_grupos", "grupo"), activo=True)]},
            "Y": {"projections": [proj(med("Aporte (pp)"))]},
            "Y2": {"projections": [proj(med("Crecimiento del año (%)"))]},
        }},
        "objects": {
            **eje_categoria(), **eje_valores(ocultar_secundario=True), **LEYENDA, **estilo_lineas(2),
            "dataPoint": colores_grupos(list(COLOR_GRUPO)) + [color_medida("Crecimiento del año (%)", COLOR_TEXTO)],
        },
        "visualContainerObjects": contenedor("Aporte al crecimiento real (pp) y crecimiento del año (%)"),
    }
    vis.append(visual(p, "columnas_aportes", 24, 222, 880, 230, 2040, combo))
    acumulado = {
        "visualType": "lineChart",
        "query": {"queryState": {
            "Category": {"projections": [proj(col("dim_anio", "anio"), activo=True)]},
            "Series": {"projections": [proj(col("vw_contrib_grupos", "grupo"), activo=True)]},
            "Y": {"projections": [proj(med("Aporte acumulado (pp)"))]},
        }},
        "objects": {
            **eje_categoria(continuo=True, inicio=2011, fin=2025, etiquetas=True), **eje_valores(), **LEYENDA, **estilo_lineas(2), **linea_constante(0),
            "dataPoint": colores_grupos(GRUPOS_FOCO),
        },
        "visualContainerObjects": contenedor("Aporte acumulado desde 2011 (pp), solo las tres ramas"),
    }
    vis.append(visual(p, "lineas_acumulado", 24, 468, 880, 228, 2050, acumulado,
                      [filtro_categorico("p4_acumulado", "vw_contrib_grupos", "grupo", [f"'{g}'" for g in GRUPOS_FOCO])]))
    return vis


def pagina_5(t):
    p = "P5"
    vis = encabezado_pagina(p, t["P5"])
    cuatro = [f"'{c}'" for c in ("A02", "C01", "C02", "TOTAL")]
    lineas = {
        "visualType": "lineChart",
        "query": {"queryState": {
            "Category": {"projections": [proj(col("dim_anio", "anio"), activo=True)]},
            "Series": {"projections": [proj(col("dim_rama", "nombre_corto"), activo=True)]},
            "Y": {"projections": [proj(med("Valor retenido corriente"))]},
        }},
        "objects": {
            **eje_categoria(continuo=True, inicio=2010, fin=2025), **eje_valores(), **LEYENDA,
            **estilo_lineas(2, por_serie=[linea_punteada("dim_rama", "nombre_corto", NOMBRE_TOTAL)]),
            "dataPoint": [color_serie("dim_rama", "nombre_corto", n, c) for n, c in COLOR_SERIE.items()],
        },
        "visualContainerObjects": contenedor("Valor agregado / valor de producción, precios corrientes"),
    }
    vis.append(visual(p, "lineas_valor_retenido", 24, 126, 880, 330, 2000, lineas,
                      [filtro_categorico("p5_lineas", "dim_rama", "codigo_rama", cuatro)]))
    vis.append(tabla(
        p, "tabla_2025", 24, 472, 880, 224, 2010, "2025: valor retenido por rama",
        filas=[(col("dim_rama", "nombre_corto"), "Rama")],
        valores=[("Valor retenido corriente", "Corriente"), ("Valor retenido constante", "Precios de 2004")],
        filtros=[filtro_categorico("p5_tabla", "dim_rama", "codigo_rama", cuatro),
                 filtro_categorico("p5_anio", "dim_anio", "anio", ["2025L"])]))
    return vis


def pagina_6(t):
    p = "P6"
    tx = t["P6"]
    vis = encabezado_pagina(p, tx, laterales=False)
    parrafos = []
    for etiqueta in ["Fuente", "Método", "Cortes", "Límites", "Para tener en cuenta"]:
        if parrafos:
            parrafos.append([("", estilo(11))])
        parrafos.append([(f"{etiqueta}:", estilo(11, True)), (" " + tx[etiqueta], estilo(11))])
    vis.append(textbox(p, "texto_metodo", 24, 126, 880, 570, 2000, parrafos, fondo=True))
    vis.append(tarjeta(p, "tarjeta_control", 920, 126, 336, 100, 2010, "Control de la identidad", "Control de la identidad"))
    return vis


def generar_informe(textos):
    escribir_json(REPORT / "definition.pbir", {
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definitionProperties/2.0.0/schema.json",
        "version": "4.0",
        "datasetReference": {"byPath": {"path": f"../{NOMBRE}.SemanticModel"}},
    })
    escribir_json(REPORT / ".platform", {
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/gitIntegration/platformProperties/2.0.0/schema.json",
        "metadata": {"type": "Report", "displayName": NOMBRE},
        "config": {"version": "2.0", "logicalId": guid("platform", "informe")},
    })
    version_import = {"visual": "2.14.0", "report": "3.4.0", "page": "2.3.1"}
    escribir_json(REPORT / "definition" / "report.json", {
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/report/3.3.0/schema.json",
        "themeCollection": {
            "baseTheme": {"name": "Fluent2-CY26SU10", "reportVersionAtImport": version_import, "type": "SharedResources"},
            "customTheme": {"name": "P-Sectores", "reportVersionAtImport": version_import, "type": "RegisteredResources"},
        },
        "objects": {
            "section": [{"properties": {"verticalAlignment": lit("'Top'")}}],
            "outspacePane": [{"properties": {"expanded": lit("false")}}],
        },
        "resourcePackages": [
            {"name": "SharedResources", "type": "SharedResources", "items": [
                {"name": "Fluent2-CY26SU10", "path": "BaseThemes/Fluent2-CY26SU10.json", "type": "BaseTheme"}]},
            {"name": "RegisteredResources", "type": "RegisteredResources", "items": [
                {"name": "P-Sectores.json", "path": "P-Sectores.json", "type": "CustomTheme"}]},
        ],
        "settings": {
            "useStylableVisualContainerHeader": True,
            "exportDataMode": "AllowSummarized",
            "defaultDrillFilterOtherVisuals": True,
            "allowChangeFilterTypes": True,
            "useEnhancedTooltips": True,
            "useDefaultAggregateDisplayName": True,
        },
    })
    escribir_json(REPORT / "definition" / "version.json", {
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/versionMetadata/1.0.0/schema.json",
        "version": "2.0.0",
    })
    escribir_json(REPORT / "StaticResources" / "RegisteredResources" / "P-Sectores.json", {
        "name": "P-Sectores",
        "dataColors": PALETA,
        "background": COLOR_FONDO,
        "foreground": COLOR_TEXTO,
        "tableAccent": COLOR_GANADERIA,
    })
    constructores = {"P1": pagina_1, "P2": pagina_2, "P3": pagina_3, "P4": pagina_4, "P5": pagina_5, "P6": pagina_6}
    orden = []
    for clave, nombre in PAGINAS:
        nombre_pagina = hid("pagina", clave)
        orden.append(nombre_pagina)
        base = REPORT / "definition" / "pages" / nombre_pagina
        escribir_json(base / "page.json", pagina_json(clave, nombre))
        for v in constructores[clave](textos):
            escribir_json(base / "visuals" / v["name"] / "visual.json", v)
    escribir_json(REPORT / "definition" / "pages" / "pages.json", {
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/pagesMetadata/1.1.0/schema.json",
        "pageOrder": orden,
        "activePageName": orden[0],
    })
    escribir_json(RAIZ_PBIP / f"{NOMBRE}.pbip", {
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/pbip/pbipProperties/1.0.0/schema.json",
        "version": "1.0",
        "artifacts": [{"report": {"path": f"{NOMBRE}.Report"}}],
        "settings": {"enableAutoRecovery": True},
    })


# ----------------------------------------------------------------------------------------------
# MEDIDAS.txt y TEXTOS.md
# ----------------------------------------------------------------------------------------------
def generar_medidas_txt():
    lineas = [
        "MEDIDAS Y COLUMNA CALCULADA DEL MODELO P-Sectores",
        "=================================================",
        "Generado por src/generar_pbip.py. Origen de datos: PostgreSQL (modo Importar), parámetros ServidorPG y BasePG,",
        "consultas con Value.NativeQuery y ::float8 en toda columna decimal. Sin credenciales en los archivos.",
        "Tabla 'Cálculo' (desconectada): dos filas, Principal y Control (selector de la página 4).",
        "",
        "COLUMNA CALCULADA",
        "-----------------",
        "Nombre: nombre_corto",
        "Tabla: dim_rama",
        "Expresión DAX: " + NOMBRE_CORTO_DAX,
        "Formato: texto",
        "Páginas: 1, 2, 3, 5 (nombre de la rama en ejes, leyendas, segmentador y tabla)",
        "",
        "MEDIDAS (tabla Medidas, carpeta Medidas)",
        "----------------------------------------",
    ]
    for nombre, expr, formato, legible, paginas, descripcion in MEDIDAS:
        lineas += [
            f"Nombre: {nombre}",
            "Tabla: Medidas",
            f"Expresión DAX: {expr}",
            f"Formato: {legible} (formatString {formato})",
            f"Páginas: {paginas}",
            f"Descripción: {descripcion}",
            "",
        ]
    escribir(DASHBOARD / "MEDIDAS.txt", "\n".join(lineas))


def generar_textos_md(textos):
    lineas = [
        "# Textos del dashboard (aprobados por Diego el 2026-11-23)",
        "",
        "Copia literal de la sección 4 de `RED NEURONAL/P-Sectores/prompts/fase-4a.txt`, una sección por página y en el mismo orden.",
        "",
    ]
    for clave, nombre in PAGINAS:
        lineas += [f"## {clave}. {nombre}", ""]
        for etiqueta, valor in textos[clave].items():
            lineas += [f"**{etiqueta}:** {valor}", ""]
    escribir(DASHBOARD / "TEXTOS.md", "\n".join(lineas))


# Corrección 3: líneas de la sección 1.5 que cambian (S4), regla nueva de 1.4 y pie (S5).
AJUSTES_GUIA = {
    "    Selector Período ......................... 24, 126, 880, 40":
        "    Selector Período ......................... 24, 126, 880, 60",
    '    Encabezados de columna (3 cuadros de texto, 20 de alto, y = 178): "Cambio total" (x 24),':
        '    Encabezados de columna (3 cuadros de texto, 20 de alto, y = 194): "Cambio total" (x 24),',
    "    Tarjetas 3 x 3, ancho 280, alto 76, x = 24 / 324 / 624, y = 202 / 290 / 378":
        "    Tarjetas 3 x 3, ancho 280, alto 80, x = 24 / 324 / 624, y = 218 / 306 / 394",
    "    Barras horizontales apiladas ............. 24, 470, 880, 226":
        "    Barras horizontales apiladas ............. 24, 490, 880, 206",
    "    Selector Rama ............................ 24, 126, 592, 70":
        "    Selector Rama ............................ 24, 126, 592, 80",
    "    Tarjeta Años con precio dominante ........ 632, 126, 272, 70":
        "    Tarjeta Años con precio dominante ........ 632, 126, 272, 80",
    "    Gráfico combinado ........................ 24, 212, 880, 290":
        "    Gráfico combinado ........................ 24, 222, 880, 250",
    "    Tabla de períodos ........................ 24, 518, 880, 178":
        "    Tabla de períodos ........................ 24, 488, 880, 208",
    "    Selector Cálculo ......................... 24, 126, 280, 70":
        "    Selector Cálculo ......................... 24, 126, 280, 80",
    "    Tarjetas (3), ancho 184, alto 70 ......... x = 320 / 520 / 720, y = 126":
        "    Tarjetas (3), ancho 184, alto 80 ......... x = 320 / 520 / 720, y = 126",
    "    Gráfico combinado (barras + línea) ....... 24, 212, 880, 300":
        "    Gráfico combinado (barras + línea) ....... 24, 222, 880, 230",
    "    Líneas de aporte acumulado (NUEVO) ....... 24, 528, 880, 168":
        "    Líneas de aporte acumulado (NUEVO) ....... 24, 468, 880, 228",
}
REGLA_ANTERIOR = "  - Sin barras de desplazamiento visibles en títulos ni cuadros."
REGLA_NUEVA = "  - Sin subtítulo automático en gráficos ni tablas; eje de años de 2010 (o 2011) a 2025."
PIE_GUIA = "Ajustes del 2026-11-24 tras la revisión en Power BI Desktop (corrección 3)."


def generar_guia_diseno():
    """dashboard/GUIA_DISENO.md: la sección 1 completa de fase-4a-correccion2.txt, copiada literalmente (en un bloque
    de código para conservar la alineación)."""
    lineas = PROMPT_GUIA.read_text(encoding="utf-8").splitlines()
    ini = next(i for i, l in enumerate(lineas) if l.startswith("1. GUÍA DE DISEÑO"))
    fin = next(i for i, l in enumerate(lineas) if l.startswith("2. ARREGLOS TÉCNICOS")) - 1  # línea de "====="
    seccion = lineas[ini:fin]
    while seccion and not seccion[-1].strip():
        seccion.pop()
    # Corrección 3 (S4 y S5): nuevas posiciones y una regla nueva; cada línea original debe existir exactamente una vez.
    for vieja, nueva in AJUSTES_GUIA.items():
        assert seccion.count(vieja) == 1, f"línea de la guía no encontrada: {vieja!r}"
        seccion[seccion.index(vieja)] = nueva
    i = seccion.index(REGLA_ANTERIOR)
    seccion.insert(i + 1, REGLA_NUEVA)
    escribir(DASHBOARD / "GUIA_DISENO.md", "\n".join([
        "# Guía de diseño del dashboard (aprobada por Diego el 2026-11-24)",
        "",
        "Copia de la sección 1 de `RED NEURONAL/P-Sectores/prompts/fase-4a-correccion2.txt`, con los ajustes de la corrección 3 "
        "(`fase-4a-correccion3.txt`, S4 y S5). "
        "El generador (`src/generar_pbip.py`) la aplica y el verificador (`src/verificar_pbip.py`) la comprueba.",
        "",
        "```text",
        *seccion,
        "```",
        "",
        PIE_GUIA,
        "",
    ]))


def main():
    textos = leer_textos()
    generar_modelo()
    generar_informe(textos)
    generar_medidas_txt()
    generar_textos_md(textos)
    generar_guia_diseno()
    n_visuales = len(list((REPORT / "definition" / "pages").rglob("visual.json")))
    print(f"Proyecto generado en {RAIZ_PBIP.relative_to(PROYECTO)}: 6 páginas, {n_visuales} visuales, "
          f"{len(TABLAS) + 2} tablas, {len(MEDIDAS)} medidas")


if __name__ == "__main__":
    main()
