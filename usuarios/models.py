from django.db import models
from django.contrib.auth.models import AbstractUser


class TipoIdentificacion(models.Model):
    nombre = models.CharField(max_length=50, unique=True)  # 👈 unique=True

    def __str__(self):
        return self.nombre

    class Meta:
        verbose_name = "Tipo de Identificación"
        verbose_name_plural = "Tipos de Identificación"
        ordering = ['nombre']  # 👈 orden alfabético

class Persona(AbstractUser):
    telefono = models.BigIntegerField(null=True, blank=True)
    tipo_identificacion = models.ForeignKey(
        TipoIdentificacion,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name='personas'  # Opcional: evita conflictos y permite TipoIdentificacion.personas.all()
    )
    numero_identificacion = models.CharField(max_length=50, null=True, blank=True)
    es_verificado = models.BooleanField(default=True)

    def __str__(self):  
        return f"{self.username} - {self.email}"

    class Meta:
        verbose_name = "Persona"
        verbose_name_plural = "Personas"