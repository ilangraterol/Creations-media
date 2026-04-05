from django.contrib import admin
from .models import Template


@admin.register(Template)
class TemplateAdmin(admin.ModelAdmin):
    list_display = ['name', 'video_format', 'duration', 'scenes_count', 'status', 'created_at']
    list_filter = ['status', 'video_format']
    search_fields = ['name', 'description']
    list_editable = ['status']
    
    fieldsets = (
        ('Información General', {
            'fields': ('name', 'description', 'status')
        }),
        ('Configuración de Video', {
            'fields': ('video_format', 'duration', 'scenes_count', 'content_type')
        }),
        ('Estructura y Estilo', {
            'fields': ('prompt_base', 'narrative_structure', 'visual_style')
        }),
    )
