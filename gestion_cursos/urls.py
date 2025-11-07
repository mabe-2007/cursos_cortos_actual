# gestion_cursos/urls.py
from django.contrib import admin
from django.urls import path, include
from django.contrib.auth import views as auth_views
from django.conf import settings 
from django.conf.urls.static import static 

urlpatterns = [
    path('admin/', admin.site.urls),
    path('inscripciones/', include('inscripciones.urls')),
    path('oferta/', include('oferta.urls')), 
    path('accounts/login/', auth_views.LoginView.as_view(template_name='usuarios/login.html'), name='login'),
    path('accounts/', include('django.contrib.auth.urls')),  # 👈 Opcional, para logout, reset pass, etc.
    path('usuarios/', include('usuarios.urls')),
    path('home/', include('home.urls')),
    path('solicitudes/', include('solicitudes.urls')),
    path('reportes/', include('reportes.urls')),
    path('coordinador/', include('coordinador.urls')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)