# coordinador/models.py

from django.db import models
from django.contrib.auth import get_user_model
from oferta.models import FichaCaracterizacion  # Importamos el modelo original

User = get_user_model()

class EstadoFicha(models.Model):
    ESTADOS = [
        ('pendiente', 'Pendiente'),
        ('en_revision', 'En Revisión'),
        ('aprobado', 'Aprobado'),
        ('rechazado', 'Rechazado'),
        ('finalizado', 'Finalizado'),
    ]

    ficha = models.OneToOneField(
        FichaCaracterizacion,
        on_delete=models.CASCADE,
        related_name='estado_coordinador',
        verbose_name="Ficha de Caracterización"
    )
    estado = models.CharField(
        max_length=20,
        choices=ESTADOS,
        default='pendiente',
        verbose_name="Estado actual"
    )
    aprobado_por = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='fichas_aprobadas',
        verbose_name="Aprobado/Rechazado por"
    )
    fecha_cambio = models.DateTimeField(
        auto_now=True,
        verbose_name="Última modificación"
    )
    observacion_rechazo = models.TextField(
        blank=True,
        null=True,
        verbose_name="Motivo del rechazo"
    )

    class Meta:
        verbose_name = "Estado de Ficha"
        verbose_name_plural = "Estados de Fichas"
        ordering = ['-fecha_cambio']

    def __str__(self):
        return f"{self.ficha.codigo_solicitud} - {self.get_estado_display()}"