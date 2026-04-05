from django.db import models


class MediaImage(models.Model):
    SOURCE_CHOICES = [
        ('pexels', 'Pexels'),
        ('pixabay', 'Pixabay'),
        ('unsplash', 'Unsplash'),
        ('local', 'Local'),
    ]

    ORIENTATION_CHOICES = [
        ('vertical', 'Vertical'),
        ('horizontal', 'Horizontal'),
        ('square', 'Cuadrado'),
    ]

    external_id = models.CharField(max_length=200, blank=True, verbose_name='ID externo')
    source = models.CharField(max_length=20, choices=SOURCE_CHOICES, default='local', verbose_name='Fuente')
    url = models.URLField(blank=True, verbose_name='URL original')
    local_path = models.CharField(max_length=500, blank=True, verbose_name='Ruta local')
    thumbnail_path = models.CharField(max_length=500, blank=True, verbose_name='Ruta thumbnail')
    width = models.IntegerField(null=True, blank=True, verbose_name='Ancho')
    height = models.IntegerField(null=True, blank=True, verbose_name='Alto')
    orientation = models.CharField(max_length=20, choices=ORIENTATION_CHOICES, blank=True, verbose_name='Orientación')
    photographer = models.CharField(max_length=200, blank=True, verbose_name='Fotógrafo')
    tags = models.TextField(blank=True, verbose_name='Tags')
    is_cached = models.BooleanField(default=False, verbose_name='En cache')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Imagen'
        verbose_name_plural = 'Imágenes'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.source} - {self.external_id or self.id}"


class MediaMusic(models.Model):
    SOURCE_CHOICES = [
        ('youtube', 'YouTube Audio Library'),
        ('local', 'Local'),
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
        ('neutral', 'Neutral'),
    ]

    external_id = models.CharField(max_length=200, blank=True, verbose_name='ID externo')
    source = models.CharField(max_length=20, choices=SOURCE_CHOICES, default='local', verbose_name='Fuente')
    title = models.CharField(max_length=300, verbose_name='Título')
    artist = models.CharField(max_length=200, blank=True, verbose_name='Artista')
    url = models.URLField(blank=True, verbose_name='URL original')
    local_path = models.CharField(max_length=500, blank=True, verbose_name='Ruta local')
    duration = models.FloatField(null=True, blank=True, verbose_name='Duración (segundos)')
    tags = models.TextField(blank=True, verbose_name='Tags')
    content_type = models.CharField(
        max_length=100,
        choices=CONTENT_TYPE_CHOICES,
        default='neutral',
        verbose_name='Tipo de contenido'
    )
    is_cached = models.BooleanField(default=False, verbose_name='En cache')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Música'
        verbose_name_plural = 'Música'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.title} - {self.artist}"
