from django.contrib import admin
from .models import Language, VideoFormat, GlobalConfig


@admin.register(Language)
class LanguageAdmin(admin.ModelAdmin):
    list_display = ['name', 'code', 'tts_code', 'is_active', 'is_default']
    list_filter = ['is_active', 'is_default']
    search_fields = ['name', 'code']


@admin.register(VideoFormat)
class VideoFormatAdmin(admin.ModelAdmin):
    list_display = ['name', 'width', 'height', 'orientation', 'is_active']
    list_filter = ['orientation', 'is_active']
    search_fields = ['name']


@admin.register(GlobalConfig)
class GlobalConfigAdmin(admin.ModelAdmin):
    fieldsets = (
        ('General', {
            'fields': ('language', 'video_format', 'estimated_duration', 'narration_speed')
        }),
        ('Fuentes de Imágenes', {
            'fields': ('pexels_enabled', 'pexels_api_key', 'pixabay_enabled', 'pixabay_api_key', 'unsplash_enabled', 'unsplash_access_key')
        }),
        ('Narración (TTS)', {
            'fields': ('use_deepgram', 'deepgram_api_key', 'deepgram_voice', 'use_gtts_fallback')
        }),
        ('Fuentes de Música', {
            'fields': ('youtube_audio_enabled',)
        }),
        ('Procesamiento', {
            'fields': ('max_workers', 'retry_attempts', 'retry_delay')
        }),
    )
    readonly_fields = []
    
    def has_add_permission(self, request):
        return not GlobalConfig.objects.exists()
    
    def has_delete_permission(self, request, obj=None):
        return False
