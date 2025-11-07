# reportes/models.py

from django.conf import settings
from django.db import models

class Solicitud(models.Model):
    persona = models.ForeignKey(
        settings.AUTH_USER_MODEL,  # ← ¡Así es como se hace correctamente!
        on_delete=models.CASCADE,
        verbose_name="Persona"
    )

    nombre_programa = models.CharField(max_length=200, verbose_name="Nombre del Programa")
    estado = models.CharField(max_length=20, choices=[
        ('pendiente', 'Pendiente'),
        ('aprobado', 'Aprobado'),
        ('rechazado', 'Rechazado'),
    ], default='pendiente')
    fecha = models.DateField(verbose_name="Fecha de Solicitud")
    observacion = models.TextField(blank=True, null=True, verbose_name="Observación")

    def __str__(self):
        return f"{self.persona.username} - {self.nombre_programa}"