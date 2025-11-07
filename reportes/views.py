# reportes/views.py

from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.http import HttpResponse
from oferta.models import FichaCaracterizacion
from usuarios.models import Persona
import pandas as pd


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

    return render(request, 'reporte_inscripciones.html', context)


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
            'Código Ficha': f.codigo_ficha,
            'Tipo de Oferta': f.get_tipo_oferta_display(), # Muestra "Regular" o "Campesena"
            'Nombre del Programa': f.nombre_programa,
            'Código del Programa': f.codigo_formacion,
            'Versión': f.version,
            'Duración (Horas)': f.duracion,
            'Fecha de Inicio': f.fecha_inicio.strftime('%d/%m/%Y') if f.fecha_inicio else '',
            'Fecha de Fin': f.fecha_fin.strftime('%d/%m/%Y') if f.fecha_fin else '',
            'Cupo de Aprendices': f.cupo,
            'Modalidad': f.modalidad.tipo_modalidad if f.modalidad else 'N/A',
            'Departamento': f.departamento.nombre if f.departamento else 'N/A',
            'Municipio': f.municipio.nombre if f.municipio else 'N/A',
            'Dirección de Ejecución': f.direccion,
            'Empresa Solicitante': f.empresa_solicitante,
            'Subsector Económico': f.subsector_economico,
            'Nombre del Responsable': f.nombre_responsable,
            'Correo del Responsable': f.correo_responsable,
            'Teléfono del Responsable': f.numero_documento, # Asumiendo que este campo almacena el teléfono
            'Tipo de Acceso': f.get_tipo_acceso_display(), # Muestra "Abierta (Coordinador)" o "Cerrada (Funcionario)"
            'Estado': f.get_estado_display(), # Muestra el texto legible del estado
            'Solicitante': f.solicitante.username if f.solicitante else 'Sin asignar',
            'Documento Solicitante': f.solicitante.numero_identificacion if f.solicitante and f.solicitante.numero_identificacion else 'N/A',
            'Observación': f.observacion or 'N/A',
        })

    df = pd.DataFrame(data)

    # Crear el objeto HttpResponse
    response = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    response['Content-Disposition'] = f'attachment; filename="{nombre_archivo}"'

    # Escribir el DataFrame en el archivo Excel
    with pd.ExcelWriter(response, engine='openpyxl') as writer:
        df.to_excel(writer, index=False, sheet_name='Reporte')

        # Opcional: Aplicar formato básico para mejorar la legibilidad
        workbook = writer.book
        worksheet = writer.sheets['Reporte']

        # Ajustar el ancho de las columnas automáticamente
        for column in worksheet.columns:
            max_length = 0
            column_letter = column[0].column_letter # Get the column name
            for cell in column:
                try:
                    if len(str(cell.value)) > max_length:
                        max_length = len(cell.value)
                except:
                    pass
            adjusted_width = min(max_length + 2, 50) # Limitar el ancho máximo a 50
            worksheet.column_dimensions[column_letter].width = adjusted_width

    return response


# CONSULTAR SOLICITUDES - Muestra todas las fichas al cargar
# CONSULTAR SOLICITUDES - Muestra solo las fichas aprobadas por el Coordinador
def consultar_solicitudes(request):
    fichas = FichaCaracterizacion.objects.select_related('solicitante').filter(estado='aprobado').order_by('-fecha_inicio')
    return render(request, 'consultar_solicitudes.html', {
        'fichas': fichas,
    })