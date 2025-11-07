from django.urls import path
from . import views

app_name = 'usuarios'

urlpatterns = [
    path('login/', views.login_view, name='login'),
    path('incio/', views.ingresar, name='ingresar'),
    path('registro/', views.Registro.as_view(), name='registro'),
  
]