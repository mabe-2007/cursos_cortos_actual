from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.contrib.auth.models import Group
from .models import TipoIdentificacion, Persona  # 👈 Area eliminado


class TipoIdentificacionAdmin(admin.ModelAdmin):
    list_display = ('id', 'nombre')


@admin.register(Persona)
class PersonaAdmin(UserAdmin):
    list_display = (
        'id', 'first_name', 'last_name', 'username', 'email',
        'is_staff', 'is_active', 'es_verificado', 'get_grupos'
    )

    def get_grupos(self, obj):
        return ", ".join([g.name for g in obj.groups.all()])
    get_grupos.short_description = "Grupos"


# Registra solo los modelos que existen
admin.site.register(TipoIdentificacion, TipoIdentificacionAdmin)

# Opcional: re-registrar Group si lo necesitas (aunque no es necesario)
admin.site.unregister(Group)
admin.site.register(Group)