# coordinador/views.py

from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.http import HttpResponse
from django.core.files.storage import default_storage
from django.core.files.base import ContentFile
import os
from datetime import datetime
from oferta.models import FichaCaracterizacion
from usuarios.models import Persona
import pandas as pd
from django.shortcuts import get_object_or_404, redirect
from django.contrib import messages
from .models import EstadoFicha
from django.conf import settings  # consultar archivos
from django.utils.safestring import mark_safe  # consultar archivos


@login_required
def cambiar_estado_ficha(request, ficha_id, nuevo_estado):
    estados_validos = ['aprobado', 'rechazado']
    if nuevo_estado not in estados_validos:
        messages.error(request, "Estado no válido.")
        return redirect('coordinador:consultarco')

    # Obtenemos la ficha original
    ficha_original = get_object_or_404(FichaCaracterizacion, id=ficha_id)

    # Obtenemos o creamos el registro de estado
    estado_ficha, created = EstadoFicha.objects.get_or_create(ficha=ficha_original)

    # Validamos que se pueda modificar
    if estado_ficha.estado not in ['pendiente', 'en_revision']:
        messages.warning(request, f"No se puede modificar. Estado actual: {estado_ficha.get_estado_display()}")
        return redirect('coordinador:consultarco')

    # ✅ Si se está rechazando, guardar observación (opcional) y archivo
    if nuevo_estado == 'rechazado':
        # Observación ya NO es obligatoria
        observacion = request.POST.get('observacion_rechazo', '').strip()
        estado_ficha.observacion_rechazo = observacion  # Puede estar vacía

        # Manejar el archivo adjunto (opcional)
        archivo = request.FILES.get('archivo_rechazo')
        if archivo:
            upload_dir = 'rechazos/'
            os.makedirs(os.path.join(settings.MEDIA_ROOT, upload_dir), exist_ok=True)
            
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            extension = os.path.splitext(archivo.name)[1]
            nombre_archivo = f"rechazo_{ficha_original.id}_{timestamp}{extension}"
            ruta_completa = os.path.join(upload_dir, nombre_archivo)
            
            file_path = default_storage.save(ruta_completa, ContentFile(archivo.read()))
            ficha_original.archivo_rechazo = file_path
            ficha_original.save()  # Guardar el archivo en la ficha original

    # ✅ Actualizamos el estado en EstadoFicha
    estado_ficha.estado = nuevo_estado
    estado_ficha.aprobado_por = request.user
    estado_ficha.save()

    # ✅ Actualizamos el estado en la ficha original
    ficha_original.estado = nuevo_estado
    ficha_original.save()

    accion = "aprobada" if nuevo_estado == "aprobado" else "rechazada"
    messages.success(request, f"La ficha ha sido {accion} exitosamente.")

    return redirect('coordinador:consultarco')


@login_required
def reporte_inscripciones(request):
    """
    Vista que muestra solo los totales de fichas: regular, campesena y total.
    """
    total_regular = FichaCaracterizacion.objects.filter(tipo_oferta='regular').count()
    total_campesena = FichaCaracterizacion.objects.filter(tipo_oferta='campesena').count()
    total_general = total_regular + total_campesena

    context = {
        'total_regular': total_regular,
        'total_campesena': total_campesena,
        'total_general': total_general,
    }

    return render(request, 'coordinador/reportesco.html', context)


@login_required
def generar_reporte_excel(request):
    tipo = request.GET.get('tipo', 'todos')
    fecha_inicio = request.GET.get('fecha_inicio')
    fecha_fin = request.GET.get('fecha_fin')

    fichas = FichaCaracterizacion.objects.all()

    if tipo == 'regular':
        fichas = fichas.filter(tipo_oferta='regular')
        nombre_archivo = 'reporte_regular.xlsx'
    elif tipo == 'campesena':
        fichas = fichas.filter(tipo_oferta='campesena')
        nombre_archivo = 'reporte_campesena.xlsx'
    else:
        nombre_archivo = 'reporte_todos.xlsx'

    if fecha_inicio and fecha_fin:
        fichas = fichas.filter(fecha_inicio__gte=fecha_inicio, fecha_inicio__lte=fecha_fin)
        nombre_archivo = f'reporte_{tipo}_{fecha_inicio}_a_{fecha_fin}.xlsx'
    elif fecha_inicio:
        fichas = fichas.filter(fecha_inicio__gte=fecha_inicio)
        nombre_archivo = f'reporte_{tipo}_desde_{fecha_inicio}.xlsx'
    elif fecha_fin:
        fichas = fichas.filter(fecha_inicio__lte=fecha_fin)
        nombre_archivo = f'reporte_{tipo}_hasta_{fecha_fin}.xlsx'

    data = []
    for f in fichas:
        data.append({
            'Tipo de Oferta': f.tipo_oferta,
            'Nombre del Programa': f.nombre_programa,
            'Fecha de Inicio': f.fecha_inicio.strftime('%d/%m/%Y') if f.fecha_inicio else '',
            'Estado': f.estado,
            'Solicitante': f.solicitante.username if f.solicitante else 'Sin asignar',
            'Documento': f.solicitante.numero_identificacion if f.solicitante and f.solicitante.numero_identificacion else 'N/A',
        })

    df = pd.DataFrame(data)

    response = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    response['Content-Disposition'] = f'attachment; filename="{nombre_archivo}"'

    with pd.ExcelWriter(response, engine='openpyxl') as writer:
        df.to_excel(writer, index=False, sheet_name='Reporte')

    return response


# Las funciones consultarco y consultar_archivos las dejamos intactas
# (aunque deberían estar en coordinador/views.py, no en reportes)

def consultarco(request):
    fichas = FichaCaracterizacion.objects.select_related('solicitante', 'estado_coordinador').all().order_by('-fecha_inicio')
    return render(request, 'coordinador/consultarco.html', {
        'fichas': fichas,
    })


def consultar_archivos(request):
    media_root = settings.MEDIA_ROOT
    elementos = []

    for item in os.listdir(media_root):
        ruta_completa = os.path.join(media_root, item)
        ruta_relativa = item
        url = os.path.join(settings.MEDIA_URL, ruta_relativa).replace('\\', '/')
        es_carpeta = os.path.isdir(ruta_completa)

        if es_carpeta:
            tipo_icono = 'carpeta'
        elif item.lower().endswith(('.xlsx', '.xls')):
            tipo_icono = 'excel'
        elif item.lower().endswith('.pdf'):
            tipo_icono = 'pdf'
        elif item.lower().endswith(('.jpg', '.jpeg', '.png', '.gif')):
            tipo_icono = 'imagen'
        elif item.lower().endswith('.csv'):
            tipo_icono = 'csv'
        elif item.lower().endswith('.txt'):
            tipo_icono = 'txt'
        else:
            tipo_icono = 'archivo'

        elementos.append({
            'nombre': item,
            'ruta': ruta_relativa,
            'url': url if not es_carpeta else None,
            'es_carpeta': es_carpeta,
            'tipo_icono': tipo_icono
        })

    seleccionado = request.GET.get('ver')
    contenido_seleccionado = None

    if seleccionado:
        ruta_seleccionada = os.path.join(media_root, seleccionado)

        if os.path.isdir(ruta_seleccionada):
            archivos_internos = []
            for dirpath, dirnames, filenames in os.walk(ruta_seleccionada):
                for filename in filenames:
                    ruta_completa = os.path.join(dirpath, filename)
                    ruta_relativa = os.path.relpath(ruta_completa, media_root)
                    url = os.path.join(settings.MEDIA_URL, ruta_relativa).replace('\\', '/')
                    if filename.lower().endswith(('.jpg', '.jpeg', '.png', '.gif')):
                        tipo = 'imagen'
                    elif filename.lower().endswith('.pdf'):
                        tipo = 'pdf'
                    elif filename.lower().endswith(('.xlsx', '.xls')):
                        tipo = 'excel'
                    elif filename.lower().endswith('.csv'):
                        tipo = 'csv'
                    elif filename.lower().endswith('.txt'):
                        tipo = 'txt'
                    else:
                        tipo = 'archivo'

                    archivos_internos.append({
                        'nombre': filename,
                        'url': url,
                        'ruta': ruta_relativa,
                        'tipo': tipo
                    })
            contenido_seleccionado = {
                'tipo_contenido': 'carpeta',
                'nombre': seleccionado,
                'archivos': archivos_internos
            }
        else:
            extension = seleccionado.split('.')[-1].lower() if '.' in seleccionado else ''
            url_archivo = os.path.join(settings.MEDIA_URL, seleccionado).replace('\\', '/')
            preview = None

            try:
                if extension in ['xlsx', 'xls']:
                    df = pd.read_excel(ruta_seleccionada)
                    preview = mark_safe(df.to_html(classes='preview-table', escape=False))
                elif extension == 'csv':
                    df = pd.read_csv(ruta_seleccionada)
                    preview = mark_safe(df.to_html(classes='preview-table', escape=False))
                elif extension == 'txt':
                    with open(ruta_seleccionada, 'r', encoding='utf-8') as f:
                        contenido = f.read()
                        preview = mark_safe(f"<pre>{contenido}</pre>")
                elif extension == 'pdf':
                    preview = 'pdf'
                elif extension in ['jpg', 'jpeg', 'png', 'gif']:
                    preview = 'imagen'
                else:
                    preview = None
            except Exception as e:
                preview = f"Error al cargar el archivo: {str(e)}"

            contenido_seleccionado = {
                'tipo_contenido': 'archivo',
                'nombre': seleccionado,
                'url': url_archivo,
                'preview': preview,
                'extension': extension
            }

    return render(request, 'coordinador/consultar_archivos.html', {
        'elementos': elementos,
        'contenido_seleccionado': contenido_seleccionado,
        'seleccionado': seleccionado
    })