from django.db import models
from core.models import VideoFormat
from media_manager.models import MediaMusic


class Template(models.Model):
    STATUS_CHOICES = [
        ('active', 'Activa'),
        ('inactive', 'Inactiva'),
    ]

    CONTENT_TYPE_CHOICES = [
        ('educativo', 'Educativo'),
        ('tutorial', 'Tutorial'),
        ('entretenimiento', 'Entretenimiento'),
        ('tecnologia', 'Tecnología'),
        ('negocios', 'Negocios'),
        ('salud', 'Salud'),
        ('estilo_vida', 'Estilo de Vida'),
        ('ciencia', 'Ciencia'),
        ('manualidades', 'Manualidades'),
        ('viajes', 'Viajes'),
        ('bienestar', 'Bienestar'),
        ('motivacion', 'Motivación'),
        ('fitness', 'Fitness'),
        ('cocina', 'Cocina'),
    ]

    name = models.CharField(max_length=200, verbose_name='Nombre')
    description = models.TextField(blank=True, verbose_name='Descripción')
    video_format = models.ForeignKey(
        VideoFormat,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name='Formato de video'
    )
    music = models.ForeignKey(
        MediaMusic,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name='Música asignada'
    )
    duration = models.IntegerField(default=60, verbose_name='Duración (segundos)')
    scenes_count = models.IntegerField(default=5, verbose_name='Número de escenas')
    prompt_base = models.TextField(
        blank=True,
        verbose_name='Prompt base para generación de contenido'
    )
    narrative_structure = models.TextField(
        blank=True,
        verbose_name='Estructura narrativa (JSON)'
    )
    visual_style = models.TextField(
        blank=True,
        verbose_name='Estilo visual'
    )
    content_type = models.CharField(
        max_length=100,
        choices=CONTENT_TYPE_CHOICES,
        blank=True,
        verbose_name='Tipo de contenido'
    )
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='active',
        verbose_name='Estado'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Plantilla'
        verbose_name_plural = 'Plantillas'
        ordering = ['-created_at']

    def __str__(self):
        return self.name
