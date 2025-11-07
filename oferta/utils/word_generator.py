from docx import Document
from docx.shared import Inches, Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH
import io
from datetime import datetime  # ✅ AGREGAR ESTA IMPORTACIÓN

def generar_ficha_caracterizacion(ficha_data):
    """
    Genera un documento Word con el formato exacto de la Ficha de Caracterización SENA
    """
    doc = Document()
    
    # Configurar márgenes
    sections = doc.sections
    for section in sections:
        section.top_margin = Inches(0.5)
        section.bottom_margin = Inches(0.5)
        section.left_margin = Inches(0.5)
        section.right_margin = Inches(0.5)
    
    # === HEADER - Tabla con 3 columnas ===
    header_table = doc.add_table(rows=1, cols=3)
    header_table.autofit = False
    header_table.style = 'Table Grid'
    
    # Configurar anchos de columna
    header_table.columns[0].width = Inches(2.0)
    header_table.columns[1].width = Inches(3.0)
    header_table.columns[2].width = Inches(2.5)
    
    header_cells = header_table.rows[0].cells
    
    # Celda 1: Logo SENA
    logo_cell = header_cells[0]
    logo_paragraph = logo_cell.paragraphs[0]
    logo_run = logo_paragraph.add_run("[LOGO SENA]")
    logo_run.bold = True
    logo_run.font.size = Pt(10)
    
    # Celda 2: SERVICIO NACIONAL DE APRENDIZAJE
    title_cell = header_cells[1]
    title_paragraph = title_cell.paragraphs[0]
    
    title_run1 = title_paragraph.add_run("SERVICIO NACIONAL DE APRENDIZAJE\n")
    title_run1.bold = True
    title_run1.font.size = Pt(12)
    
    title_run2 = title_paragraph.add_run("SISTEMA INTEGRADO DE GESTIÓN")
    title_run2.bold = True
    title_run2.font.size = Pt(10)
    
    title_paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    
    # Celda 3: Texto de radicado
    radicado_cell = header_cells[2]
    radicado_paragraph = radicado_cell.paragraphs[0]
    
    radicado_run1 = radicado_paragraph.add_run("La presente formación se programa en atención a la solicitud con Radicado\n")
    radicado_run1.font.size = Pt(8)
    
    radicado_run2 = radicado_paragraph.add_run("No Fecha de asignación desde Coordinación Académica / / 2020")
    radicado_run2.bold = True
    radicado_run2.font.size = Pt(8)
    
    radicado_paragraph.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    
    doc.add_paragraph()  # Espacio
    
    # === TIPO DE FORMACIÓN ===
    formacion_table = doc.add_table(rows=1, cols=4)
    formacion_table.style = 'Table Grid'
    formacion_table.columns[0].width = Inches(2.0)
    formacion_table.columns[1].width = Inches(0.5)
    formacion_table.columns[2].width = Inches(2.0)
    formacion_table.columns[3].width = Inches(0.5)
    
    formacion_cells = formacion_table.rows[0].cells
    
    # COMPLEMENTARIA
    comp_cell = formacion_cells[0]
    comp_paragraph = comp_cell.paragraphs[0]
    comp_run = comp_paragraph.add_run("COMPLEMENTARIA")
    comp_run.bold = True
    comp_run.font.size = Pt(10)
    comp_paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    
    # Checkbox COMPLEMENTARIA
    checkbox_comp = formacion_cells[1]
    checkbox_comp_paragraph = checkbox_comp.paragraphs[0]
    checkbox_comp_paragraph.add_run("☑")  # Siempre complementaria
    checkbox_comp_paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    
    # TITULADA
    tit_cell = formacion_cells[2]
    tit_paragraph = tit_cell.paragraphs[0]
    tit_run = tit_paragraph.add_run("TITULADA")
    tit_run.bold = True
    tit_run.font.size = Pt(10)
    tit_paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    
    # Checkbox TITULADA
    checkbox_tit = formacion_cells[3]
    checkbox_tit_paragraph = checkbox_tit.paragraphs[0]
    checkbox_tit_paragraph.add_run("☐")  # Nunca titulada
    checkbox_tit_paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    
    doc.add_paragraph()  # Espacio
    
    # === DATOS GENERALES ===
    datos_generales = [
        ("Código programa de formación*", ficha_data.get('codigo_formacion', '')),
        ("Nombre del Programa*", ficha_data.get('nombre_programa', '')),
        ("Versión del programa*", ficha_data.get('version', '')),
        ("Duración Máxima (Horas)*", ficha_data.get('duracion', '')),
        ("Fecha de Inicio*", ficha_data.get('fecha_inicio', '')),
        ("Fecha prevista de terminación*", ficha_data.get('fecha_fin', '')),
        ("Cupo*", ficha_data.get('cupo', '')),
    ]
    
    for etiqueta, valor in datos_generales:
        fila_table = doc.add_table(rows=1, cols=1)
        fila_table.style = 'Table Grid'
        fila_table.columns[0].width = Inches(7.0)
        
        celda = fila_table.rows[0].cells[0]
        parrafo = celda.paragraphs[0]
        
        run_etiqueta = parrafo.add_run(f"{etiqueta}\n")
        run_etiqueta.bold = True
        run_etiqueta.font.size = Pt(9)
        
        run_valor = parrafo.add_run(str(valor) if valor else "")
        run_valor.font.size = Pt(9)
    
    # === MODALIDAD DEL PROGRAMA ===
    modalidad_table = doc.add_table(rows=1, cols=1)
    modalidad_table.style = 'Table Grid'
    modalidad_table.columns[0].width = Inches(7.0)
    
    modalidad_cell = modalidad_table.rows[0].cells[0]
    modalidad_paragraph = modalidad_cell.paragraphs[0]
    
    modalidad_run = modalidad_paragraph.add_run("Modalidad del programa*\n")
    modalidad_run.bold = True
    modalidad_run.font.size = Pt(9)
    
    # Sub-tabla para modalidades
    submodalidad_table = doc.add_table(rows=1, cols=8)
    submodalidad_table.style = 'Table Grid'
    
    for i in range(8):
        submodalidad_table.columns[i].width = Inches(0.875)
    
    modalidades = [
        ("PRESENCIAL", "PRESENCIAL" in ficha_data.get('modalidad', '').upper()),
        ("DESESCOLARIZADA", "DESESCOLARIZADA" in ficha_data.get('modalidad', '').upper()),
        ("VIRTUAL", "VIRTUAL" in ficha_data.get('modalidad', '').upper()),
        ("COMBINADA", "COMBINADA" in ficha_data.get('modalidad', '').upper()),
    ]
    
    for i, (modalidad, checked) in enumerate(modalidades):
        col_modalidad = i * 2
        col_checkbox = i * 2 + 1
        
        modalidad_cell = submodalidad_table.cell(0, col_modalidad)
        modalidad_paragraph = modalidad_cell.paragraphs[0]
        modalidad_run = modalidad_paragraph.add_run(modalidad)
        modalidad_run.bold = True
        modalidad_run.font.size = Pt(8)
        modalidad_paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
        
        checkbox_cell = submodalidad_table.cell(0, col_checkbox)
        checkbox_paragraph = checkbox_cell.paragraphs[0]
        checkbox_paragraph.add_run("☑" if checked else "☐")
        checkbox_paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    
    # === CONTINUACIÓN DE DATOS ===
    datos_continuacion = [
        ("Departamento desarrollo de formación*", ficha_data.get('departamento', '')),
        ("Municipio desarrollo formación*", ficha_data.get('municipio', '')),
        ("Dirección donde se va a realizar la formación*", ficha_data.get('direccion', '')),
        ("Nombre responsable*", ficha_data.get('nombre_responsable', '')),
        ("CC #", ficha_data.get('numero_documento', '')),
        ("Correo electrónico*", ficha_data.get('correo_responsable', '')),
        ("Empresa solicitante", ficha_data.get('empresa_solicitante', '')),
        ("Subsector económico*", ficha_data.get('subsector_economico', '')),
    ]
    
    for etiqueta, valor in datos_continuacion:
        fila_table = doc.add_table(rows=1, cols=1)
        fila_table.style = 'Table Grid'
        fila_table.columns[0].width = Inches(7.0)
        
        celda = fila_table.rows[0].cells[0]
        parrafo = celda.paragraphs[0]
        
        run_etiqueta = parrafo.add_run(f"{etiqueta}\n")
        run_etiqueta.bold = True
        run_etiqueta.font.size = Pt(9)
        
        run_valor = parrafo.add_run(str(valor) if valor else "")
        run_valor.font.size = Pt(9)
    
    # === PROGRAMA ESPECIAL ===
    programa_table = doc.add_table(rows=1, cols=1)
    programa_table.style = 'Table Grid'
    programa_table.columns[0].width = Inches(7.0)
    
    programa_cell = programa_table.rows[0].cells[0]
    programa_paragraph = programa_cell.paragraphs[0]
    
    programa_run = programa_paragraph.add_run("Programa Especial*\n")
    programa_run.bold = True
    programa_run.font.size = Pt(9)
    
    # Sub-tabla para programas especiales
    subprograma_table = doc.add_table(rows=8, cols=2)
    subprograma_table.style = 'Table Grid'
    
    subprograma_table.columns[0].width = Inches(3.5)
    subprograma_table.columns[1].width = Inches(3.5)
    
    programas_especiales = [
        "SENA EMPREDE RURAL",
        "SENA EMPRENDE RURAL- POST CONFLICTO (ETCR)",
        "AULAS ABIERTAS",
        "PROGRAMA DE EMPRENDIMIENTO",
        "CATEDRA VIRTUAL DE PRODUCTIVIDAD",
        "PROGRAMA DE BILINGUISMO",
        "JOVENES RURALES SIN ALIANZAS",
        "CAPACIDAD DE GESTION DE EXPORTACIONES",
        "LEOS -- LABORATORIOS EXPERIMENTALES",
        "AULA MOVIL",
        "AMBIENTES VIRTUALES DE APRENDIZAJE",
        "CATEDRA VIRTUAL DE PENSAMIENTO EMPRESARIAL",
        "PROGRAMA JOVENES EN ACCION",
        "ALIANZAS ESTRATEGICAS",
        "ALTA GERENCIA"
    ]
    
    programa_seleccionado = ficha_data.get('programas_especiales', '').upper()
    
    for i, programa in enumerate(programas_especiales):
        row = i // 2
        col = i % 2
        
        if row < 8:
            programa_cell = subprograma_table.cell(row, col)
            programa_paragraph = programa_cell.paragraphs[0]
            
            checked = programa in programa_seleccionado
            checkbox_run = programa_paragraph.add_run("☑ " if checked else "☐ ")
            checkbox_run.font.size = Pt(7)
            
            nombre_run = programa_paragraph.add_run(programa)
            nombre_run.font.size = Pt(7)
    
    # === DATOS ADICIONALES ===
    datos_adicionales = [
        ("Convenio", ficha_data.get('convenio', '')),
        ("Nombre y área en metros del ambiente", ficha_data.get('ambiente', '')),
    ]
    
    for etiqueta, valor in datos_adicionales:
        fila_table = doc.add_table(rows=1, cols=1)
        fila_table.style = 'Table Grid'
        fila_table.columns[0].width = Inches(7.0)
        
        celda = fila_table.rows[0].cells[0]
        parrafo = celda.paragraphs[0]
        
        run_etiqueta = parrafo.add_run(f"{etiqueta}\n")
        run_etiqueta.bold = True
        run_etiqueta.font.size = Pt(9)
        
        run_valor = parrafo.add_run(str(valor) if valor else "")
        run_valor.font.size = Pt(9)
    
    # === DÍAS SEMANA DE PROGRAMACIÓN ===
    dias_table = doc.add_table(rows=1, cols=1)
    dias_table.style = 'Table Grid'
    dias_table.columns[0].width = Inches(7.0)
    
    dias_cell = dias_table.rows[0].cells[0]
    dias_paragraph = dias_cell.paragraphs[0]
    
    dias_run = dias_paragraph.add_run("Días semana de programación*\n")
    dias_run.bold = True
    dias_run.font.size = Pt(9)
    
    # Sub-tabla para días
    subdias_table = doc.add_table(rows=1, cols=7)
    subdias_table.style = 'Table Grid'
    
    for col in subdias_table.columns:
        col.width = Inches(1.0)
    
    dias_semana = ["LUN", "MAR", "MIE", "JUE", "VIE", "SAB", "DOM"]
    dias_seleccionados = ficha_data.get('dias_programacion', '').upper()
    
    for i, dia in enumerate(dias_semana):
        dia_cell = subdias_table.cell(0, i)
        dia_paragraph = dia_cell.paragraphs[0]
        
        checked = dia in dias_seleccionados
        checkbox_run = dia_paragraph.add_run("☑ " if checked else "☐ ")
        checkbox_run.font.size = Pt(8)
        
        dia_run = dia_paragraph.add_run(dia)
        dia_run.bold = True
        dia_run.font.size = Pt(8)
        
        dia_paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    
    # === ÚLTIMOS CAMPOS ===
    ultimos_campos = [
        ("Horario del curso de formación*", ficha_data.get('horario_formacion', '')),
        ("Fechas de ejecución de la formación (mes 1)", ficha_data.get('fecha_mes1', '')),
        ("Fechas de ejecución de la formación (mes 2)", ficha_data.get('fecha_mes2', '')),
        ("Código de solicitud", ficha_data.get('codigo_solicitud', '')),
        ("Código de ficha", ficha_data.get('codigo_ficha', '')),
        ("Fecha de inscripción", datetime.now().strftime('%Y-%m-%d')),
    ]
    
    for etiqueta, valor in ultimos_campos:
        fila_table = doc.add_table(rows=1, cols=1)
        fila_table.style = 'Table Grid'
        fila_table.columns[0].width = Inches(7.0)
        
        celda = fila_table.rows[0].cells[0]
        parrafo = celda.paragraphs[0]
        
        run_etiqueta = parrafo.add_run(f"{etiqueta}\n")
        run_etiqueta.bold = True
        run_etiqueta.font.size = Pt(9)
        
        run_valor = parrafo.add_run(str(valor) if valor else "")
        run_valor.font.size = Pt(9)
    
    doc.add_paragraph()  # Espacio
    
    # === FIRMAS ===
    firmas_table = doc.add_table(rows=1, cols=2)
    firmas_table.style = 'Table Grid'
    firmas_table.columns[0].width = Inches(3.5)
    firmas_table.columns[1].width = Inches(3.5)
    
    firma_cells = firmas_table.rows[0].cells
    
    # Firma Instructor
    instructor_cell = firma_cells[0]
    instructor_paragraph = instructor_cell.paragraphs[0]
    instructor_run1 = instructor_paragraph.add_run("Nombre del instructor: ")
    instructor_run1.font.size = Pt(10)
    
    # Nombre del instructor desde los datos
    nombre_instructor = ficha_data.get('nombre_responsable', '')
    instructor_run2 = instructor_paragraph.add_run(nombre_instructor)
    instructor_run2.font.size = Pt(10)
    instructor_run2.bold = True
    
    instructor_paragraph.add_run("\nFirma Instructor")
    
    # Vo.Bo. Coordinador
    coordinador_cell = firma_cells[1]
    coordinador_paragraph = coordinador_cell.paragraphs[0]
    coordinador_run = coordinador_paragraph.add_run("Vo.Bo. Coordinador Académico")
    coordinador_run.font.size = Pt(10)
    coordinador_paragraph.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    
    # Guardar el documento
    buffer = io.BytesIO()
    doc.save(buffer)
    buffer.seek(0)
    
    return buffer