from django.db import models
from templates_manager.models import Template
from core.models import Language


class VideoContent(models.Model):
    STATUS_CHOICES = [
        ('PENDING', 'Pendiente'),
        ('PROCESSING', 'Procesando'),
        ('DONE', 'Completado'),
        ('ERROR', 'Error'),
    ]

    topic = models.CharField(max_length=500, verbose_name='Tema')
    title = models.CharField(max_length=300, blank=True, verbose_name='Título')
    short_description = models.TextField(blank=True, verbose_name='Descripción corta')
    long_description = models.TextField(blank=True, verbose_name='Descripción larga')
    tags = models.TextField(blank=True, verbose_name='Tags')
    meta_tags = models.TextField(blank=True, verbose_name='Meta tags')
    script = models.TextField(blank=True, verbose_name='Script del video')
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='PENDING',
        verbose_name='Estado'
    )
    template = models.ForeignKey(
        Template,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name='Plantilla'
    )
    language = models.ForeignKey(
        Language,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name='Idioma'
    )
    error_message = models.TextField(blank=True, verbose_name='Mensaje de error')
    retry_count = models.IntegerField(default=0, verbose_name='Intentos')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Contenido de Video'
        verbose_name_plural = 'Contenidos de Video'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.topic} - {self.title}" if self.title else self.topic
