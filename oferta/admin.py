from django.contrib import admin

# Register your models here.
from django.contrib import admin
from .models import FichaCaracterizacion

@admin.register(FichaCaracterizacion)
class FichaCaracterizacionAdmin(admin.ModelAdmin):
    list_display = ('codigo_formacion', 'nombre_programa', 'fecha_inicio')