from django.contrib import admin
from .models import GeneratedVideo


@admin.register(GeneratedVideo)
class GeneratedVideoAdmin(admin.ModelAdmin):
    list_display = ['id', 'video_content', 'status', 'duration', 'resolution', 'created_at']
    list_filter = ['status', 'resolution']
    search_fields = ['video_content__topic', 'video_content__title']
    readonly_fields = ['created_at', 'updated_at']
    
    fieldsets = (
        ('Contenido', {
            'fields': ('video_content',)
        }),
        ('Archivo', {
            'fields': ('file_path', 'thumbnail_path', 'duration', 'resolution', 'file_size')
        }),
        ('Estado', {
            'fields': ('status', 'error_message')
        }),
        ('Fechas', {
            'fields': ('created_at', 'updated_at')
        }),
    )
