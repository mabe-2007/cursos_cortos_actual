from django.db import models
from django.core.exceptions import ValidationError


# ------------ Formulario Aprendices ----------------- #
class Caracterizacion(models.Model):
    nombre = models.CharField(max_length=255, verbose_name="Tipo de Población")

    def _str_(self):
        return self.nombre

    class Meta:
        verbose_name = "Caracterización"
        verbose_name_plural = "Caracterizaciones"


# Validación para asegurar que solo se suban archivos PDF
def validate_pdf(value):
    if not value.name.endswith('.pdf'):
        raise ValidationError('Solo se permiten archivos PDF.')


class AspiranteTemporal(models.Model):
    nombre = models.CharField(max_length=100)
    apellido = models.CharField(max_length=100)
    
    id_caracterizacion = models.ForeignKey(
        'Caracterizacion',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name="Tipo de Población",
    )

    telefono = models.CharField(max_length=15, blank=True, null=True)
    
    tipo_identificacion = models.CharField(
        max_length=2,
        choices=[
            ('CC', 'Cédula de Ciudadanía'),
            ('TI', 'Tarjeta de Identidad'),
            ('CE', 'Cédula de Extranjería'),
            ('PA', 'Pasaporte'),
        ],
        verbose_name="Tipo de Identificación"
    )
    
    numero_identificacion = models.CharField(
        max_length=20,
        unique=True,
        verbose_name="Número de Identificación"
    )
    
    correo = models.EmailField()

    def upload_pdf_to(self, filename):
        """
        Guarda el PDF en: media/aspirantes_cc/<numero_identificacion>.pdf
        """
        numero = self.numero_identificacion.replace(" ", "").replace("-", "").replace(".", "")
        return f"aspirantes_cc/{numero}.pdf"

    pdf = models.FileField(
        upload_to=upload_pdf_to,
        validators=[validate_pdf],
        verbose_name="Documento PDF (PDF)"
    )

    fecha = models.DateTimeField(auto_now_add=True)

    def _str_(self):
        return f"{self.nombre} {self.apellido}"

    class Meta:
        verbose_name = "Aspirante Temporal"
        verbose_name_plural = "Aspirantes Temporales"