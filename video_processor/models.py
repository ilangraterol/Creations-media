from django.db import models
from content_generator.models import VideoContent


class GeneratedVideo(models.Model):
    STATUS_CHOICES = [
        ('PENDING', 'Pendiente'),
        ('PROCESSING', 'Procesando'),
        ('GENERATING_TTS', 'Generando audio'),
        ('DOWNLOADING_IMAGES', 'Descargando imágenes'),
        ('RENDERING', 'Renderizando'),
        ('DONE', 'Completado'),
        ('ERROR', 'Error'),
    ]

    video_content = models.ForeignKey(
        VideoContent,
        on_delete=models.CASCADE,
        related_name='generated_videos',
        verbose_name='Contenido de video'
    )
    file_path = models.CharField(max_length=500, blank=True, verbose_name='Ruta del archivo')
    thumbnail_path = models.CharField(max_length=500, blank=True, verbose_name='Ruta del thumbnail')
    duration = models.FloatField(null=True, blank=True, verbose_name='Duración (segundos)')
    resolution = models.CharField(max_length=20, blank=True, verbose_name='Resolución')
    file_size = models.BigIntegerField(null=True, blank=True, verbose_name='Tamaño (bytes)')
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='PENDING',
        verbose_name='Estado'
    )
    error_message = models.TextField(blank=True, verbose_name='Mensaje de error')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Video Generado'
        verbose_name_plural = 'Videos Generados'
        ordering = ['-created_at']

    def __str__(self):
        return f"Video: {self.video_content.topic}"
