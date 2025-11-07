from django.urls import path
from . import views

app_name = 'solicitudes'

urlpatterns = [
    path('', views.consultar_solicitudes, name='consultar_solicitudes'),
    path('ficha/<int:ficha_id>/', views.detalle_ficha, name='detalle_ficha'),
    path('subir-documento/<int:ficha_id>/', views.subir_documento, name='subir_documento'),
    
]