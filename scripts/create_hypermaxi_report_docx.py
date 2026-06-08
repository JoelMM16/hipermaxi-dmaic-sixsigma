from html import escape
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile
import math
import struct
import zlib


OUT = Path("Informe_Hipermaxi_DMAIC.docx")


def xml(text):
    return escape(str(text), quote=False)


class Canvas:
    def __init__(self, width, height, bg=(255, 255, 255)):
        self.w = width
        self.h = height
        self.pixels = [bg] * (width * height)

    def set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.pixels[y * self.w + x] = color

    def rect(self, x1, y1, x2, y2, color):
        x1, x2 = sorted((max(0, x1), min(self.w - 1, x2)))
        y1, y2 = sorted((max(0, y1), min(self.h - 1, y2)))
        for y in range(y1, y2 + 1):
            base = y * self.w
            for x in range(x1, x2 + 1):
                self.pixels[base + x] = color

    def line(self, x1, y1, x2, y2, color):
        dx = abs(x2 - x1)
        dy = -abs(y2 - y1)
        sx = 1 if x1 < x2 else -1
        sy = 1 if y1 < y2 else -1
        err = dx + dy
        while True:
            self.set(x1, y1, color)
            if x1 == x2 and y1 == y2:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x1 += sx
            if e2 <= dx:
                err += dx
                y1 += sy

    def polyline(self, points, color):
        for a, b in zip(points, points[1:]):
            self.line(a[0], a[1], b[0], b[1], color)

    def png(self):
        raw = bytearray()
        for y in range(self.h):
            raw.append(0)
            for x in range(self.w):
                raw.extend(self.pixels[y * self.w + x])

        def chunk(kind, data):
            return (
                struct.pack(">I", len(data))
                + kind
                + data
                + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
            )

        return (
            b"\x89PNG\r\n\x1a\n"
            + chunk(b"IHDR", struct.pack(">IIBBBBB", self.w, self.h, 8, 2, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b"")
        )


def bar_chart(before, after):
    c = Canvas(900, 430)
    dark = (30, 41, 59)
    grid = (226, 232, 240)
    red = (220, 38, 38)
    green = (22, 163, 74)
    left, right, top, bottom = 80, 850, 40, 350
    maxv = max(max(before), max(after)) * 1.12
    for i in range(6):
        y = int(bottom - (bottom - top) * i / 5)
        c.line(left, y, right, y, grid)
    c.line(left, top, left, bottom, dark)
    c.line(left, bottom, right, bottom, dark)
    groups = len(before)
    step = (right - left) / groups
    for i, (b, a) in enumerate(zip(before, after)):
        x = int(left + i * step + 18)
        bw = int(step * 0.28)
        hb = int((bottom - top) * b / maxv)
        ha = int((bottom - top) * a / maxv)
        c.rect(x, bottom - hb, x + bw, bottom, red)
        c.rect(x + bw + 8, bottom - ha, x + bw * 2 + 8, bottom, green)
    c.rect(80, 380, 105, 400, red)
    c.rect(230, 380, 255, 400, green)
    return c.png()


def pareto_chart(values):
    c = Canvas(900, 430)
    dark = (30, 41, 59)
    grid = (226, 232, 240)
    blue = (37, 99, 235)
    red = (220, 38, 38)
    green = (22, 163, 74)
    left, right, top, bottom = 80, 850, 40, 350
    maxv = max(values) * 1.15
    total = sum(values)
    acc = 0
    points = []
    for i in range(6):
        y = int(bottom - (bottom - top) * i / 5)
        c.line(left, y, right, y, grid)
    c.line(left, top, left, bottom, dark)
    c.line(left, bottom, right, bottom, dark)
    step = (right - left) / len(values)
    for i, v in enumerate(values):
        x = int(left + i * step + step * 0.18)
        bw = int(step * 0.52)
        h = int((bottom - top) * v / maxv)
        c.rect(x, bottom - h, x + bw, bottom, blue)
        acc += v
        py = int(bottom - (bottom - top) * (acc / total))
        px = int(x + bw / 2)
        points.append((px, py))
    c.polyline(points, red)
    y80 = int(bottom - (bottom - top) * 0.8)
    for x in range(left, right, 18):
        c.line(x, y80, min(x + 9, right), y80, green)
    return c.png()


def control_chart(before, after):
    c = Canvas(900, 430)
    dark = (30, 41, 59)
    grid = (226, 232, 240)
    red = (220, 38, 38)
    green = (22, 163, 74)
    blue = (37, 99, 235)
    left, right, top, bottom = 80, 850, 40, 350
    values = before + after
    maxv = max(values) * 1.12
    minv = min(values) * 0.65
    for i in range(6):
        y = int(bottom - (bottom - top) * i / 5)
        c.line(left, y, right, y, grid)
    c.line(left, top, left, bottom, dark)
    c.line(left, bottom, right, bottom, dark)

    def map_points(series, start, end):
        pts = []
        step = (end - start) / (len(series) - 1)
        for i, v in enumerate(series):
            x = int(start + i * step)
            y = int(bottom - (bottom - top) * ((v - minv) / (maxv - minv)))
            pts.append((x, y))
        return pts

    before_pts = map_points(before, left + 10, int((left + right) / 2) - 25)
    after_pts = map_points(after, int((left + right) / 2) + 25, right - 10)
    c.polyline(before_pts, red)
    c.polyline(after_pts, green)
    center = sum(values) / len(values)
    cy = int(bottom - (bottom - top) * ((center - minv) / (maxv - minv)))
    for x in range(left, right, 20):
        c.line(x, cy, min(x + 12, right), cy, blue)
    for x, y in before_pts + after_pts:
        c.rect(x - 4, y - 4, x + 4, y + 4, dark)
    return c.png()


def r(text, bold=False, color=None, size=None):
    props = []
    if bold:
        props.append("<w:b/>")
    if color:
        props.append(f'<w:color w:val="{color}"/>')
    if size:
        props.append(f'<w:sz w:val="{size}"/><w:szCs w:val="{size}"/>')
    rpr = f"<w:rPr>{''.join(props)}</w:rPr>" if props else ""
    return f'<w:r>{rpr}<w:t xml:space="preserve">{xml(text)}</w:t></w:r>'


def p(text="", style=None, num_id=None, bold=False, color=None, keep_next=False):
    ppr = []
    if style:
        ppr.append(f'<w:pStyle w:val="{style}"/>')
    if keep_next:
        ppr.append("<w:keepNext/>")
    if num_id:
        ppr.append(f'<w:numPr><w:ilvl w:val="0"/><w:numId w:val="{num_id}"/></w:numPr>')
    ppr_xml = f"<w:pPr>{''.join(ppr)}</w:pPr>" if ppr else ""
    return f"<w:p>{ppr_xml}{r(text, bold=bold, color=color)}</w:p>"


def rp(parts, style=None):
    ppr = f'<w:pPr><w:pStyle w:val="{style}"/></w:pPr>' if style else ""
    return "<w:p>" + ppr + "".join(r(text, **fmt) for text, fmt in parts) + "</w:p>"


def cell(text, width, fill=None, bold=False):
    fill_xml = f'<w:shd w:fill="{fill}"/>' if fill else ""
    return (
        "<w:tc>"
        f'<w:tcPr><w:tcW w:w="{width}" w:type="dxa"/>{fill_xml}'
        '<w:tcMar><w:top w:w="100" w:type="dxa"/><w:left w:w="130" w:type="dxa"/>'
        '<w:bottom w:w="100" w:type="dxa"/><w:right w:w="130" w:type="dxa"/></w:tcMar></w:tcPr>'
        f"{p(text, bold=bold)}"
        "</w:tc>"
    )


def table(rows, widths):
    grid = "".join(f'<w:gridCol w:w="{w}"/>' for w in widths)
    out = [
        '<w:tbl><w:tblPr><w:tblW w:w="9360" w:type="dxa"/><w:tblInd w:w="120" w:type="dxa"/>'
        '<w:tblBorders><w:top w:val="single" w:sz="4" w:color="D9E2EF"/>'
        '<w:left w:val="single" w:sz="4" w:color="D9E2EF"/><w:bottom w:val="single" w:sz="4" w:color="D9E2EF"/>'
        '<w:right w:val="single" w:sz="4" w:color="D9E2EF"/><w:insideH w:val="single" w:sz="4" w:color="D9E2EF"/>'
        '<w:insideV w:val="single" w:sz="4" w:color="D9E2EF"/></w:tblBorders></w:tblPr><w:tblGrid>',
        grid,
        "</w:tblGrid>",
    ]
    for i, row in enumerate(rows):
        out.append("<w:tr>")
        for value, width in zip(row, widths):
            out.append(cell(value, width, fill="EEF4FF" if i == 0 else None, bold=i == 0))
        out.append("</w:tr>")
    out.append("</w:tbl>")
    return "".join(out)


def image(rel_id, name, width_emu=5486400, height_emu=2621280):
    return f"""
<w:p><w:pPr><w:jc w:val="center"/></w:pPr><w:r><w:drawing>
<wp:inline xmlns:wp="http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing" distT="0" distB="0" distL="0" distR="0">
<wp:extent cx="{width_emu}" cy="{height_emu}"/><wp:effectExtent l="0" t="0" r="0" b="0"/>
<wp:docPr id="{rel_id[3:]}" name="{xml(name)}"/><wp:cNvGraphicFramePr/>
<a:graphic xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main">
<a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/picture">
<pic:pic xmlns:pic="http://schemas.openxmlformats.org/drawingml/2006/picture">
<pic:nvPicPr><pic:cNvPr id="0" name="{xml(name)}"/><pic:cNvPicPr/></pic:nvPicPr>
<pic:blipFill><a:blip xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" r:embed="{rel_id}"/><a:stretch><a:fillRect/></a:stretch></pic:blipFill>
<pic:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="{width_emu}" cy="{height_emu}"/></a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom></pic:spPr>
</pic:pic></a:graphicData></a:graphic></wp:inline></w:drawing></w:r></w:p>
"""


def page_break():
    return '<w:p><w:r><w:br w:type="page"/></w:r></w:p>'


metric_rows = [
    ["Indicador", "Antes", "Despues", "Interpretacion"],
    ["Total de consultas", "437", "115", "Reduccion de demanda operativa"],
    ["Consultas repetitivas", "220", "48", "Menor saturacion del soporte"],
    ["Tiempo promedio", "30.4 min", "9.6 min", "Atencion mas rapida"],
    ["Casos resueltos", "66.6%", "90.4%", "Mayor cierre sin derivacion"],
    ["DPMO", "211.098", "150.000", "Menos defectos por millon"],
    ["Nivel Sigma", "2 sigma", "3 sigma", "Mejora de calidad del proceso"],
]

dmaic_rows = [
    ["Fase", "Contenido en la app", "Finalidad"],
    ["Definir", "Problema, alcance, SIPOC, VOC y CTQ", "Delimitar el problema de soporte a proveedores"],
    ["Medir", "Hoja de datos, DPMO, sigma y estadistica descriptiva", "Cuantificar la situacion antes y despues"],
    ["Analizar", "Pareto, Ishikawa, dispersion, histograma, estratificacion y control", "Encontrar causas vitales y variabilidad"],
    ["Mejorar", "Asistente Virtual para Proveedores y flujo mejorado", "Reducir consultas repetitivas y tiempos"],
    ["Controlar", "KPIs, SLA, DPMO y graficos de control", "Sostener la mejora en el tiempo"],
]

body = []
body.append(p("Informe del Proyecto", "Title"))
body.append(p("Plataforma Lean Six Sigma para demostrar el impacto del Asistente Virtual para Proveedores en Hipermaxi", "Subtitle"))
body.append(p("Analisis Antes vs Despues | Enfoque DMAIC | Control Estadistico de Procesos", "Meta"))
body.append(p(""))
body.append(rp([
    ("Resumen ejecutivo. ", {"bold": True, "color": "1F4D78"}),
    ("Este informe presenta una plataforma web desarrollada para medir, analizar y demostrar estadisticamente el impacto de una solucion tecnologica en los procesos de soporte a proveedores de Hipermaxi. La solucion propuesta es un Asistente Virtual para Proveedores; sin embargo, el valor principal de la aplicacion es demostrar la mejora mediante Lean Six Sigma, DPMO, nivel Sigma, estadistica descriptiva y herramientas basicas de calidad.", {}),
], "Callout"))

body.append(p("1. Planteamiento del problema", "Heading1"))
body.append(p("Hipermaxi enfrenta consultas repetitivas de proveedores, sobrecarga del equipo de soporte, dependencia de WhatsApp, correos y llamadas, falta de trazabilidad, demoras en tiempos de respuesta y errores operativos recurrentes. Estos problemas afectan especialmente a cinco procesos: solicitud de credenciales, activacion de codigo proveedor, facturacion, registro de productos y avisos de despacho.", num_id=None))
body.append(p("El proyecto no corresponde a una aplicacion generica de Lean Six Sigma, ni a un chatbot, ni a un CRM. La plataforma se enfoca en medir el desempeno del proceso antes y despues de implementar una mejora tecnologica.", num_id=None))

body.append(p("2. Objetivo del proyecto", "Heading1"))
for item in [
    "Comparar el comportamiento del proceso antes y despues de la implementacion del Asistente Virtual para Proveedores.",
    "Cuantificar defectos, consultas repetitivas, tiempo promedio de atencion, casos resueltos, casos derivados, DPMO y nivel Sigma.",
    "Aplicar la metodologia DMAIC para organizar el analisis y justificar la propuesta de mejora.",
    "Presentar visualmente los resultados mediante un dashboard profesional y herramientas estadisticas."
]:
    body.append(p(item, num_id=1))

body.append(p("3. Dashboard principal: comparacion Antes vs Despues", "Heading1"))
body.append(p("El dashboard muestra inmediatamente los indicadores criticos del proceso. Su objetivo es que el docente pueda observar en pocos segundos si la mejora tuvo impacto real y como se refleja ese impacto en indicadores de calidad.", num_id=None))
body.append(table(metric_rows, [2300, 1500, 1500, 4060]))
body.append(p("Grafica 1. Comparacion de indicadores normalizados Antes vs Despues.", "Caption"))
body.append(image("rId3", "Comparacion Antes vs Despues"))
body.append(p("La lectura principal es que la solucion reduce consultas repetitivas y tiempo de atencion, mientras mejora la resolucion de casos y el nivel de calidad del proceso.", "Callout"))

body.append(page_break())
body.append(p("4. Metodologia DMAIC aplicada", "Heading1"))
body.append(p("La aplicacion divide el analisis en las cinco fases DMAIC de Six Sigma. Esta estructura permite pasar de la identificacion del problema a la medicion, el analisis de causas, la mejora y el control del proceso.", num_id=None))
body.append(table(dmaic_rows, [1300, 3900, 4160]))

body.append(p("4.1 Definir", "Heading2"))
body.append(p("En esta fase se presenta el problema de negocio, el objetivo, el alcance, el SIPOC, la voz del proveedor y los CTQ. El alcance se limita al soporte a proveedores de Hipermaxi, especialmente en credenciales, activacion de codigo, facturacion, productos y AVD.", num_id=None))
for item in [
    "SIPOC: identifica proveedores, entradas, proceso, salidas y clientes internos.",
    "VOC: recoge necesidades del proveedor, como trazabilidad y respuesta rapida.",
    "CTQ: traduce esas necesidades en requisitos medibles, como menor tiempo de atencion y menor tasa de errores."
]:
    body.append(p(item, num_id=1))

body.append(p("4.2 Medir", "Heading2"))
body.append(p("La fase Medir utiliza una hoja de recoleccion de datos como fuente principal. Cada registro contiene fecha, proceso, categoria, tipo de incidencia, tiempo de atencion, estado, canal utilizado y si fue resuelto. Desde esta informacion se alimentan los graficos y calculos del sistema.", num_id=None))
for item in [
    "DPMO = (Defectos / (Unidades x Oportunidades)) x 1.000.000.",
    "Nivel Sigma estimado: permite interpretar si el proceso es deficiente, aceptable, bueno o excelente.",
    "Estadistica descriptiva: media, mediana, moda, varianza, desviacion estandar, rango, maximo y minimo."
]:
    body.append(p(item, num_id=1))

body.append(p("4.3 Analizar", "Heading2"))
body.append(p("En esta fase se aplican las siete herramientas basicas de calidad. La app no muestra graficos aislados; cada grafico ayuda a responder una pregunta del proceso y orientar la mejora.", num_id=None))
body.append(p("Grafica 2. Pareto de incidencias para identificar causas vitales.", "Caption"))
body.append(image("rId4", "Pareto de incidencias"))
body.append(p("El Pareto ordena las incidencias por frecuencia, calcula el porcentaje individual, el acumulado y marca la linea del 80%. Asi se identifican las causas vitales que deben priorizarse.", "Callout"))

body.append(p("Herramientas utilizadas en Analizar", "Heading3"))
for item in [
    "Hoja de recoleccion de datos: fuente base para los calculos.",
    "Pareto: identifica los problemas mas frecuentes.",
    "Ishikawa: organiza causas en Metodo, Mano de Obra, Maquinas, Materiales, Medicion y Medio Ambiente.",
    "Dispersion: compara cantidad de consultas con tiempo de atencion y calcula Pearson.",
    "Histograma: analiza la distribucion de tiempos usando Sturges.",
    "Estratificacion: separa defectos por proceso.",
    "Graficos de control: observan estabilidad, media, LSC y LIC."
]:
    body.append(p(item, num_id=1))

body.append(page_break())
body.append(p("4.4 Mejorar", "Heading2"))
body.append(p("La propuesta de mejora es la implementacion del Asistente Virtual para Proveedores. Esta solucion permite responder consultas frecuentes, estandarizar informacion, reducir dependencia de canales informales y mejorar trazabilidad. La app demuestra que la mejora reduce defectos y tiempos, en lugar de limitarse a mostrar un chatbot.", num_id=None))
for item in [
    "Ingreso unico de solicitudes.",
    "Clasificacion automatica por proceso y categoria.",
    "Respuesta estandar para consultas repetitivas.",
    "Validacion previa de datos en facturacion, productos y AVD.",
    "Seguimiento con codigo y estado visible.",
    "Cierre con KPI para control posterior."
]:
    body.append(p(item, num_id=1))

body.append(p("4.5 Controlar", "Heading2"))
body.append(p("La fase Controlar define indicadores de seguimiento para sostener la mejora. Se monitorean SLA, DPMO, nivel Sigma, trazabilidad y estabilidad del tiempo de atencion.", num_id=None))
body.append(p("Grafica 3. Control estadistico del tiempo promedio antes y despues.", "Caption"))
body.append(image("rId5", "Grafico de control"))
body.append(p("El grafico de control permite observar si el proceso se mantiene dentro de limites esperados. Despues de la mejora, el tiempo promedio se concentra en valores mas bajos y el proceso muestra mayor estabilidad.", "Callout"))

body.append(p("5. Interpretacion de resultados", "Heading1"))
for item in [
    "La reduccion de consultas repetitivas indica que el proveedor recibe informacion sin recurrir varias veces al soporte.",
    "La disminucion del tiempo promedio evidencia una mejora directa en la eficiencia del proceso.",
    "El aumento de casos resueltos demuestra mayor capacidad de cierre sin derivacion.",
    "La reduccion del DPMO significa menos defectos por millon de oportunidades.",
    "La mejora del nivel Sigma muestra que el proceso avanza hacia un desempeno mas controlado y aceptable."
]:
    body.append(p(item, num_id=1))

body.append(p("6. Conclusion", "Heading1"))
body.append(p("La plataforma desarrollada permite demostrar que el Asistente Virtual para Proveedores genera una mejora medible en el soporte de Hipermaxi. El proyecto aplica Lean Six Sigma de forma practica, comparando datos antes y despues, calculando indicadores de calidad y usando herramientas estadisticas para identificar causas, justificar la mejora y controlar los resultados.", num_id=None))
body.append(p("En conclusion, la aplicacion convierte una propuesta tecnologica en evidencia cuantitativa: reduce consultas repetitivas, mejora tiempos de atencion, incrementa trazabilidad, disminuye defectos y eleva el nivel de calidad del proceso.", "Callout"))

body.append(p("7. Recomendaciones finales", "Heading1"))
for item in [
    "Mantener la medicion semanal de DPMO y nivel Sigma.",
    "Actualizar la base de conocimiento del Asistente Virtual segun las incidencias mas frecuentes.",
    "Revisar periodicamente los procesos con mayor participacion de defectos.",
    "Usar el grafico de control para detectar variaciones antes de que se conviertan en problemas mayores.",
    "Complementar la solucion con capacitacion interna y estandarizacion documental."
]:
    body.append(p(item, num_id=1))


sect_pr = '<w:sectPr><w:pgSz w:w="12240" w:h="15840"/><w:pgMar w:top="1440" w:right="1440" w:bottom="1440" w:left="1440" w:header="708" w:footer="708" w:gutter="0"/></w:sectPr>'

document_xml = (
    '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
    '<w:document xmlns:wpc="http://schemas.microsoft.com/office/word/2010/wordprocessingCanvas" '
    'xmlns:mc="http://schemas.openxmlformats.org/markup-compatibility/2006" '
    'xmlns:o="urn:schemas-microsoft-com:office:office" '
    'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" '
    'xmlns:m="http://schemas.openxmlformats.org/officeDocument/2006/math" '
    'xmlns:v="urn:schemas-microsoft-com:vml" '
    'xmlns:wp14="http://schemas.microsoft.com/office/word/2010/wordprocessingDrawing" '
    'xmlns:wp="http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing" '
    'xmlns:w10="urn:schemas-microsoft-com:office:word" '
    'xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" '
    'xmlns:w14="http://schemas.microsoft.com/office/word/2010/wordml" '
    'xmlns:wpg="http://schemas.microsoft.com/office/word/2010/wordprocessingGroup" '
    'xmlns:wpi="http://schemas.microsoft.com/office/word/2010/wordprocessingInk" '
    'xmlns:wne="http://schemas.microsoft.com/office/word/2006/wordml" '
    'xmlns:wps="http://schemas.microsoft.com/office/word/2010/wordprocessingShape" '
    'mc:Ignorable="w14 wp14"><w:body>'
    + "".join(body)
    + sect_pr
    + "</w:body></w:document>"
)

styles_xml = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:styles xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
<w:docDefaults><w:rPrDefault><w:rPr><w:rFonts w:ascii="Calibri" w:hAnsi="Calibri"/><w:sz w:val="22"/></w:rPr></w:rPrDefault><w:pPrDefault><w:pPr><w:spacing w:after="120" w:line="280" w:lineRule="auto"/></w:pPr></w:pPrDefault></w:docDefaults>
<w:style w:type="paragraph" w:default="1" w:styleId="Normal"><w:name w:val="Normal"/><w:qFormat/><w:pPr><w:spacing w:after="120" w:line="280" w:lineRule="auto"/></w:pPr><w:rPr><w:rFonts w:ascii="Calibri" w:hAnsi="Calibri"/><w:sz w:val="22"/><w:color w:val="1F2937"/></w:rPr></w:style>
<w:style w:type="paragraph" w:styleId="Title"><w:name w:val="Title"/><w:basedOn w:val="Normal"/><w:qFormat/><w:pPr><w:spacing w:before="0" w:after="100"/></w:pPr><w:rPr><w:b/><w:sz w:val="52"/><w:color w:val="0B2545"/></w:rPr></w:style>
<w:style w:type="paragraph" w:styleId="Subtitle"><w:name w:val="Subtitle"/><w:basedOn w:val="Normal"/><w:qFormat/><w:pPr><w:spacing w:after="120"/></w:pPr><w:rPr><w:sz w:val="25"/><w:color w:val="475569"/></w:rPr></w:style>
<w:style w:type="paragraph" w:styleId="Meta"><w:name w:val="Meta"/><w:basedOn w:val="Normal"/><w:qFormat/><w:pPr><w:spacing w:after="240"/></w:pPr><w:rPr><w:b/><w:sz w:val="21"/><w:color w:val="2563EB"/></w:rPr></w:style>
<w:style w:type="paragraph" w:styleId="Heading1"><w:name w:val="heading 1"/><w:basedOn w:val="Normal"/><w:qFormat/><w:pPr><w:keepNext/><w:spacing w:before="280" w:after="120"/></w:pPr><w:rPr><w:b/><w:sz w:val="32"/><w:color w:val="2E74B5"/></w:rPr></w:style>
<w:style w:type="paragraph" w:styleId="Heading2"><w:name w:val="heading 2"/><w:basedOn w:val="Normal"/><w:qFormat/><w:pPr><w:keepNext/><w:spacing w:before="200" w:after="100"/></w:pPr><w:rPr><w:b/><w:sz w:val="26"/><w:color w:val="2E74B5"/></w:rPr></w:style>
<w:style w:type="paragraph" w:styleId="Heading3"><w:name w:val="heading 3"/><w:basedOn w:val="Normal"/><w:qFormat/><w:pPr><w:keepNext/><w:spacing w:before="120" w:after="80"/></w:pPr><w:rPr><w:b/><w:sz w:val="24"/><w:color w:val="1F4D78"/></w:rPr></w:style>
<w:style w:type="paragraph" w:styleId="Caption"><w:name w:val="Caption"/><w:basedOn w:val="Normal"/><w:qFormat/><w:pPr><w:spacing w:before="120" w:after="80"/></w:pPr><w:rPr><w:b/><w:sz w:val="20"/><w:color w:val="475569"/></w:rPr></w:style>
<w:style w:type="paragraph" w:styleId="Callout"><w:name w:val="Callout"/><w:basedOn w:val="Normal"/><w:qFormat/><w:pPr><w:spacing w:before="80" w:after="160"/><w:ind w:left="180" w:right="180"/><w:pBdr><w:left w:val="single" w:sz="18" w:space="8" w:color="2563EB"/></w:pBdr><w:shd w:fill="F4F7FB"/></w:pPr><w:rPr><w:color w:val="1F2937"/></w:rPr></w:style>
</w:styles>"""

numbering_xml = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:numbering xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
<w:abstractNum w:abstractNumId="0"><w:multiLevelType w:val="singleLevel"/><w:lvl w:ilvl="0"><w:start w:val="1"/><w:numFmt w:val="bullet"/><w:lvlText w:val="•"/><w:lvlJc w:val="left"/><w:pPr><w:tabs><w:tab w:val="num" w:pos="720"/></w:tabs><w:ind w:left="720" w:hanging="360"/></w:pPr><w:rPr><w:rFonts w:ascii="Symbol" w:hAnsi="Symbol" w:hint="default"/></w:rPr></w:lvl></w:abstractNum>
<w:num w:numId="1"><w:abstractNumId w:val="0"/></w:num>
</w:numbering>"""

content_types = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
<Default Extension="xml" ContentType="application/xml"/>
<Default Extension="png" ContentType="image/png"/>
<Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>
<Override PartName="/word/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.styles+xml"/>
<Override PartName="/word/numbering.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.numbering+xml"/>
<Override PartName="/docProps/core.xml" ContentType="application/vnd.openxmlformats-package.core-properties+xml"/>
<Override PartName="/docProps/app.xml" ContentType="application/vnd.openxmlformats-officedocument.extended-properties+xml"/>
</Types>"""

rels = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/>
</Relationships>"""

doc_rels = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>
<Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/numbering" Target="numbering.xml"/>
<Relationship Id="rId3" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" Target="media/chart_comparison.png"/>
<Relationship Id="rId4" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" Target="media/chart_pareto.png"/>
<Relationship Id="rId5" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" Target="media/chart_control.png"/>
</Relationships>"""

core = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<cp:coreProperties xmlns:cp="http://schemas.openxmlformats.org/package/2006/metadata/core-properties" xmlns:dc="http://purl.org/dc/elements/1.1/" xmlns:dcterms="http://purl.org/dc/terms/" xmlns:dcmitype="http://purl.org/dc/dcmitype/" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"><dc:title>Informe Hipermaxi DMAIC</dc:title><dc:creator>Codex</dc:creator><cp:lastModifiedBy>Codex</cp:lastModifiedBy></cp:coreProperties>"""
app = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Properties xmlns="http://schemas.openxmlformats.org/officeDocument/2006/extended-properties" xmlns:vt="http://schemas.openxmlformats.org/officeDocument/2006/docPropsVTypes"><Application>Codex</Application></Properties>"""

comparison_png = bar_chart([100, 100, 100, 66, 100], [26, 22, 32, 90, 71])
pareto_png = pareto_chart([62, 56, 47, 45, 44, 41, 39, 38, 34, 31])
control_png = control_chart([30, 29, 31, 28, 26, 25, 23], [15, 13, 12, 10, 9, 8, 7])

with ZipFile(OUT, "w", ZIP_DEFLATED) as docx:
    docx.writestr("[Content_Types].xml", content_types)
    docx.writestr("_rels/.rels", rels)
    docx.writestr("word/document.xml", document_xml)
    docx.writestr("word/styles.xml", styles_xml)
    docx.writestr("word/numbering.xml", numbering_xml)
    docx.writestr("word/_rels/document.xml.rels", doc_rels)
    docx.writestr("word/media/chart_comparison.png", comparison_png)
    docx.writestr("word/media/chart_pareto.png", pareto_png)
    docx.writestr("word/media/chart_control.png", control_png)
    docx.writestr("docProps/core.xml", core)
    docx.writestr("docProps/app.xml", app)

print(OUT.resolve())
