from django.shortcuts import render, redirect
from django.contrib import messages
from .models import AspiranteTemporal, Caracterizacion
import openpyxl
from django.conf import settings
import os
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
from openpyxl.utils import get_column_letter


# ================================================
# Función para guardar en Excel con formato visual
# ================================================
def guardar_en_excel(aspirante):
    excel_path = os.path.join(settings.BASE_DIR, 'media', 'inscritos_sofia_plus.xlsx')

    # ✅ Crear carpeta media si no existe
    os.makedirs(os.path.dirname(excel_path), exist_ok=True)

    if not os.path.exists(excel_path):
        workbook = openpyxl.Workbook()
        sheet = workbook.active
        sheet.title = "Hoja1"

        # === Estilos ===
        header_font = Font(bold=True, size=10, color="FFFFFF")
        alignment_center = Alignment(horizontal='center', vertical='center')
        alignment_left = Alignment(horizontal='left', vertical='center')
        green_light = PatternFill(start_color="D1E5C4", end_color="D1E5C4", fill_type="solid")
        green_dark = PatternFill(start_color="00B050", end_color="00B050", fill_type="solid")
        thin_border = Border(
            left=Side(style='thin'),
            right=Side(style='thin'),
            top=Side(style='thin'),
            bottom=Side(style='thin')
        )

        # === Fila 1: Título principal (verde claro) ===
        sheet.merge_cells('A1:I1')
        cell = sheet['A1']
        cell.value = "FORMATO PARA LA INSCRIPCIÓN DE ASPIRANTES EN SOFIA PLUS v1.0"
        cell.font = header_font
        cell.alignment = alignment_center
        cell.fill = green_light
        cell.border = thin_border

        # === Fila 2: Encabezados (verde oscuro) ===
        headers = [
            "Resultado del Registro\n(Reservado para el sistema)",
            "Tipo de Identificación",
            "Numero de Identificación",
            "Código de la ficha",
            "Tipo Población Aspirante",
            "",
            "Codigo Empresa",
            "",
            ""
        ]

        for col_num, header in enumerate(headers, 1):
            cell = sheet.cell(row=2, column=col_num)
            cell.value = header
            cell.font = header_font
            cell.alignment = alignment_center
            cell.fill = green_dark
            cell.border = thin_border
            sheet.column_dimensions[get_column_letter(col_num)].width = 20

        # Guardar plantilla base
        try:
            workbook.save(excel_path)
        except Exception as e:
            raise Exception(f"❌ Error al crear el archivo base: {e}")

    # ✅ ¡IMPORTANTE! Definir estilos aquí también, para cuando el archivo YA EXISTE
    alignment_left = Alignment(horizontal='left', vertical='center')
    thin_border = Border(
        left=Side(style='thin'),
        right=Side(style='thin'),
        top=Side(style='thin'),
        bottom=Side(style='thin')
    )

    # Abrir archivo existente
    try:
        workbook = openpyxl.load_workbook(excel_path)
        sheet = workbook.active
    except Exception as e:
        raise Exception(f"❌ Error al abrir el archivo: {e}")
    
    # Método más confiable: usar max_row + 1, pero asegurar que no pise encabezados
    next_row = max(3, sheet.max_row + 1)

    # ✅ CORRECCIÓN CLAVE: Obtener el NOMBRE de la caracterización (tipo de población)
    nombre_caracterizacion = aspirante.id_caracterizacion.nombre if aspirante.id_caracterizacion else ""

    # ✅ CORRECCIÓN: Incluir el nombre en las columnas correctas (4 y 5) y asegurar 9 elementos
    data = [
        "",  # Resultado del Registro (vacío)
        aspirante.tipo_identificacion,
        aspirante.numero_identificacion,
        "",  # ← Código de la ficha = nombre del tipo de población
        nombre_caracterizacion,  # ← Tipo Población Aspirante
        "",
        "",
        "",
        ""
    ]

    # Aplicar estilo a cada celda
    for col_num, value in enumerate(data, 1):
        cell = sheet.cell(row=next_row, column=col_num)
        cell.value = value
        cell.alignment = alignment_left
        cell.border = thin_border

    # Guardar cambios
    try:
        workbook.save(excel_path)
    except PermissionError:
        raise PermissionError("❌ El archivo está abierto en Excel. Ciérralo e inténtalo de nuevo.")
    except Exception as e:
        raise Exception(f"❌ Error al guardar el archivo: {e}")


# ================================================
# Vista principal del formulario
# ================================================
def formulario_aprendiz(request):
    caracterizaciones = Caracterizacion.objects.all()

    if request.method == 'POST':
        # Obtener datos
        nombre = request.POST.get('nombre')
        apellido = request.POST.get('apellido')
        telefono = request.POST.get('telefono')
        tipo_identificacion = request.POST.get('tipo_identificacion')
        numero_identificacion = request.POST.get('numero_identificacion')
        correo = request.POST.get('correo')
        ficha_id = request.POST.get('ficha_caracterizacion')  # ← ID de Caracterizacion
        pdf = request.FILES.get('pdf')

        # ✅ Validar que nombre y apellido solo contengan letras y espacios
        if not nombre.replace(' ', '').isalpha():
            messages.error(request, "❌ El nombre solo debe contener letras y espacios.")
            return render(request, 'formulario_aprendiz.html', {'caracterizaciones': caracterizaciones})

        if not apellido.replace(' ', '').isalpha():
            messages.error(request, "❌ El apellido solo debe contener letras y espacios.")
            return render(request, 'formulario_aprendiz.html', {'caracterizaciones': caracterizaciones})

        # ✅ Validar que número de identificación y teléfono solo contengan números
        if not numero_identificacion.isdigit():
            messages.error(request, "❌ El número de identificación solo debe contener números.")
            return render(request, 'formulario_aprendiz.html', {'caracterizaciones': caracterizaciones})

        if telefono and not telefono.isdigit():
            messages.error(request, "❌ El teléfono solo debe contener números.")
            return render(request, 'formulario_aprendiz.html', {'caracterizaciones': caracterizaciones})

        # Validar campos obligatorios
        if not all([nombre, apellido, tipo_identificacion, numero_identificacion, correo, pdf]):
            messages.error(request, "Por favor, completa todos los campos obligatorios.")
            return render(request, 'formulario_aprendiz.html', {'caracterizaciones': caracterizaciones})

        # Validar duplicado
        if AspiranteTemporal.objects.filter(numero_identificacion=numero_identificacion).exists():
            messages.error(request, "❌ Ya existe un registro con este número de identificación.")
            return render(request, 'formulario_aprendiz.html', {'caracterizaciones': caracterizaciones})

        try:
            # Crear aspirante
            aspirante = AspiranteTemporal(
                nombre=nombre,
                apellido=apellido,
                telefono=telefono,
                tipo_identificacion=tipo_identificacion,
                numero_identificacion=numero_identificacion,
                correo=correo,
                pdf=pdf
            )

            # ✅ CORRECCIÓN CLAVE: Asignar la caracterización usando 'id', no 'id_caracterizacion'
            if ficha_id:
                try:
                    # ⚠ Usa 'id' porque es la clave primaria automática de Django
                    ficha = Caracterizacion.objects.get(id=ficha_id)
                    aspirante.id_caracterizacion = ficha
                except Caracterizacion.DoesNotExist:
                    # Si no existe, no asignamos nada (queda NULL, pero no rompe)
                    pass

            # Guardar en DB
            aspirante.save()

            # Guardar en Excel
            guardar_en_excel(aspirante)

            messages.success(request, "✅ ¡Inscripción enviada con éxito! Gracias por registrarte.")
            return redirect('inscripciones:formulario_aprendiz')
        
        except Exception as e:
            print("\n" + "="*60)
            print("❌ ERROR DETECTADO AL GUARDAR:")
            print(f"Tipo de error: {type(e).__name__}")
            print(f"Mensaje: {e}")
            print("="*60 + "\n")

            import traceback
            traceback.print_exc()

            messages.error(request, "⚠ Hubo un problema al guardar tu inscripción. Inténtalo más tarde.")
            return render(request, 'formulario_aprendiz.html', {'caracterizaciones': caracterizaciones})

    # Renderizar formulario (GET)
    return render(request, 'formulario_aprendiz.html', {'caracterizaciones': caracterizaciones})


# ================================================
# Vista para el resumen de aprendices
# ================================================
def resumen_aprendices(request):
    # Obtener todas las caracterizaciones
    caracterizaciones = Caracterizacion.objects.all()
    
    caracterizaciones_data = []
    total_meta = 0
    total_registrados = 0
    
    for caracterizacion in caracterizaciones:
        # Contar aspirantes registrados por tipo de población
        registrados = AspiranteTemporal.objects.filter(
            id_caracterizacion=caracterizacion
        ).count()
        
        # Si tu modelo Caracterizacion tiene campo 'meta', úsalo. Si no, usa un valor por defecto.
        meta = getattr(caracterizacion, 'meta', 10)  # 10 como valor por defecto si no existe 'meta'
        faltantes = max(0, meta - registrados)
        porcentaje = (registrados / meta * 100) if meta > 0 else 0
        
        caracterizaciones_data.append({
            'nombre': caracterizacion.nombre,
            'meta': meta,
            'registrados': registrados,
            'faltantes': faltantes,
            'porcentaje': porcentaje
        })
        
        total_meta += meta
        total_registrados += registrados
    
    total_faltantes = max(0, total_meta - total_registrados)
    total_porcentaje = (total_registrados / total_meta * 100) if total_meta > 0 else 0
    
    context = {
        'caracterizaciones_con_meta': caracterizaciones_data,
        'total_meta': total_meta,
        'total_registrados': total_registrados,
        'total_faltantes': total_faltantes,
        'total_porcentaje': total_porcentaje,
    }
    
    return render(request, 'resumen_aprendices.html', context)


# ================================================
# Vista para lista completa de aprendices
# ================================================
# ================================================

def lista_aprendices(request):
    # Obtener todos los aspirantes registrados ordenados por fecha (más recientes primero)
    aprendices = AspiranteTemporal.objects.all().order_by('-fecha')
    
    context = {
        'aprendices': aprendices
    }
    
    return render(request, 'lista_aprendices.html', context)