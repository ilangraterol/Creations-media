import logging
import json
import random
from typing import Optional
from content_generator.models import VideoContent
from templates_manager.models import Template
from core.models import GlobalConfig

logger = logging.getLogger(__name__)


class ContentGeneratorService:
    def __init__(self, topic: str, template: Optional[Template] = None, quantity: int = 1):
        self.topic = topic
        self.template = template
        self.quantity = quantity
        self.config = GlobalConfig.objects.first()
        
    def generate_content(self, video_content: VideoContent) -> dict:
        try:
            template_data = self._get_template_data()
            language = video_content.language or self.config.language if self.config else None
            
            if self.config and self.config.use_openrouter and self.config.openrouter_api_key:
                ai_content = self._generate_with_openrouter(template_data, language)
                if ai_content:
                    video_content.title = ai_content.get('title')
                    video_content.short_description = ai_content.get('short_description')
                    video_content.long_description = ai_content.get('long_description')
                    video_content.tags = ai_content.get('tags')
                    video_content.script = ai_content.get('script')
                    video_content.status = 'PENDING'
                    video_content.save()
                    logger.info(f"Content generated with OpenRouter for topic: {self.topic}")
                    return {'success': True, 'video_content_id': video_content.id, 'source': 'openrouter'}
            
            if self.config and self.config.use_openai and self.config.openai_api_key:
                ai_content = self._generate_with_openai(template_data, language)
                if ai_content:
                    video_content.title = ai_content.get('title')
                    video_content.short_description = ai_content.get('short_description')
                    video_content.long_description = ai_content.get('long_description')
                    video_content.tags = ai_content.get('tags')
                    video_content.script = ai_content.get('script')
                    video_content.status = 'PENDING'
                    video_content.save()
                    logger.info(f"Content generated with OpenAI for topic: {self.topic}")
                    return {'success': True, 'video_content_id': video_content.id, 'source': 'openai'}
            
            title = self._generate_title(template_data)
            short_desc = self._generate_short_description(template_data)
            long_desc = self._generate_long_description(template_data)
            tags = self._generate_tags()
            meta_tags = self._generate_meta_tags()
            script = self._generate_script(template_data, language)
            
            video_content.title = title
            video_content.short_description = short_desc
            video_content.long_description = long_desc
            video_content.tags = tags
            video_content.meta_tags = meta_tags
            video_content.script = script
            video_content.status = 'PENDING'
            video_content.save()
            
            logger.info(f"Content generated for topic: {self.topic}")
            return {'success': True, 'video_content_id': video_content.id}
            
        except Exception as e:
            logger.error(f"Error generating content: {str(e)}")
            video_content.status = 'ERROR'
            video_content.error_message = str(e)
            video_content.save()
            return {'success': False, 'error': str(e)}
    
    def _generate_with_openai(self, template_data: dict, language) -> Optional[dict]:
        try:
            import requests
            
            content_type = self.template.content_type if self.template else 'educativo'
            scenes_count = template_data.get('scenes_count', 5)
            duration = template_data.get('duration', 60)
            
            prompt = f"""Genera contenido para un video sobre: {self.topic}

Tipo de contenido: {content_type}
Duración del video: {duration} segundos
Número de escenas: {scenes_count}

Genera SOLO un JSON válido con esta estructura exacta (sin texto adicional):
{{
    "title": "Un título atractivo y relevante para YouTube",
    "short_description": "Descripción breve (máximo 150 caracteres)",
    "long_description": "Descripción larga para YouTube con hashtags",
    "tags": "tags separados por comas",
    "script": "Script completo del video en español, con narracion natural y fluida. Debe tener {scenes_count} escenas: intro, desarrollo con puntos clave, y conclusion. El script debe ser coherente con el tema: {self.topic}"
}}

El script debe ser:
- En español natural y conversacional
- Coherente con el tema específico
- Sin formato de bullets o listas
- Contransiciones suaves entre escenas
- Apropiado para narración de voz"""

            headers = {
                'Authorization': f'Bearer {self.config.openai_api_key}',
                'Content-Type': 'application/json'
            }
            
            data = {
                'model': self.config.openai_model or 'gpt-4o-mini',
                'messages': [
                    {'role': 'system', 'content': 'Eres un experto generador de contenido para videos de YouTube. Generas contenido coherente, atractivo y bien estructurado. Siempre respondes en formato JSON válido.'},
                    {'role': 'user', 'content': prompt}
                ],
                'temperature': 0.7,
                'max_tokens': 2000
            }
            
            response = requests.post(
                'https://api.openai.com/v1/chat/completions',
                headers=headers,
                json=data,
                timeout=60
            )
            
            if response.status_code == 200:
                result = response.json()
                content = result['choices'][0]['message']['content']
                
                content = content.strip()
                if content.startswith('```json'):
                    content = content[7:]
                if content.startswith('```'):
                    content = content[3:]
                if content.endswith('```'):
                    content = content[:-3]
                content = content.strip()
                
                return json.loads(content)
            else:
                logger.error(f"OpenAI API error: {response.status_code} - {response.text}")
                return None
                
        except Exception as e:
            logger.error(f"Error calling OpenAI: {str(e)}")
            return None

    def _generate_with_openrouter(self, template_data: dict, language) -> Optional[dict]:
        try:
            import requests
            
            content_type = self.template.content_type if self.template else 'educativo'
            scenes_count = template_data.get('scenes_count', 5)
            duration = template_data.get('duration', 60)
            
            prompt = f"""Genera contenido para un video sobre: {self.topic}

Tipo de contenido: {content_type}
Duración del video: {duration} segundos
Número de escenas: {scenes_count}

Genera SOLO un JSON válido con esta estructura exacta (sin texto adicional):
{{
    "title": "Un título atractivo y relevante para YouTube",
    "short_description": "Descripción breve (máximo 150 caracteres)",
    "long_description": "Descripción larga para YouTube con hashtags",
    "tags": "tags separados por comas",
    "script": "Script completo del video en español, con narracion natural y fluida. Debe tener {scenes_count} escenas: intro, desarrollo con puntos clave, y conclusion. El script debe ser coherente con el tema: {self.topic}"
}}

El script debe ser:
- En español natural y conversacional
- Coherente con el tema específico
- Sin formato de bullets o listas
- Contransiciones suaves entre escenas
- Apropiado para narración de voz"""

            headers = {
                'Authorization': f'Bearer {self.config.openrouter_api_key}',
                'Content-Type': 'application/json',
                'HTTP-Referer': 'https://video-automation.local',
                'X-Title': 'Video Automation System'
            }
            
            data = {
                'model': self.config.openrouter_model or 'openai/gpt-4o-mini',
                'messages': [
                    {'role': 'system', 'content': 'Eres un experto generador de contenido para videos de YouTube. Generas contenido coherente, atractivo y bien estructurado. Siempre respondes en formato JSON válido.'},
                    {'role': 'user', 'content': prompt}
                ],
                'temperature': 0.7,
                'max_tokens': 2000
            }
            
            response = requests.post(
                'https://openrouter.ai/api/v1/chat/completions',
                headers=headers,
                json=data,
                timeout=60
            )
            
            if response.status_code == 200:
                result = response.json()
                content = result['choices'][0]['message']['content']
                
                content = content.strip()
                if content.startswith('```json'):
                    content = content[7:]
                if content.startswith('```'):
                    content = content[3:]
                if content.endswith('```'):
                    content = content[:-3]
                content = content.strip()
                
                return json.loads(content)
            else:
                logger.error(f"OpenRouter API error: {response.status_code} - {response.text}")
                return None
                
        except Exception as e:
            logger.error(f"Error calling OpenRouter: {str(e)}")
            return None
    
    def _get_template_data(self) -> dict:
        if self.template:
            return {
                'prompt_base': self.template.prompt_base,
                'narrative_structure': self.template.narrative_structure,
                'visual_style': self.template.visual_style,
                'scenes_count': self.template.scenes_count,
                'duration': self.template.duration,
            }
        return {
            'prompt_base': f"Temas sobre {self.topic}",
            'narrative_structure': '{"intro": 1, "development": 3, "conclusion": 1}',
            'visual_style': "moderno y profesional",
            'scenes_count': 5,
            'duration': 60,
        }
    
    def _generate_title(self, template_data: dict) -> str:
        titles = [
            f"{self.topic}: Todo lo que necesitas saber",
            f"Descubre {self.topic} en 60 segundos",
            f"La guía definitiva de {self.topic}",
            f"{self.topic}: Secretos que nadie te cuenta",
            f"Aprende {self.topic} paso a paso",
        ]
        return random.choice(titles)
    
    def _generate_short_description(self, template_data: dict) -> str:
        descriptions = [
            f"En este video descubrirás los aspectos más importantes de {self.topic}.",
            f"Una introducción completa a {self.topic} que no puedes perderte.",
            f"Todo lo que siempre quisiste saber sobre {self.topic} en un solo video.",
        ]
        return random.choice(descriptions)
    
    def _generate_long_description(self, template_data: dict) -> str:
        return f"""¡Bienvenido a este video sobre {self.topic}!

En este contenido vamos a explorar en profundidad todos los aspectos relevantes de este tema fascinante.

Lo que aprenderás:
- Introducción básica a {self.topic}
- Los conceptos fundamentales
- Mejores prácticas y recomendaciones
- Consejos prácticos para aplicar

No olvides Like y Suscribirte para más contenido como este.

#{self.topic.replace(' ', '')} #Aprendizaje #Educación #Tutorial"""
    
    def _generate_tags(self) -> str:
        base_tags = [self.topic.lower().replace(' ', ','), 'video', 'educativo', 'tutorial']
        return ','.join(base_tags)
    
    def _generate_meta_tags(self) -> str:
        return f'<meta name="keywords" content="{self.topic}, tutorial, educación, aprendizaje">'
    
    def _generate_script(self, template_data: dict, language) -> str:
        scenes_count = template_data.get('scenes_count', 5)
        
        script_parts = []
        script_parts.append(f"ESCENA 1 - INTRODUCCIÓN (5 segundos)")
        script_parts.append(f"¡Hola! Bienvenidos a este video sobre {self.topic}. En los próximos segundos vamos a explorar este tema fascinante.")
        script_parts.append("")
        
        for i in range(2, scenes_count):
            script_parts.append(f"ESCENA {i} - DESARROLLO ({(scenes_count - 1) * 10 // scenes_count} segundos)")
            script_parts.append(f"Punto clave {i-1}: {self.topic} es fundamental porque nos permite entender mejor nuestro entorno.")
            script_parts.append("")
        
        script_parts.append(f"ESCENA {scenes_count} - CIERRE (5 segundos)")
        script_parts.append(f"Eso es todo por hoy. Si te gustó este contenido, no olvides dar like y suscribirte. ¡Nos vemos en el siguiente video!")
        
        return "\n".join(script_parts)
    
    def create_pending_contents(self) -> list:
        contents = []
        for i in range(self.quantity):
            video_content = VideoContent.objects.create(
                topic=self.topic,
                template=self.template,
                status='PENDING'
            )
            contents.append(video_content)
            self.generate_content(video_content)
        return contents
