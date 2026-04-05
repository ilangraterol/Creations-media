import time
import logging
from django.core.management.base import BaseCommand
from content_generator.models import VideoContent
from video_processor.models import GeneratedVideo
from video_processor.services.video_generator import VideoGenerator

logger = logging.getLogger(__name__)


class Command(BaseCommand):
    help = 'Procesa videos pendientes encolados'

    def add_arguments(self, parser):
        parser.add_argument('--interval', type=int, default=5, help='Intervalo de procesamiento en segundos')
        parser.add_argument('--once', action='store_true', help='Ejecutar solo una vez')

    def handle(self, *args, **options):
        interval = options['interval']
        once = options['once']
        
        self.stdout.write(self.style.SUCCESS('Iniciando procesador de videos...'))
        
        while True:
            try:
                pending_contents = VideoContent.objects.filter(status='PENDING')
                
                for content in pending_contents:
                    self.stdout.write(f'Procesando contenido: {content.topic}')
                    
                    video_gen = VideoGenerator(content)
                    result = video_gen.generate_video()
                    
                    if result['success']:
                        self.stdout.write(self.style.SUCCESS(f'Video generado: {result["file_path"]}'))
                    else:
                        self.stdout.write(self.style.ERROR(f'Error: {result["error"]}'))
                
                if once:
                    break
                
                time.sleep(interval)
                
            except KeyboardInterrupt:
                self.stdout.write(self.style.WARNING('Deteniendo procesador...'))
                break
            except Exception as e:
                logger.error(f'Error en el procesador: {str(e)}')
                time.sleep(interval)
