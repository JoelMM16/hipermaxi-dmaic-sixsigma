from html import escape
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile


OUT = Path("Guion_Video_Hipermaxi_DMAIC.docx")


def t(text):
    return escape(text, quote=False)


def run(text, bold=False, color=None, size=None):
    props = []
    if bold:
        props.append("<w:b/>")
    if color:
        props.append(f'<w:color w:val="{color}"/>')
    if size:
        props.append(f'<w:sz w:val="{size}"/><w:szCs w:val="{size}"/>')
    rpr = f"<w:rPr>{''.join(props)}</w:rPr>" if props else ""
    return f"<w:r>{rpr}<w:t xml:space=\"preserve\">{t(text)}</w:t></w:r>"


def paragraph(text="", style=None, bold=False, color=None, size=None, num_id=None, ilvl=0, keep_next=False):
    ppr = []
    if style:
        ppr.append(f'<w:pStyle w:val="{style}"/>')
    if num_id is not None:
        ppr.append(f'<w:numPr><w:ilvl w:val="{ilvl}"/><w:numId w:val="{num_id}"/></w:numPr>')
    if keep_next:
        ppr.append("<w:keepNext/>")
    ppr_xml = f"<w:pPr>{''.join(ppr)}</w:pPr>" if ppr else ""
    return f"<w:p>{ppr_xml}{run(text, bold=bold, color=color, size=size)}</w:p>"


def rich_paragraph(parts, style=None, keep_next=False):
    ppr = []
    if style:
        ppr.append(f'<w:pStyle w:val="{style}"/>')
    if keep_next:
        ppr.append("<w:keepNext/>")
    ppr_xml = f"<w:pPr>{''.join(ppr)}</w:pPr>" if ppr else ""
    return "<w:p>" + ppr_xml + "".join(run(text, **fmt) for text, fmt in parts) + "</w:p>"


def cell(content, width, fill=None, bold=False):
    fill_xml = f'<w:shd w:fill="{fill}"/>' if fill else ""
    return (
        "<w:tc>"
        f"<w:tcPr><w:tcW w:w=\"{width}\" w:type=\"dxa\"/>{fill_xml}"
        '<w:tcMar><w:top w:w="100" w:type="dxa"/><w:left w:w="140" w:type="dxa"/>'
        '<w:bottom w:w="100" w:type="dxa"/><w:right w:w="140" w:type="dxa"/></w:tcMar></w:tcPr>'
        f"{paragraph(content, bold=bold)}"
        "</w:tc>"
    )


def table(rows, widths):
    grid = "".join(f'<w:gridCol w:w="{w}"/>' for w in widths)
    xml = [
        '<w:tbl><w:tblPr><w:tblW w:w="9360" w:type="dxa"/>'
        '<w:tblInd w:w="120" w:type="dxa"/>'
        '<w:tblBorders><w:top w:val="single" w:sz="4" w:color="D9E2EF"/>'
        '<w:left w:val="single" w:sz="4" w:color="D9E2EF"/>'
        '<w:bottom w:val="single" w:sz="4" w:color="D9E2EF"/>'
        '<w:right w:val="single" w:sz="4" w:color="D9E2EF"/>'
        '<w:insideH w:val="single" w:sz="4" w:color="D9E2EF"/>'
        '<w:insideV w:val="single" w:sz="4" w:color="D9E2EF"/></w:tblBorders>'
        '</w:tblPr><w:tblGrid>',
        grid,
        "</w:tblGrid>",
    ]
    for index, row in enumerate(rows):
        xml.append("<w:tr>")
        for value, width in zip(row, widths):
            xml.append(cell(value, width, fill="EEF4FF" if index == 0 else None, bold=index == 0))
        xml.append("</w:tr>")
    xml.append("</w:tbl>")
    return "".join(xml)


def page_break():
    return '<w:p><w:r><w:br w:type="page"/></w:r></w:p>'


timeline_rows = [
    ["Tiempo", "Que mostrar en la app", "Mensaje principal"],
    ["0:00 - 0:35", "Dashboard principal", "Presentar el problema y explicar que la app mide el impacto de la solucion."],
    ["0:35 - 1:20", "Definir", "Mostrar problema, alcance, SIPOC, VOC y CTQ de soporte a proveedores."],
    ["1:20 - 2:05", "Medir", "Explicar la hoja de datos, metricas antes/despues, DPMO y estadistica descriptiva."],
    ["2:05 - 3:10", "Analizar", "Usar Pareto, Ishikawa, dispersion, histograma, estratificacion y control para encontrar causas."],
    ["3:10 - 3:55", "Mejorar", "Explicar que el Asistente Virtual es la mejora propuesta, no el centro de la app."],
    ["3:55 - 4:40", "Controlar", "Mostrar KPIs, limites de control y seguimiento para sostener la mejora."],
    ["4:40 - 5:00", "Cierre", "Concluir con reduccion de consultas, menor tiempo, mejor DPMO y mejor nivel Sigma."],
]

body = []
body.append(paragraph("Guion para video explicativo", style="Title"))
body.append(paragraph("Proyecto: Plataforma Lean Six Sigma para demostrar el impacto del Asistente Virtual para Proveedores en Hipermaxi", style="Subtitle"))
body.append(paragraph("Duracion objetivo: maximo 5 minutos | Tono: claro, conciso y profesional", style="Meta"))
body.append(paragraph(""))
body.append(rich_paragraph([
    ("Proposito del video: ", {"bold": True, "color": "1F4D78"}),
    ("presentar el problema operativo, explicar el analisis DMAIC realizado en la app y justificar la propuesta de mejora con indicadores estadisticos.", {}),
], style="Callout"))

body.append(paragraph("Estructura recomendada del video", style="Heading1", keep_next=True))
body.append(table(timeline_rows, [1500, 2700, 5160]))

body.append(paragraph("Guion narrado por secciones", style="Heading1"))
body.append(paragraph("0:00 - 0:35 | Introduccion y problema", style="Heading2", keep_next=True))
for item in [
    "Buenos dias/tardes, en este video presento mi plataforma de analisis Lean Six Sigma aplicada al proceso de soporte a proveedores de Hipermaxi.",
    "El problema principal es que los proveedores realizan consultas repetitivas por credenciales, activacion de codigo, facturacion, registro de productos y avisos de despacho.",
    "Antes de la mejora, el soporte dependia mucho de WhatsApp, correos y llamadas. Eso generaba sobrecarga, tiempos altos de respuesta, poca trazabilidad y errores operativos.",
    "La solucion propuesta es un Asistente Virtual para Proveedores, pero la app no se centra en mostrar un chatbot. La app se centra en medir y demostrar estadisticamente el impacto de esa solucion."
]:
    body.append(paragraph(item, num_id=2))

body.append(paragraph("Que mostrar: Dashboard principal", style="Heading3", keep_next=True))
for item in [
    "Mostrar los indicadores Antes vs Despues: consultas totales, consultas repetitivas, tiempo promedio, casos resueltos, DPMO y nivel Sigma.",
    "Remarcar que el tablero responde si realmente hubo mejora y cuanto mejoro el proceso."
]:
    body.append(paragraph(item, num_id=1))

body.append(paragraph("0:35 - 1:20 | Definir", style="Heading2", keep_next=True))
for item in [
    "En la fase Definir se delimita el problema de negocio. El alcance no es un CRM ni una mesa de ayuda generica, sino los procesos de soporte a proveedores.",
    "Los procesos considerados son: solicitud de credenciales, activacion de codigo proveedor, facturacion, registro de productos y avisos de despacho.",
    "Aqui se muestra el SIPOC para entender proveedores, entradas, proceso, salidas y clientes internos. Tambien se muestra la voz del proveedor y los CTQ, que son los requisitos criticos de calidad.",
    "Por ejemplo, un CTQ importante es reducir el tiempo de respuesta y asegurar trazabilidad en cada solicitud."
]:
    body.append(paragraph(item, num_id=2))

body.append(paragraph("Que mostrar: menu Definir", style="Heading3", keep_next=True))
for item in [
    "Problema del negocio, objetivo y alcance.",
    "SIPOC, VOC y CTQ.",
    "Aclarar que esta fase justifica por que el problema merece analisis Six Sigma."
]:
    body.append(paragraph(item, num_id=1))

body.append(paragraph("1:20 - 2:05 | Medir", style="Heading2", keep_next=True))
for item in [
    "En la fase Medir se trabaja con dos escenarios: Antes de implementar la solucion y Despues de implementarla.",
    "Cada registro contiene fecha, proceso, categoria, tipo de incidencia, tiempo de atencion, estado, canal utilizado y si fue resuelto.",
    "Con esa hoja de recoleccion se calculan las metricas principales: total de consultas, consultas repetitivas, promedio de atencion, casos resueltos, derivados, DPMO y nivel Sigma.",
    "Tambien se calcula estadistica descriptiva: media, mediana, moda, varianza, desviacion estandar, rango, minimo y maximo.",
    "La idea es no opinar solamente que el proceso mejoro, sino demostrarlo con datos."
]:
    body.append(paragraph(item, num_id=2))

body.append(paragraph("Que mostrar: menu Medir", style="Heading3", keep_next=True))
for item in [
    "Hoja de recoleccion de datos.",
    "Tabla de metricas iniciales y finales.",
    "Estadistica descriptiva e histograma con regla de Sturges."
]:
    body.append(paragraph(item, num_id=1))

body.append(page_break())

body.append(paragraph("2:05 - 3:10 | Analizar", style="Heading2", keep_next=True))
for item in [
    "En Analizar se aplican las siete herramientas basicas de calidad para entender las causas del problema.",
    "Primero, el Pareto agrupa incidencias por frecuencia, calcula porcentajes, acumulado y marca la linea del 80%. Asi se identifican las causas vitales.",
    "Luego, el diagrama causa efecto organiza las causas de la sobrecarga del soporte en Metodo, Mano de Obra, Maquinas, Materiales, Medicion y Medio Ambiente.",
    "El diagrama de dispersion compara cantidad de consultas contra tiempo de atencion y calcula la correlacion de Pearson.",
    "El histograma compara la distribucion de tiempos antes y despues, y la estratificacion separa los defectos por proceso para saber donde enfocar la mejora.",
    "Finalmente, los graficos de control muestran la media, limite superior, limite inferior y estabilidad del proceso."
]:
    body.append(paragraph(item, num_id=2))

body.append(paragraph("Que mostrar: menu Analizar", style="Heading3", keep_next=True))
for item in [
    "Pareto y causas vitales.",
    "Ishikawa o causa efecto.",
    "Dispersion con Pearson.",
    "Estratificacion por proceso.",
    "Conectar cada grafico con una decision de mejora."
]:
    body.append(paragraph(item, num_id=1))

body.append(paragraph("3:10 - 3:55 | Mejorar", style="Heading2", keep_next=True))
for item in [
    "En Mejorar se explica la intervencion: la implementacion del Asistente Virtual para Proveedores.",
    "Esta solucion permite responder consultas frecuentes, orientar al proveedor, reducir dependencia de WhatsApp/correo/llamadas y mejorar la trazabilidad.",
    "Es importante aclarar que la app no busca simular el chatbot. La app demuestra el efecto de la mejora en los indicadores del proceso.",
    "La mejora esperada se evidencia en menos consultas repetitivas, menor tiempo promedio, mayor resolucion y menor DPMO."
]:
    body.append(paragraph(item, num_id=2))

body.append(paragraph("Que mostrar: menu Mejorar", style="Heading3", keep_next=True))
for item in [
    "Flujo propuesto: ingreso unico, clasificacion automatica, respuesta estandar, validacion previa, seguimiento y cierre con KPI.",
    "Evidencia cuantitativa de la mejora.",
    "Enfatizar que la propuesta reduce desperdicios Lean: esperas, reprocesos, busqueda manual y errores."
]:
    body.append(paragraph(item, num_id=1))

body.append(paragraph("3:55 - 4:40 | Controlar", style="Heading2", keep_next=True))
for item in [
    "En Controlar se definen indicadores para sostener la mejora en el tiempo.",
    "La app muestra KPIs como SLA, DPMO semanal, nivel Sigma y trazabilidad.",
    "Tambien se muestran graficos de control para vigilar si el proceso se mantiene estable o si aparecen puntos fuera de control.",
    "Esta fase evita que la mejora sea temporal; convierte el seguimiento en una practica continua."
]:
    body.append(paragraph(item, num_id=2))

body.append(paragraph("Que mostrar: menu Controlar", style="Heading3", keep_next=True))
for item in [
    "Grafico de control Antes.",
    "Grafico de control Despues.",
    "KPIs de seguimiento: SLA, DPMO, nivel Sigma y trazabilidad.",
    "Cerrar explicando que Control permite monitorear la solucion despues de implementarla."
]:
    body.append(paragraph(item, num_id=1))

body.append(paragraph("4:40 - 5:00 | Cierre recomendado", style="Heading2", keep_next=True))
body.append(paragraph(
    "Para concluir, esta plataforma demuestra que el Asistente Virtual para Proveedores no solo es una solucion tecnologica, sino una mejora medible dentro del proceso. "
    "Con Lean Six Sigma se comparan los datos antes y despues, se identifican causas criticas, se calcula DPMO y nivel Sigma, y se establecen controles para sostener la mejora. "
    "Por eso, la propuesta permite reducir consultas repetitivas, mejorar tiempos de respuesta, aumentar trazabilidad y elevar la calidad del soporte a proveedores de Hipermaxi.",
    style="Callout",
))

body.append(paragraph("Frases clave para sonar profesional", style="Heading1"))
for item in [
    "La aplicacion no reemplaza el proceso: lo mide, lo analiza y permite controlarlo.",
    "El Asistente Virtual es la mejora; la plataforma demuestra estadisticamente su impacto.",
    "La comparacion Antes vs Despues permite transformar una percepcion de mejora en evidencia cuantitativa.",
    "DMAIC ordena el proyecto: definir el problema, medir el desempeno, analizar causas, mejorar el proceso y controlar los resultados.",
    "El DPMO y el nivel Sigma permiten traducir los defectos del proceso en indicadores de calidad."
]:
    body.append(paragraph(item, num_id=1))

body.append(paragraph("Checklist antes de grabar", style="Heading1"))
for item in [
    "Abrir la app en el Dashboard principal antes de iniciar la grabacion.",
    "Tener claro que el video no debe pasar de 5 minutos.",
    "No leer todo en pantalla; explicar con tus palabras y usar la app como apoyo visual.",
    "Moverte por los submenus DMAIC en orden: Definir, Medir, Analizar, Mejorar y Controlar.",
    "Cerrar con los indicadores de impacto: reduccion de consultas, menor tiempo promedio, mejor DPMO y mejor nivel Sigma.",
    "Usar tono seguro, pausado y profesional."
]:
    body.append(paragraph(item, num_id=1))

body.append(paragraph("Resumen de una sola frase", style="Heading1"))
body.append(paragraph(
    "Mi proyecto es una plataforma Lean Six Sigma que demuestra con datos como un Asistente Virtual para Proveedores mejora el soporte de Hipermaxi, reduciendo consultas repetitivas, tiempos de atencion, defectos y DPMO.",
    style="Callout",
))

sect_pr = (
    '<w:sectPr><w:pgSz w:w="12240" w:h="15840"/>'
    '<w:pgMar w:top="1440" w:right="1440" w:bottom="1440" w:left="1440" w:header="708" w:footer="708" w:gutter="0"/>'
    '<w:cols w:space="708"/><w:docGrid w:linePitch="360"/></w:sectPr>'
)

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
  <w:style w:type="paragraph" w:styleId="Title"><w:name w:val="Title"/><w:basedOn w:val="Normal"/><w:next w:val="Subtitle"/><w:qFormat/><w:pPr><w:spacing w:before="0" w:after="80"/></w:pPr><w:rPr><w:b/><w:rFonts w:ascii="Calibri" w:hAnsi="Calibri"/><w:sz w:val="52"/><w:color w:val="0B2545"/></w:rPr></w:style>
  <w:style w:type="paragraph" w:styleId="Subtitle"><w:name w:val="Subtitle"/><w:basedOn w:val="Normal"/><w:next w:val="Normal"/><w:qFormat/><w:pPr><w:spacing w:after="120"/></w:pPr><w:rPr><w:sz w:val="24"/><w:color w:val="475569"/></w:rPr></w:style>
  <w:style w:type="paragraph" w:styleId="Meta"><w:name w:val="Meta"/><w:basedOn w:val="Normal"/><w:qFormat/><w:pPr><w:spacing w:after="180"/></w:pPr><w:rPr><w:b/><w:sz w:val="21"/><w:color w:val="2563EB"/></w:rPr></w:style>
  <w:style w:type="paragraph" w:styleId="Heading1"><w:name w:val="heading 1"/><w:basedOn w:val="Normal"/><w:next w:val="Normal"/><w:qFormat/><w:pPr><w:keepNext/><w:spacing w:before="280" w:after="120"/></w:pPr><w:rPr><w:b/><w:sz w:val="32"/><w:color w:val="2E74B5"/></w:rPr></w:style>
  <w:style w:type="paragraph" w:styleId="Heading2"><w:name w:val="heading 2"/><w:basedOn w:val="Normal"/><w:next w:val="Normal"/><w:qFormat/><w:pPr><w:keepNext/><w:spacing w:before="200" w:after="100"/></w:pPr><w:rPr><w:b/><w:sz w:val="26"/><w:color w:val="2E74B5"/></w:rPr></w:style>
  <w:style w:type="paragraph" w:styleId="Heading3"><w:name w:val="heading 3"/><w:basedOn w:val="Normal"/><w:next w:val="Normal"/><w:qFormat/><w:pPr><w:keepNext/><w:spacing w:before="120" w:after="80"/></w:pPr><w:rPr><w:b/><w:sz w:val="24"/><w:color w:val="1F4D78"/></w:rPr></w:style>
  <w:style w:type="paragraph" w:styleId="Callout"><w:name w:val="Callout"/><w:basedOn w:val="Normal"/><w:qFormat/><w:pPr><w:spacing w:before="80" w:after="160"/><w:ind w:left="180" w:right="180"/><w:pBdr><w:left w:val="single" w:sz="18" w:space="8" w:color="2563EB"/></w:pBdr><w:shd w:fill="F4F7FB"/></w:pPr><w:rPr><w:color w:val="1F2937"/></w:rPr></w:style>
</w:styles>"""

numbering_xml = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:numbering xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
  <w:abstractNum w:abstractNumId="0"><w:multiLevelType w:val="singleLevel"/><w:lvl w:ilvl="0"><w:start w:val="1"/><w:numFmt w:val="bullet"/><w:lvlText w:val="•"/><w:lvlJc w:val="left"/><w:pPr><w:tabs><w:tab w:val="num" w:pos="720"/></w:tabs><w:ind w:left="720" w:hanging="360"/></w:pPr><w:rPr><w:rFonts w:ascii="Symbol" w:hAnsi="Symbol" w:hint="default"/></w:rPr></w:lvl></w:abstractNum>
  <w:abstractNum w:abstractNumId="1"><w:multiLevelType w:val="singleLevel"/><w:lvl w:ilvl="0"><w:start w:val="1"/><w:numFmt w:val="decimal"/><w:lvlText w:val="%1."/><w:lvlJc w:val="left"/><w:pPr><w:tabs><w:tab w:val="num" w:pos="720"/></w:tabs><w:ind w:left="720" w:hanging="360"/></w:pPr></w:lvl></w:abstractNum>
  <w:num w:numId="1"><w:abstractNumId w:val="0"/></w:num>
  <w:num w:numId="2"><w:abstractNumId w:val="1"/></w:num>
</w:numbering>"""

content_types = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
  <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
  <Default Extension="xml" ContentType="application/xml"/>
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
</Relationships>"""

core = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<cp:coreProperties xmlns:cp="http://schemas.openxmlformats.org/package/2006/metadata/core-properties" xmlns:dc="http://purl.org/dc/elements/1.1/" xmlns:dcterms="http://purl.org/dc/terms/" xmlns:dcmitype="http://purl.org/dc/dcmitype/" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">
  <dc:title>Guion para video explicativo Hipermaxi DMAIC</dc:title>
  <dc:creator>Codex</dc:creator>
  <cp:lastModifiedBy>Codex</cp:lastModifiedBy>
</cp:coreProperties>"""

app = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Properties xmlns="http://schemas.openxmlformats.org/officeDocument/2006/extended-properties" xmlns:vt="http://schemas.openxmlformats.org/officeDocument/2006/docPropsVTypes">
  <Application>Codex</Application>
</Properties>"""

with ZipFile(OUT, "w", ZIP_DEFLATED) as docx:
    docx.writestr("[Content_Types].xml", content_types)
    docx.writestr("_rels/.rels", rels)
    docx.writestr("word/document.xml", document_xml)
    docx.writestr("word/styles.xml", styles_xml)
    docx.writestr("word/numbering.xml", numbering_xml)
    docx.writestr("word/_rels/document.xml.rels", doc_rels)
    docx.writestr("docProps/core.xml", core)
    docx.writestr("docProps/app.xml", app)

print(OUT.resolve())
