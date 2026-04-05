from django.contrib import admin
from .models import VideoContent


@admin.register(VideoContent)
class VideoContentAdmin(admin.ModelAdmin):
    list_display = ['topic', 'title', 'status', 'template', 'language', 'retry_count', 'created_at']
    list_filter = ['status', 'language', 'template']
    search_fields = ['topic', 'title', 'script']
    readonly_fields = ['created_at', 'updated_at', 'retry_count']
    
    fieldsets = (
        ('Contenido', {
            'fields': ('topic', 'title', 'short_description', 'long_description', 'tags', 'meta_tags', 'script')
        }),
        ('Configuración', {
            'fields': ('template', 'language', 'status', 'error_message', 'retry_count')
        }),
        ('Fechas', {
            'fields': ('created_at', 'updated_at')
        }),
    )
