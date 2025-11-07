from django.urls import path
from . import views
from django.conf import settings
from django.conf.urls.static import static

app_name = 'oferta'

urlpatterns = [
    path('crear-oferta/', views.crear_oferta, name='crear_oferta'),
    path('programas-por-area/', views.programas_por_area, name='programas_por_area'),
    path('obtener-programa/', views.obtener_programa, name='obtener_programa'),
    # path('obtener-programa/', views.obtener_programa, name='obtener_programa'),
    path('descargar-word-oferta/', views.descargar_word_oferta, name='descargar_word_oferta'),
    path('limpiar-temporales/', views.limpiar_archivos_temporales, name='limpiar_archivos_temporales'),
]
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)    