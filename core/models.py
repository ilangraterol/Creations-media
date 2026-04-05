from django.db import models


class Language(models.Model):
    code = models.CharField(max_length=10, unique=True)
    name = models.CharField(max_length=100)
    tts_code = models.CharField(max_length=50)
    is_active = models.BooleanField(default=True)
    is_default = models.BooleanField(default=False)

    class Meta:
        verbose_name = 'Idioma'
        verbose_name_plural = 'Idiomas'

    def __str__(self):
        return self.name


class VideoFormat(models.Model):
    name = models.CharField(max_length=100)
    width = models.IntegerField()
    height = models.IntegerField()
    orientation = models.CharField(max_length=20, choices=[
        ('vertical', 'Vertical'),
        ('horizontal', 'Horizontal'),
    ])
    is_active = models.BooleanField(default=True)

    class Meta:
        verbose_name = 'Formato de Video'
        verbose_name_plural = 'Formatos de Video'

    def __str__(self):
        return f"{self.name} ({self.width}x{self.height})"


class GlobalConfig(models.Model):
    language = models.ForeignKey(
        Language, 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True,
        verbose_name='Idioma por defecto'
    )
    video_format = models.ForeignKey(
        VideoFormat,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name='Formato de video por defecto'
    )
    estimated_duration = models.IntegerField(
        default=60,
        verbose_name='Duración estimada (segundos)'
    )
    narration_speed = models.FloatField(
        default=1.0,
        verbose_name='Velocidad de narración'
    )
    pexels_enabled = models.BooleanField(default=True, verbose_name='Pexels API')
    pixabay_enabled = models.BooleanField(default=True, verbose_name='Pixabay API')
    unsplash_enabled = models.BooleanField(default=True, verbose_name='Unsplash API')
    youtube_audio_enabled = models.BooleanField(default=True, verbose_name='YouTube Audio Library')
    
    pexels_api_key = models.CharField(max_length=200, blank=True, verbose_name='Pexels API Key')
    pixabay_api_key = models.CharField(max_length=200, blank=True, verbose_name='Pixabay API Key')
    unsplash_access_key = models.CharField(max_length=200, blank=True, verbose_name='Unsplash Access Key')
    
    deepgram_api_key = models.CharField(max_length=200, blank=True, verbose_name='Deepgram API Key')
    deepgram_voice = models.CharField(max_length=100, default='aura-2-thalia-en', verbose_name='Voz Deepgram')
    use_deepgram = models.BooleanField(default=False, verbose_name='Usar Deepgram para narración')
    use_gtts_fallback = models.BooleanField(default=True, verbose_name='Usar gTTS si Deepgram falla')
    
    openai_api_key = models.CharField(max_length=200, blank=True, verbose_name='OpenAI API Key')
    openai_model = models.CharField(max_length=50, default='gpt-4o-mini', verbose_name='Modelo OpenAI')
    use_openai = models.BooleanField(default=True, verbose_name='Usar OpenAI para contenido')
    
    openrouter_api_key = models.CharField(max_length=200, blank=True, verbose_name='OpenRouter API Key')
    openrouter_model = models.CharField(max_length=100, default='openai/gpt-4o-mini', verbose_name='Modelo OpenRouter')
    use_openrouter = models.BooleanField(default=True, verbose_name='Usar OpenRouter para contenido')
    
    max_workers = models.IntegerField(default=2, verbose_name='Workers simultáneos')
    retry_attempts = models.IntegerField(default=3, verbose_name='Intentos de reintento')
    retry_delay = models.IntegerField(default=60, verbose_name='Delay entre reintentos (segundos)')

    class Meta:
        verbose_name = 'Configuración Global'
        verbose_name_plural = 'Configuración Global'

    def __str__(self):
        return "Configuración Global"

    def save(self, *args, **kwargs):
        if not self.pk and GlobalConfig.objects.exists():
            raise ValueError("Solo puede existir una configuración global")
        super().save(*args, **kwargs)
