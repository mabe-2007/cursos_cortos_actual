# oferta/models.py

from django.db import models
from django.core.files.storage import FileSystemStorage
from usuarios.models import Persona  # Solo necesitamos Persona de usuarios


def subir_a_carpeta_oferta(instance, filename):
    """
    Guarda los archivos en: media/documentos_oferta/OFERTA-{codigo_solicitud}/nombre_archivo.ext
    """
    codigo_solicitud = instance.codigo_solicitud or "sin_codigo"
    return f'documentos_oferta/OFERTA-{codigo_solicitud}/{filename}'


# === Modelo Area (definido localmente en esta app) ===

class Area(models.Model):
    nombre = models.CharField(max_length=100, unique=True)

    def __str__(self):
        return self.nombre

# === Modelos de catálogo ===

class Modalidad(models.Model):
    tipo_modalidad = models.CharField(max_length=20)

    def __str__(self):
        return self.tipo_modalidad


class Departamentos(models.Model):
    nombre = models.CharField(max_length=100)
    codigo_dane = models.CharField(max_length=3, blank=True, null=True)

    def __str__(self):
        return self.nombre


class Municipios(models.Model):
    nombre = models.CharField(max_length=100)
    departamento = models.ForeignKey(Departamentos, on_delete=models.CASCADE)

    def __str__(self):
        return self.nombre
    

class ProgramasEspeciales(models.Model):
    nombre = models.CharField(max_length=100)

    def __str__(self):
        return self.nombre

    class Meta:
        verbose_name = "Programa Especial"
        verbose_name_plural = "Programas Especiales"


class ProgramaFormacion(models.Model):
    codigo = models.CharField(max_length=100)
    nombre = models.CharField(max_length=100)
    version = models.CharField(max_length=20)
    duracion = models.CharField(max_length=20)
    area = models.ForeignKey(
        Area,  # 👈 Ahora apunta al Area definido arriba en este mismo archivo
        on_delete=models.CASCADE,
        verbose_name="Área del programa",
        related_name="programas_formacion",
        null=True,
        blank=True
    )

    def __str__(self):
        return f"{self.nombre} ({self.codigo})"

    class Meta:
        verbose_name = "Programa de Formación"
        verbose_name_plural = "Programas de Formación"


class Programa(models.Model):
    nombre = models.CharField(max_length=100)

    def __str__(self):
        return self.nombre


class Jornada(models.Model):
    nombre = models.CharField(max_length=100)

    def __str__(self):
        return self.nombre


# === Modelo principal: Ficha de Caracterización ===

class FichaCaracterizacion(models.Model):
    # Información Básica del Programa
    codigo_formacion = models.CharField(max_length=50)
    nombre_programa = models.CharField(max_length=255)
    version = models.CharField(max_length=50)
    duracion = models.IntegerField(help_text="Duración en horas")

    # Fechas y Cupo
    fecha_inicio = models.DateField()
    cupo = models.IntegerField()
    fecha_mes1 = models.DateField()
    fecha_mes2 = models.DateField(null=True, blank=True)
    fecha_fin = models.DateField()

    # Ubicación y Dirección
    modalidad = models.ForeignKey(Modalidad, on_delete=models.CASCADE)
    departamento = models.ForeignKey(Departamentos, on_delete=models.CASCADE)
    municipio = models.ForeignKey(Municipios, on_delete=models.CASCADE)
    direccion = models.TextField()

    # Información del Responsable
    nombre_responsable = models.CharField(max_length=255)
    correo_responsable = models.EmailField()
    tipo_identificacion = models.CharField(max_length=50, verbose_name="Tipo de identificación (ej. CC)")
    numero_documento = models.CharField(max_length=50)

    # Empresa y Sector
      # Empresa y Sector (opcionales para ofertas abiertas)
    empresa_solicitante = models.CharField(
        max_length=255,
        null=True,
        blank=True,
        help_text="Obligatorio solo para ofertas cerradas"
    )
    subsector_economico = models.CharField(max_length=255)
    programas_especiales = models.ForeignKey(ProgramasEspeciales, on_delete=models.CASCADE)
    convenio = models.CharField(max_length=255, null=True, blank=True)
    ambiente = models.CharField(max_length=255)

    # Horario y Días
    dias_programacion = models.CharField(max_length=255, help_text="Ej: Lunes, Miércoles, Viernes")
    horario_formacion = models.CharField(max_length=255)

    # Identificadores Únicos
    codigo_solicitud = models.CharField(max_length=50, unique=True, null=True, blank=True)
    codigo_ficha = models.CharField(max_length=50, unique=True, null=True, blank=True)

      # Archivos Adjuntos (opcionales para ofertas abiertas)
    carta_empresa = models.FileField(
        upload_to=subir_a_carpeta_oferta,
        null=True,
        blank=True,
        help_text="Carta de solicitud de la empresa (requerida solo en ofertas cerradas)"
    )
    carta_empresa_tipo = models.CharField(max_length=100, blank=True, null=True)
    carta_empresa_base64 = models.TextField(blank=True, null=True)

    firma_instructor = models.FileField(
        upload_to=subir_a_carpeta_oferta,
        null=True,
        blank=True,
        default='default.png'
    )
    firma_instructor_tipo = models.CharField(max_length=100, blank=True, null=True)
    firma_instructor_base64 = models.TextField(blank=True, null=True)

    instructor = models.ForeignKey(
        Persona,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name="Instructor",
        related_name="fichas_creadas"
    )
    archivo_word = models.FileField(upload_to='fichas_word/', null=True, blank=True)
    archivo_pdf = models.FileField(upload_to='fichas_pdf/', null=True, blank=True)

    solicitante = models.ForeignKey(
        Persona,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name="Solicitante",
        related_name="fichas_solicitadas"
    )

    # Observaciones
    observacion = models.TextField(blank=True, null=True, verbose_name="Observación")
    observacion_para_instructor = models.BooleanField(
        default=False,
        verbose_name="Observación visible solo para Instructor"
    )
    # Archivo adjunto al rechazar (por el coordinador)
    archivo_rechazo = models.FileField(
        upload_to='rechazos/',
        null=True,
        blank=True,
        verbose_name="Archivo de rechazo"
    )
    # Estado
    ESTADO_CHOICES = [
        ('pendiente', 'Pendiente'),
        ('aprobado', 'Aprobado'),
        ('rechazado', 'Rechazado'),
        ('en_revision', 'En Revisión'),
        ('finalizado', 'Finalizado'),
    ]
    estado = models.CharField(
        max_length=20,
        choices=ESTADO_CHOICES,
        default='pendiente',
        verbose_name="Estado de la solicitud"
    )

    # Tipo de Acceso
    TIPO_ACCESO_CHOICES = [
        ('abierta', 'Abierta (Coordinador)'),
        ('cerrada', 'Cerrada (Funcionario)'),
    ]
    tipo_acceso = models.CharField(max_length=10, choices=TIPO_ACCESO_CHOICES, verbose_name="Tipo de Acceso")

    # Tipo de Oferta
    TIPO_OFERTA_CHOICES = [
        ('regular', 'Regular'),
        ('campesena', 'Campesena'),
    ]
    tipo_oferta = models.CharField(max_length=20, choices=TIPO_OFERTA_CHOICES, verbose_name="Tipo de Oferta")

    coordinador = models.ForeignKey(
        Persona,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name="Coordinador",
        related_name="fichas_coordinadas"
    )

    def __str__(self):
        return f"{self.codigo_solicitud or 'Sin código'} - {self.nombre_programa}"

    class Meta:
        verbose_name = "Ficha de Caracterización"
        verbose_name_plural = "Fichas de Caracterización"
        ordering = ['-fecha_inicio']