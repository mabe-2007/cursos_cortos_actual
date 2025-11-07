# reportes/urls.py

from django.urls import path
from . import views

app_name = 'reportes'

urlpatterns = [
    path('inscripciones/', views.reporte_inscripciones, name='reporte_inscripciones'),
    path('generar-excel/', views.generar_reporte_excel, name='generar_reporte_excel'),
    path('consultar/', views.consultar_solicitudes, name='consultar_solicitudes'),
]
