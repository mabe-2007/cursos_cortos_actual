# oferta/views.py

from datetime import datetime
from django.shortcuts import render, redirect
from django.contrib import messages
from django.http import JsonResponse, HttpResponse
from django.views.decorators.http import require_http_methods
from django.contrib.auth.decorators import login_required
from django.utils.safestring import mark_safe
from django.urls import reverse
import uuid
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
from reportlab.lib.units import inch
from reportlab.lib.utils import ImageReader
from io import BytesIO
from django.http import HttpResponse
import tempfile
import os
from django.core.files.base import ContentFile
from django.conf import settings

# Importar modelos
from .models import (
    Modalidad,
    Departamentos,
    Municipios,
    ProgramasEspeciales,
    ProgramaFormacion,
    FichaCaracterizacion,
    Area
)
from usuarios.models import Persona

# Importar utilidad para Word
from .utils.word_generator import generar_ficha_caracterizacion as generar_docx_oferta


# ------------------ CREAR OFERTA ------------------
# ------------------ CREAR OFERTA ------------------
@login_required
def crear_oferta(request):
    usuario = request.user  # instancia de Persona

    if request.method == 'POST':
        # ✅ Obtener el tipo de oferta del formulario
        tipo_oferta = request.POST.get('tipo_oferta', 'regular')  # Por defecto 'regular'
        
        # ✅ Obtener ambos tipos de acceso posibles
        tipo_acceso_regular = request.POST.get('tipo_acceso_regular', 'abierta')
        tipo_acceso_campesena = request.POST.get('tipo_acceso_campesena', 'abierta')
        
        # ✅ Determinar qué tipo_acceso usar según el formulario enviado
        if tipo_oferta == 'campesena':
            tipo_acceso = tipo_acceso_campesena
        else:
            tipo_acceso = tipo_acceso_regular
            
        print(f"🔍 DEBUG - Tipo oferta: {tipo_oferta}") 
        print(f"🔍 DEBUG - Tipo acceso regular: {tipo_acceso_regular}")
        print(f"🔍 DEBUG - Tipo acceso campesena: {tipo_acceso_campesena}")
        print(f"🔍 DEBUG - Tipo acceso final: {tipo_acceso}")

        # Campos del formulario
        codigo_formacion = request.POST.get('codigo_formacion')
        nombre_programa = request.POST.get('nombre_programa')
        version = request.POST.get('version')
        duracion = request.POST.get('duracion')
        fecha_inicio = request.POST.get('fecha_inicio')
        cupo = request.POST.get('cupo')
        modalidad_id = request.POST.get('modalidad')
        departamento_id = request.POST.get('departamento')
        municipio_id = request.POST.get('municipio')
        direccion = request.POST.get('direccion')
        empresa_solicitante = request.POST.get('empresa_solicitante')
        subsector_economico = request.POST.get('subsector_economico')
        programas_especiales_id = request.POST.get('programas_especiales')
        convenio = request.POST.get('convenio')
        ambiente = request.POST.get('ambiente')
        horario_formacion = request.POST.get('horario_formacion') or request.POST.get('horario_formacion_input')
        fecha_mes1 = request.POST.get('fecha_mes1')
        fecha_mes2 = request.POST.get('fecha_mes2')
        fecha_fin = request.POST.get('fecha_fin')
        
        # ✅ Permitir que sean NULL si vienen vacíos del formulario
        codigo_solicitud = request.POST.get('codigo_solicitud') or None
        codigo_ficha = request.POST.get('codigo_ficha') or None

        # Días
        dias_seleccionados = [d.strip() for d in request.POST.get('dias_seleccionados', '').split(',') if d.strip()]
        if not dias_seleccionados:
            messages.error(request, "Debes seleccionar al menos un día de programación.")
            return redirect('oferta:crear_oferta')
        NOMBRE_A_DIA = {
            'Lunes': 'LUN',
            'Martes': 'MAR',
            'Miércoles': 'MIE',
            'Jueves': 'JUE',
            'Viernes': 'VIE',
            'Sábado': 'SAB',
            'Domingo': 'DOM',
        }
        dias_programacion = ', '.join([NOMBRE_A_DIA.get(d.strip(), d.strip()[:3].upper()) for d in dias_seleccionados])

        # Validar obligatorios
        required_fields = [
            codigo_formacion, nombre_programa, version, duracion, fecha_inicio, cupo,
            modalidad_id, departamento_id, municipio_id, direccion,
            subsector_economico, programas_especiales_id,
            ambiente, horario_formacion, fecha_mes1, fecha_fin
        ]
        if not all(required_fields):
            messages.error(request, "Todos los campos son obligatorios.")
            return redirect('oferta:crear_oferta')

        try:
            # Relaciones
            modalidad = Modalidad.objects.get(id=modalidad_id)
            departamento = Departamentos.objects.get(id=departamento_id)
            municipio = Municipios.objects.get(id=municipio_id)
            programas_especiales = ProgramasEspeciales.objects.get(id=programas_especiales_id)

            # Responsable (usuario logueado)
            if not usuario.tipo_identificacion or not usuario.numero_identificacion:
                messages.error(request, "Tu perfil está incompleto. Actualiza tipo y número de identificación.")
                return redirect('oferta:crear_oferta')

            # Archivos - ✅ CORRECCIÓN: Validación condicional
            carta_empresa_file = request.FILES.get('carta_empresa')
            firma_digital_file = request.FILES.get('firma_digital')

            # ✅ La firma del instructor SIEMPRE es obligatoria
            if not firma_digital_file:
                messages.error(request, "Debes subir la firma del instructor.")
                return redirect('oferta:crear_oferta')

            # ✅ La carta de la empresa solo es obligatoria para ofertas CERRADAS
            if tipo_acceso == 'cerrada' and not carta_empresa_file:
                messages.error(request, "Para ofertas cerradas debes subir la carta de la empresa.")
                return redirect('oferta:crear_oferta')

            # ✅ Validar tipo de archivo solo si se subió carta de empresa
            if carta_empresa_file and not carta_empresa_file.name.lower().endswith('.pdf'):
                messages.error(request, "Solo se permiten archivos PDF para la carta de la empresa.")
                return redirect('oferta:crear_oferta')

            # ✅ Validar tamaños de archivo
            if carta_empresa_file and carta_empresa_file.size > 10 * 1024 * 1024:
                messages.error(request, "La carta de la empresa supera el tamaño permitido (10MB).")
                return redirect('oferta:crear_oferta')
                
            if firma_digital_file and firma_digital_file.size > 5 * 1024 * 1024:
                messages.error(request, "La firma digital supera el tamaño permitido (5MB).")
                return redirect('oferta:crear_oferta')

            # ✅ Crear ficha permitiendo NULL en códigos
            ficha = FichaCaracterizacion(
                tipo_acceso=tipo_acceso,
                tipo_oferta=tipo_oferta,
                codigo_formacion=codigo_formacion,
                nombre_programa=nombre_programa,
                version=version,
                duracion=duracion,
                fecha_inicio=fecha_inicio,
                cupo=cupo,
                modalidad=modalidad,
                departamento=departamento,
                municipio=municipio,
                direccion=direccion,
                nombre_responsable=f"{usuario.first_name} {usuario.last_name}".strip() or usuario.username,
                correo_responsable=usuario.email,
               tipo_identificacion=usuario.tipo_identificacion.nombre if usuario.tipo_identificacion and hasattr(usuario.tipo_identificacion, 'nombre') else str(usuario.tipo_identificacion) if usuario.tipo_identificacion else 'CC',  # Valor por defecto
                numero_documento=usuario.numero_identificacion,
                empresa_solicitante=empresa_solicitante,
                subsector_economico=subsector_economico,
                programas_especiales=programas_especiales,
                convenio=convenio,
                ambiente=ambiente,
                dias_programacion=dias_programacion,
                horario_formacion=horario_formacion,
                fecha_mes1=fecha_mes1,
                fecha_mes2=fecha_mes2 or None,
                fecha_fin=fecha_fin,
                codigo_solicitud=codigo_solicitud,
                codigo_ficha=codigo_ficha,
                carta_empresa=carta_empresa_file,
                firma_instructor=firma_digital_file,
                instructor=usuario
            )
            ficha.save()

            # === GENERAR DOCUMENTO WORD INMEDIATAMENTE ===
            try:
                print("🔍 DEBUG: Iniciando generación de Word...")
                
                # Preparar datos para el Word
                ficha_data_word = {
                    'tipo_formacion': 'COMPLEMENTARIA',
                    'codigo_formacion': codigo_formacion,
                    'nombre_programa': nombre_programa,
                    'version': version,
                    'duracion': duracion,
                    'fecha_inicio': fecha_inicio,
                    'fecha_fin': fecha_fin,
                    'cupo': cupo,
                    'modalidad': modalidad.tipo_modalidad,
                    'departamento': departamento.nombre,
                    'municipio': municipio.nombre,
                    'direccion': direccion,
                    'nombre_responsable': f"{usuario.first_name} {usuario.last_name}".strip() or usuario.username,
                    'numero_documento': usuario.numero_identificacion,
                    'correo_responsable': usuario.email,
                    'empresa_solicitante': empresa_solicitante or '',
                    'subsector_economico': subsector_economico,
                    'programas_especiales': programas_especiales.nombre,
                    'convenio': convenio or '',
                    'ambiente': ambiente,
                    'dias_programacion': dias_programacion,
                    'horario_formacion': horario_formacion,
                    'fecha_mes1': fecha_mes1,
                    'fecha_mes2': fecha_mes2 or '',
                    'codigo_solicitud': codigo_solicitud or '',
                    'codigo_ficha': codigo_ficha or '',
                }
                
                print(f"🔍 DEBUG: Datos para Word preparados")
                
                # Generar el documento Word
                word_buffer = generar_docx_oferta(ficha_data_word)
                print("✅ DEBUG: Word generado exitosamente")
                
                # ✅ IMPORTANTE: Guardar el Word en el campo archivo_word
                nombre_archivo = f"ficha_{ficha.id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.docx"
                
                ficha.archivo_word.save(
                    nombre_archivo,
                    ContentFile(word_buffer.getvalue()),
                    save=True  # ¡IMPORTANTE: guardar cambios!
                )
                print(f"✅ DEBUG: Word guardado en: {ficha.archivo_word.url}")
                
            except Exception as e:
                print(f"❌ ERROR al generar Word: {str(e)}")
                import traceback
                print(f"❌ TRACEBACK: {traceback.format_exc()}")
                # No impedir que se guarde la ficha aunque falle el Word

            # ✅ REDIRIGIR A LA PÁGINA DE DETALLE DE LA FICHA
            messages.success(
                request,
                mark_safe(
                    f"✅ Ficha de caracterización guardada exitosamente. "
                    f'Redirigiendo a la página de documentos...'
                )
            )
            
            # Redirigir a la vista detalle_ficha de la app solicitudes
            return redirect('solicitudes:detalle_ficha', ficha_id=ficha.id)

        except Exception as e:
            messages.error(request, f"Error al guardar: {str(e)}")
            import traceback
            print(traceback.format_exc())
            return redirect('oferta:crear_oferta')

    # Si es GET → mostrar formulario
    context = {
        'programas_todos': ProgramaFormacion.objects.all(),
        'modalidades': Modalidad.objects.all().order_by('tipo_modalidad'),
        'departamentos': Departamentos.objects.all().order_by('nombre'),
        'municipios': Municipios.objects.all().order_by('nombre'),
        'programas_especiales': ProgramasEspeciales.objects.all().order_by('nombre'),
        'dias_semana': ['Lunes', 'Martes', 'Miércoles', 'Jueves', 'Viernes', 'Sábado', 'Domingo'],
        'usuario': usuario,
        'areas': Area.objects.all().order_by('nombre'),
    }

    return render(request, 'oferta.html', context)


# ------------------ OBTENER PROGRAMA (AJAX) ------------------
@require_http_methods(["GET"])
def obtener_programa(request):
    codigo = request.GET.get('codigo')
    if not codigo:
        return JsonResponse({'error': 'Código no proporcionado'}, status=400)

    try:
        programa = ProgramaFormacion.objects.get(codigo=codigo)
        return JsonResponse({
            'nombre': programa.nombre,
            'version': programa.version,
            'duracion': programa.duracion
        })
    except ProgramaFormacion.DoesNotExist:
        return JsonResponse({'error': 'Programa no encontrado'}, status=404)


# ------------------ OBTENER PROGRAMAS POR ÁREA (AJAX) ------------------
@require_http_methods(["GET"])
@login_required
def programas_por_area(request):
    """Vista AJAX para obtener programas por área"""
    area_id = request.GET.get('area_id')
    
    if not area_id:
        return JsonResponse({'error': 'ID de área no proporcionado'}, status=400)
    
    try:
        area = Area.objects.get(id=area_id)
        programas = ProgramaFormacion.objects.filter(area=area).order_by('nombre')
        
        programas_data = []
        for programa in programas:
            programas_data.append({
                'id': programa.id,
                'codigo': programa.codigo,
                'nombre': programa.nombre,
                'version': programa.version,
                'duracion': programa.duracion,
                'area': programa.area.nombre if programa.area else ''
            })
        
        return JsonResponse({
            'area': area.nombre,
            'programas': programas_data
        })
        
    except Area.DoesNotExist:
        return JsonResponse({'error': 'Área no encontrada'}, status=404)
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)
# ------------------ DESCARGAR WORD ------------------
@login_required
def descargar_word_oferta(request):
    """
    Vista para descargar el documento Word de la ficha
    """
    try:
        print(f"🔍 DEBUG: Verificando sesión - word_generado: {request.session.get('word_generado')}")
        print(f"🔍 DEBUG: Verificando sesión - word_file_path: {request.session.get('word_file_path')}")
        
        # Verificar si hay un Word generado
        if request.session.get('word_generado') and request.session.get('word_file_path'):
            word_file_path = request.session['word_file_path']
            
            # Verificar que el archivo existe
            if os.path.exists(word_file_path):
                print(f"✅ DEBUG: Enviando Word desde: {word_file_path}")
                
                # Leer el archivo y enviarlo como respuesta
                with open(word_file_path, 'rb') as word_file:
                    response = HttpResponse(
                        word_file.read(),
                        content_type='application/vnd.openxmlformats-officedocument.wordprocessingml.document'
                    )
                    response['Content-Disposition'] = 'attachment; filename="ficha_caracterizacion.docx"'
                
                # Limpiar archivo temporal y sesión
                try:
                    os.unlink(word_file_path)
                    print("✅ DEBUG: Archivo temporal eliminado")
                except Exception as e:
                    print(f"⚠️ DEBUG: Error al eliminar archivo temporal: {e}")
                
                request.session.pop('word_file_path', None)
                request.session.pop('word_generado', None)
                
                return response
            else:
                print("❌ DEBUG: Archivo Word no encontrado en la ruta")
                messages.error(request, "El archivo Word no se encontró. Por favor, genera la ficha nuevamente.")
                return redirect('oferta:crear_oferta')
        else:
            print("❌ DEBUG: No hay Word en sesión para descargar")
            messages.error(request, "No hay un documento Word disponible para descargar. Crea una ficha primero.")
            return redirect('oferta:crear_oferta')

    except Exception as e:
        print(f"❌ ERROR en descargar_word_oferta: {str(e)}")
        import traceback
        print(f"❌ TRACEBACK: {traceback.format_exc()}")
        messages.error(request, f"Error al generar el documento Word: {str(e)}")
        return redirect('oferta:crear_oferta')

# ------------------ LIMPIAR ARCHIVOS TEMPORALES ------------------
@login_required
def limpiar_archivos_temporales(request):
    """
    Limpiar archivos temporales de PDFs y Words
    """
    # Limpiar PDF temporal si existe
    pdf_path = request.session.get('ultimo_pdf_path')
    if pdf_path and os.path.exists(pdf_path):
        try:
            os.unlink(pdf_path)
        except:
            pass
    
    # Limpiar Word temporal si existe
    word_path = request.session.get('word_file_path')
    if word_path and os.path.exists(word_path):
        try:
            os.unlink(word_path)
        except:
            pass
    
    # Limpiar toda la sesión relacionada con la última ficha
    keys_to_clear = [
        'ultimo_pdf_path',
        'word_file_path', 
        'word_generado',
        'ultimo_tipo_oferta', 'ultimo_tipo_acceso', 'ultimo_codigo_formacion',
        'ultimo_nombre_programa', 'ultimo_version', 'ultimo_duracion',
        'ultimo_fecha_inicio', 'ultimo_fecha_fin', 'ultimo_cupo',
        'ultimo_modalidad', 'ultimo_departamento', 'ultimo_municipio',
        'ultimo_direccion', 'ultimo_nombre_responsable', 'ultimo_tipo_identificacion',
        'ultimo_numero_documento', 'ultimo_correo_responsable',
        'ultimo_empresa_solicitante', 'ultimo_subsector_economico',
        'ultimo_programas_especiales', 'ultimo_convenio', 'ultimo_ambiente',
        'ultimo_dias_programacion', 'ultimo_horario_formacion',
        'ultimo_fecha_mes1', 'ultimo_fecha_mes2',
        'ultimo_codigo_solicitud', 'ultimo_codigo_ficha'
    ]
    for key in keys_to_clear:
        request.session.pop(key, None)
    
    return redirect('oferta:crear_oferta')