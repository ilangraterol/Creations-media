import os
import logging
import requests
from django.conf import settings
from youtube_search import YoutubeSearch

logger = logging.getLogger(__name__)


class MusicDownloader:
    def __init__(self):
        self.output_dir = os.path.join(settings.MEDIA_ROOT, 'music')
        os.makedirs(self.output_dir, exist_ok=True)
    
    def _clean_filename(self, name: str) -> str:
        import re
        name = name.strip()
        name = re.sub(r'[^\w\sáéíóúñÁÉÍÓÚÑ-]', '', name)
        name = name.replace(' ', '_')
        name = re.sub(r'-+', '_', name)
        return name[:80]
    
    def search_and_download(self, query: str, content_type: str = 'neutral', max_results: int = 5) -> list:
        from media_manager.models import MediaMusic
        
        results = []
        try:
            search_query = f"{query} royalty free music no copyright"
            search = YoutubeSearch(search_query, max_results=max_results)
            search_results = search.to_dict()
            
            for item in search_results:
                try:
                    video_id = item['thumbnails'][0].split('/')[-1].split('?')[0] if item.get('thumbnails') else ''
                    
                    music = MediaMusic.objects.create(
                        external_id=item['id'],
                        source='youtube',
                        title=item['title'],
                        artist=item.get('channel', 'Unknown'),
                        url=f"https://www.youtube.com{item['url_suffix']}",
                        content_type=content_type,
                        tags=query,
                        is_cached=False
                    )
                    results.append(music)
                except Exception as e:
                    logger.warning(f"Error processing result: {e}")
                    
        except Exception as e:
            logger.error(f"Search error: {e}")
        
        return results
    
    def download_music(self, music: 'MediaMusic') -> bool:
        try:
            import yt_dlp
            
            if not music.url:
                return False
            
            filename = self._clean_filename(f"{music.title}_{music.external_id}")
            base_path = os.path.join(self.output_dir, filename)
            
            ydl_opts = {
                'format': 'bestaudio[ext=m4a]/bestaudio[ext=webm]/bestaudio',
                'outtmpl': base_path,
                'quiet': True,
                'no_warnings': True,
                'progress_hooks': [lambda d: None],
            }
            
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(music.url, download=True)
                downloaded_file = ydl.prepare_filename(info)
                
                if downloaded_file and os.path.exists(downloaded_file):
                    final_path = base_path + '.mp3'
                    if not downloaded_file.endswith('.mp3'):
                        try:
                            import shutil
                            shutil.copy(downloaded_file, final_path)
                            os.remove(downloaded_file)
                        except:
                            final_path = downloaded_file
                    
                    music.local_path = final_path
                    music.is_cached = True
                    music.save()
                    return True
            
        except Exception as e:
            logger.error(f"Download error: {e}")
        
        return False
    
    def download_music_by_content_type(self, content_type: str) -> list:
        search_queries = {
            'educativo': 'calm educational background music',
            'tutorial': 'tutorial background music no copyright',
            'entretenimiento': 'upbeat fun music',
            'tecnologia': 'technology futuristic music',
            'negocios': 'business corporate music',
            'salud': 'wellness peaceful music',
            'estilo_vida': 'lifestyle chill music',
            'ciencia': 'discovery ambient music',
            'manualidades': 'creative craft music',
            'viajes': 'travel adventure music',
            'bienestar': 'relaxing meditation music',
            'motivacion': 'inspirational motivational music',
            'fitness': 'workout energy music',
            'cocina': 'cooking kitchen music',
            'neutral': 'royalty free background music',
        }
        
        query = search_queries.get(content_type, 'background music')
        results = self.search_and_download(query, content_type, max_results=3)
        
        downloaded = []
        for music in results:
            if self.download_music(music):
                downloaded.append(music)
        
        return downloaded
