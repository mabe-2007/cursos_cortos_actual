# solicitudes/views.py

from django.shortcuts import render, get_object_or_404, redirect
from django.db.models import Q
from datetime import datetime
from oferta.models import FichaCaracterizacion
from django.contrib import messages
from django.contrib.auth.decorators import login_required


def consultar_solicitudes(request):
    q = request.GET.get('q', '').strip()

    fichas = FichaCaracterizacion.objects.all().order_by('-fecha_inicio')

    if q:
        filtros_texto = (
            Q(nombre_programa__icontains=q) |
            Q(codigo_solicitud__icontains=q) |
            Q(departamento__nombre__icontains=q) |
            Q(municipio__nombre__icontains=q)
        )

        filtros_fecha = Q()
        formatos_fecha = ['%d/%m/%Y', '%Y-%m-%d', '%d-%m-%Y', '%m/%d/%Y']

        for formato in formatos_fecha:
            try:
                fecha = datetime.strptime(q, formato).date()
                filtros_fecha |= Q(fecha_inicio=fecha)
                break
            except ValueError:
                continue

        fichas = fichas.filter(filtros_texto | filtros_fecha)

    context = {
        'fichas': fichas,
        'q': q,
    }

    if request.headers.get('HX-Request'):
        return render(request, 'tabla_resultados.html', context)

    return render(request, 'consultar.html', context)


def detalle_ficha(request, ficha_id):
    ficha = get_object_or_404(FichaCaracterizacion, id=ficha_id)
    return render(request, 'detalle_ficha.html', {'ficha': ficha})


@login_required
def subir_documento(request, ficha_id):
    """
    Vista para subir documentos a una ficha específica
    """
    ficha = get_object_or_404(FichaCaracterizacion, id=ficha_id)
    
    if request.method == 'POST':
        tipo_documento = request.POST.get('tipo_documento')
        archivo = request.FILES.get('archivo')
        
        # Validar que se haya seleccionado un archivo
        if not archivo:
            messages.error(request, "❌ Debes seleccionar un archivo.")
            return redirect('solicitudes:detalle_ficha', ficha_id=ficha_id)
        
        # Validar tipo de archivo según el documento
        if tipo_documento == 'word':
            if not archivo.name.lower().endswith(('.docx', '.doc')):
                messages.error(request, "❌ Solo se permiten archivos Word (.docx, .doc)")
                return redirect('solicitudes:detalle_ficha', ficha_id=ficha_id)
            
        elif tipo_documento == 'pdf':
            if not archivo.name.lower().endswith('.pdf'):
                messages.error(request, "❌ Solo se permiten archivos PDF (.pdf)")
                return redirect('solicitudes:detalle_ficha', ficha_id=ficha_id)
                
        elif tipo_documento == 'excel':
            if not archivo.name.lower().endswith(('.xlsx', '.xls')):
                messages.error(request, "❌ Solo se permiten archivos Excel (.xlsx, .xls)")
                return redirect('solicitudes:detalle_ficha', ficha_id=ficha_id)
        else:
            messages.error(request, "❌ Tipo de documento no válido.")
            return redirect('solicitudes:detalle_ficha', ficha_id=ficha_id)
        
        # Guardar el archivo en el campo correspondiente
        try:
            if tipo_documento == 'word':
                ficha.archivo_word = archivo
                mensaje_tipo = "Word"
            elif tipo_documento == 'pdf':
                ficha.archivo_pdf = archivo
                mensaje_tipo = "PDF"
            elif tipo_documento == 'excel':
                # Si no tienes un campo específico para Excel, puedes usar uno existente o crear uno
                # Por ahora, mostrar mensaje informativo
                messages.info(request, "ℹ️ La funcionalidad para subir archivos Excel estará disponible próximamente.")
                return redirect('solicitudes:detalle_ficha', ficha_id=ficha_id)
            
            # Guardar los cambios en la base de datos
            ficha.save()
            messages.success(request, f"✅ Documento {mensaje_tipo} subido exitosamente.")
            
        except Exception as e:
            messages.error(request, f"❌ Error al subir el archivo: {str(e)}")
    
    # Redirigir de vuelta a la página de detalle de la ficha
    return redirect('solicitudes:detalle_ficha', ficha_id=ficha_id)