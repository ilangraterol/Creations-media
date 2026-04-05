from django.contrib import admin
from .models import MediaImage, MediaMusic


@admin.register(MediaImage)
class MediaImageAdmin(admin.ModelAdmin):
    list_display = ['id', 'source', 'orientation', 'photographer', 'is_cached', 'created_at']
    list_filter = ['source', 'orientation', 'is_cached']
    search_fields = ['external_id', 'photographer', 'tags']
    readonly_fields = ['created_at']


@admin.register(MediaMusic)
class MediaMusicAdmin(admin.ModelAdmin):
    list_display = ['title', 'artist', 'source', 'duration', 'is_cached', 'created_at']
    list_filter = ['source', 'is_cached']
    search_fields = ['title', 'artist', 'tags']
    readonly_fields = ['created_at']
