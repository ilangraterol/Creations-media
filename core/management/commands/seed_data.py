import logging
from django.core.management.base import BaseCommand
from core.models import Language, VideoFormat, GlobalConfig
from templates_manager.models import Template

logger = logging.getLogger(__name__)


class Command(BaseCommand):
    help = 'Inicializa datos base del sistema'

    def handle(self, *args, **options):
        self.stdout.write('Inicializando datos base...')
        
        languages = [
            {'code': 'es', 'name': 'Español Latino', 'tts_code': 'es', 'is_default': True},
            {'code': 'en', 'name': 'Inglés', 'tts_code': 'en', 'is_default': False},
            {'code': 'pt', 'name': 'Portugués', 'tts_code': 'pt', 'is_default': False},
        ]
        
        for lang_data in languages:
            lang, created = Language.objects.update_or_create(
                code=lang_data['code'],
                defaults=lang_data
            )
            if created:
                self.stdout.write(f'Idioma creado: {lang.name}')
        
        video_formats = [
            {'name': 'YouTube Shorts', 'width': 1080, 'height': 1920, 'orientation': 'vertical'},
            {'name': 'TikTok / Reels', 'width': 1080, 'height': 1920, 'orientation': 'vertical'},
            {'name': 'YouTube Landscape HD', 'width': 1920, 'height': 1080, 'orientation': 'horizontal'},
            {'name': 'Facebook Feed HD', 'width': 1280, 'height': 720, 'orientation': 'horizontal'},
            {'name': 'Instagram Square', 'width': 1080, 'height': 1080, 'orientation': 'square'},
            {'name': 'Instagram Stories', 'width': 1080, 'height': 1920, 'orientation': 'vertical'},
            {'name': 'YouTube 4K UHD', 'width': 3840, 'height': 2160, 'orientation': 'horizontal'},
            {'name': 'Twitter / X Video', 'width': 1280, 'height': 720, 'orientation': 'horizontal'},
            {'name': 'LinkedIn Video', 'width': 1920, 'height': 1080, 'orientation': 'horizontal'},
            {'name': 'YouTube Vertical 9:16', 'width': 1080, 'height': 1920, 'orientation': 'vertical'},
        ]
        
        for format_data in video_formats:
            fmt, created = VideoFormat.objects.update_or_create(
                name=format_data['name'],
                defaults=format_data
            )
            if created:
                self.stdout.write(f'Formato creado: {fmt.name}')
        
        default_lang = Language.objects.filter(is_default=True).first()
        default_format = VideoFormat.objects.filter(orientation='vertical').first()
        
        if not GlobalConfig.objects.exists():
            GlobalConfig.objects.create(
                language=default_lang,
                video_format=default_format,
                estimated_duration=60,
                narration_speed=1.0,
                pexels_enabled=True,
                pixabay_enabled=True,
                unsplash_enabled=True,
                youtube_audio_enabled=True,
            )
            self.stdout.write(self.style.SUCCESS('Configuración global creada'))
        
        templates = [
            {
                'name': 'Intro Educativo',
                'description': 'Plantilla básica para videos educativos',
                'duration': 60,
                'scenes_count': 5,
                'prompt_base': 'Video educativo sobre {topic}',
                'narrative_structure': '{"intro": 1, "development": 3, "conclusion": 1}',
                'visual_style': 'Profesional y moderno',
                'content_type': 'educativo'
            },
            {
                'name': 'Tutorial Rápido',
                'description': 'Tutorial rápido de 30 segundos',
                'duration': 30,
                'scenes_count': 3,
                'prompt_base': 'Tutorial de {topic}',
                'narrative_structure': '{"intro": 1, "main": 1, "conclusion": 1}',
                'visual_style': 'Dinámico',
                'content_type': 'tutorial'
            },
        ]
        
        for template_data in templates:
            Template.objects.get_or_create(
                name=template_data['name'],
                defaults=template_data
            )
            self.stdout.write(f'Plantilla creada: {template_data["name"]}')
        
        self.stdout.write(self.style.SUCCESS('Datos base inicializados correctamente'))
