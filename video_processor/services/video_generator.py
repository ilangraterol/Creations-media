import os
import logging
from django.conf import settings
from PIL import Image, ImageDraw, ImageFont
from gtts import gTTS
from content_generator.models import VideoContent
from media_manager.services.media_downloader import MediaDownloader
from video_processor.models import GeneratedVideo
import threading
import imageio_ffmpeg

logger = logging.getLogger(__name__)

os.environ['OMP_NUM_THREADS'] = '1'
os.environ['MKL_NUM_THREADS'] = '1'

FFMPEG_EXE = imageio_ffmpeg.get_ffmpeg_exe()


class VideoGenerator:
    def __init__(self, video_content: VideoContent):
        self.video_content = video_content
        self.media_downloader = MediaDownloader()
        self.output_dir = os.path.join(settings.MEDIA_ROOT, 'videos')
        self.audio_dir = os.path.join(settings.MEDIA_ROOT, 'audio')
        os.makedirs(self.output_dir, exist_ok=True)
        os.makedirs(self.audio_dir, exist_ok=True)
    
    def _clean_filename(self, name: str) -> str:
        import re
        name = name.strip()
        name = re.sub(r'[^\w\sáéíóúñÁÉÍÓÚÑ-]', '', name)
        name = name.replace(' ', '-')
        name = re.sub(r'-+', '-', name)
        return name[:100]
    
    def generate_video(self) -> dict:
        video = None
        try:
            width = 720
            height = 1280
            duration = 10
            
            video = GeneratedVideo.objects.create(
                video_content=self.video_content,
                status='PROCESSING'
            )
            
            self.video_content.status = 'PROCESSING'
            self.video_content.save()
            
            # Generate TTS audio
            audio_path = self._generate_tts()
            
            # Get background music based on template
            music_path = self._get_template_music()
            
            # Create text image
            img_path = self._create_text_image(self.video_content.topic, width, height)
            
            # Create video
            output_path = self._create_simple_video(img_path, audio_path, music_path, duration, width, height, video.id)
            
            file_size = os.path.getsize(output_path) if os.path.exists(output_path) else 0
            
            video.file_path = output_path
            video.duration = duration
            video.resolution = f"{width}x{height}"
            video.file_size = file_size
            video.status = 'DONE'
            video.save()

            self.video_content.status = 'DONE'
            self.video_content.save()

            logger.info(f"Video generated: {output_path}")
            return {'success': True, 'video_id': video.id, 'file_path': output_path}
            
        except Exception as e:
            logger.error(f"Error: {str(e)}")
            if video:
                video.status = 'ERROR'
                video.error_message = str(e)
                video.save()
            
            self.video_content.status = 'ERROR'
            self.video_content.error_message = str(e)
            self.video_content.save()
            
            return {'success': False, 'error': str(e)}
    
    def _generate_tts(self) -> str:
        from core.models import GlobalConfig
        config = GlobalConfig.objects.first()
        
        text = self._clean_script_for_tts(self.video_content.script) if self.video_content.script else self.video_content.short_description[:500]
        if not text:
            text = f"Video sobre {self.video_content.topic}"
        
        # Try Deepgram with chunking for long text
        if config and config.use_deepgram and config.deepgram_api_key and len(text) <= 2000:
            try:
                return self._generate_deepgram_tts(text, config.deepgram_api_key, config.deepgram_voice)
            except Exception as e:
                logger.warning(f"Deepgram failed: {e}")
        
        # Use gTTS for long text or as fallback
        if config and config.use_gtts_fallback:
            return self._generate_gtts(text)
        
        return self._generate_gtts(text)
    
    def _clean_script_for_tts(self, script: str) -> str:
        lines = script.split('\n')
        clean_lines = []
        
        for line in lines:
            line = line.strip()
            
            # Skip scene headers
            if line.startswith('ESCENA'):
                continue
            
            # Convert "Punto clave X:" to just the content
            if 'Punto clave' in line:
                line = line.split(':', 1)[1] if ':' in line else ''
            
            # Remove bullets and convert to natural text
            line = line.replace('- ', '').replace('• ', '')
            
            if line:
                clean_lines.append(line)
        
        return ' '.join(clean_lines)
    
    def _generate_deepgram_tts(self, text: str, api_key: str, voice: str) -> str:
        try:
            import requests
            
            url = f'https://api.deepgram.com/v1/speak?model={voice}'
            headers = {
                'Authorization': f'Token {api_key}',
                'Content-Type': 'application/json'
            }
            data = {'text': text}
            
            response = requests.post(url, headers=headers, json=data, timeout=30)
            
            if response.status_code == 200:
                filename = f"audio_{self.video_content.id}.mp3"
                audio_path = os.path.join(self.audio_dir, filename)
                
                with open(audio_path, 'wb') as f:
                    f.write(response.content)
                
                return audio_path
            else:
                raise Exception(f"Deepgram API error: {response.status_code} - {response.text[:100]}")
            
        except Exception as e:
            logger.error(f"Deepgram TTS error: {str(e)}")
            raise
    
    def _generate_gtts(self, text: str) -> str:
        language = 'es'
        tts = gTTS(text=text, lang=language, slow=False)
        
        filename = f"audio_{self.video_content.id}.mp3"
        audio_path = os.path.join(self.audio_dir, filename)
        tts.save(audio_path)
        
        return audio_path
    
    def _create_text_image(self, text, width, height):
        img = Image.new('RGB', (width, height), color=(40, 60, 120))
        draw = ImageDraw.Draw(img)
        
        text_color = (255, 255, 255)
        try:
            font = ImageFont.truetype("arial.ttf", 40)
        except:
            font = ImageFont.load_default()
        
        words = text.split()
        lines = []
        line = ""
        for word in words:
            if len(line + word) < 20:
                line += word + " "
            else:
                lines.append(line)
                line = word + " "
        lines.append(line)
        
        y = height // 2 - len(lines) * 30
        for line in lines:
            draw.text((50, y), line.strip(), fill=text_color, font=font)
            y += 60
        
        filename = f"temp_{self.video_content.id}.jpg"
        img_path = os.path.join(self.audio_dir, filename)
        img.save(img_path, 'JPEG', quality=70)
        
        return img_path
    
    def _get_template_music(self) -> str:
        from media_manager.models import MediaMusic
        
        template = self.video_content.template
        if not template:
            return ''
        
        if template.music and template.music.local_path and os.path.exists(template.music.local_path):
            return template.music.local_path
        
        content_type = template.content_type
        if content_type:
            music = MediaMusic.objects.filter(
                content_type=content_type,
                is_cached=True
            ).exclude(local_path='').first()
            
            if music and music.local_path and os.path.exists(music.local_path):
                return music.local_path
        
        neutral_music = MediaMusic.objects.filter(
            content_type='neutral',
            is_cached=True
        ).exclude(local_path='').first()
        
        if neutral_music and neutral_music.local_path and os.path.exists(neutral_music.local_path):
            return neutral_music.local_path
        
        return ''
    
    def _mix_audio_with_ffmpeg(self, narration_path: str, music_path: str) -> str:
        import subprocess
        import os
        
        output_path = narration_path.replace('.mp3', '_mixed.mp3')
        
        ffmpeg_cmd = [
            FFMPEG_EXE, '-y',
            '-i', narration_path,
            '-i', music_path,
            '-filter_complex', '[1:a]volume=0.3[music];[0:a][music]amix=inputs=2:duration=first[a]',
            '-map', '[a]',
            '-c:a', 'libmp3lame',
            '-q:a', '2',
            output_path
        ]
        
        try:
            result = subprocess.run(ffmpeg_cmd, capture_output=True, text=True, timeout=60)
            if result.returncode == 0 and os.path.exists(output_path):
                return output_path
            else:
                raise Exception(f"FFmpeg failed: {result.stderr[:200]}")
        except FileNotFoundError:
            raise Exception("FFmpeg not installed")
        except Exception as e:
            raise Exception(f"Audio mixing failed: {e}")
    
    def _create_simple_video(self, img_path, audio_path, music_path, duration, width, height, video_id):
        from moviepy import ImageClip, AudioFileClip
        from datetime import datetime
        
        topic = self.video_content.topic
        topic_clean = self._clean_filename(topic)
        date_str = datetime.now().strftime('%Y-%m-%d')
        filename = f"{date_str}-{topic_clean}.mp4"
        output_path = os.path.join(self.output_dir, filename)
        
        clip = ImageClip(img_path, duration=duration)
        
        final_audio_path = audio_path
        
        if music_path and os.path.exists(music_path) and audio_path and os.path.exists(audio_path):
            try:
                result = self._mix_audio_with_ffmpeg(audio_path, music_path)
                if result and os.path.exists(result):
                    final_audio_path = result
            except Exception as e:
                logger.warning(f"Could not mix music: {e}")
        
        if final_audio_path and os.path.exists(final_audio_path):
            try:
                audio = AudioFileClip(final_audio_path)
                clip = clip.with_audio(audio)
            except Exception as e:
                logger.warning(f"Could not add audio: {e}")
        
        clip.write_videofile(output_path, fps=15, codec='libx264', 
                              audio_codec='aac', logger=None, preset='ultrafast',
                              threads=1, bitrate='800k')
        
        clip.close()
        
        try:
            if img_path and os.path.exists(img_path):
                os.remove(img_path)
        except:
            pass
        
        return output_path
