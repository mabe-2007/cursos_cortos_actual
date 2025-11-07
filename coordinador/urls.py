# reportes/urls.py
from django.urls import path
from . import views

app_name = 'coordinador'  # ← ¡ES CRUCIAL!

urlpatterns = [
    path('inscripciones/', views.reporte_inscripciones, name='reportesco'),
    path('generar-excel/', views.generar_reporte_excel, name='generar_reporte_excel'),
    path('consultar/', views.consultarco, name='consultarco'),
    path('cambiar-estado/<int:ficha_id>/<str:nuevo_estado>/', 
         views.cambiar_estado_ficha, 
         name='cambiar_estado_ficha'),
    path('consultar-archivos/', views.consultar_archivos, name='consultar_archivos'),
]