# Video Automation System

Sistema de generación automatizada de videos basado en plantillas configurables con Django.

## Requisitos

- Python 3.8+
- Windows (desarrollado en Windows)
- Django 6.0
- imageio-ffmpeg (incluye FFmpeg)

## Instalación

### 1. Clonar el proyecto

```bash
cd C:\code\generador de video automatico
```

### 2. Crear entorno virtual

```bash
python -m venv venv
```

### 3. Activar entorno virtual

```bash
venv\Scripts\activate
```

### 4. Instalar dependencias

```bash
venv\Scripts\pip install django moviepy gTTS pillow requests yt-dlp youtube-search imageio-ffmpeg
```

### 5. Aplicar migraciones

```bash
venv\Scripts\python manage.py migrate
```

### 6. Inicializar datos base

```bash
venv\Scripts\python manage.py seed_data
```

## Estructura del Proyecto

```
video_automation/
├── core/                       # Configuración global y modelos base
│   ├── models.py               # Language, VideoFormat, GlobalConfig
│   ├── views.py               # Vistas del dashboard
│   ├── admin.py               # Panel administrativo
│   └── management/commands/   # Comandos de gestión
├── templates_manager/          # Gestión de plantillas
│   └── models.py              # Template
├── content_generator/         # Generación de contenido
│   ├── models.py              # VideoContent
│   └── services/              # ContentGeneratorService
├── video_processor/          # Generación de videos
│   ├── models.py              # GeneratedVideo
│   └── services/              # VideoGenerator
├── media_manager/            # Manejo de medios
│   ├── models.py              # MediaImage, MediaMusic
│   └── services/              # MediaDownloader, MusicDownloader
├── scheduler/                 # Procesamiento de tareas
│   └── management/commands/  # process_videos
├── templates/                 # Templates HTML
│   └── core/                 # Plantillas del proyecto
├── media/                    # Archivos multimedia
│   ├── videos/                # Videos generados
│   ├── images/               # Imágenes cacheadas
│   ├── music/                # Música cacheada
│   └── audio/                # Audio temporal
└── video_automation/        # Configuración Django
    ├── settings.py
    └── urls.py
```

## Configuración

### Panel de Administración

Acceder a: `http://localhost:8000/admin/`

### Configuración Global

En el panel administrativo se configuran:

- **Idiomas disponibles**
- **Formatos de video** (YouTube Shorts, Horizontal, Square)
- **APIs de imágenes** (Pexels, Pixabay, Unsplash)
- **Narración TTS** (Deepgram, gTTS)
- **Generación de contenido** (OpenRouter)

## Uso

### 1. Iniciar servidor

```bash
venv\Scripts\python manage.py runserver
```

### 2. Acceder a la aplicación

- Dashboard: `http://localhost:8000/`
- Crear videos: `http://localhost:8000/crear-video/`
- Lista de videos: `http://localhost:8000/videos/`
- Plantillas: `http://localhost:8000/plantillas/`
- Configuración: `http://localhost:8000/configuracion/`

### 3. Crear un video

1. Ir a "Crear Video"
2. Ingresar un tema (ej: "Recetas de cocina")
3. Seleccionar plantilla
4. Elegir cantidad de videos
5. Click en "Crear Video"

El sistema:
- Genera contenido automáticamente (título, descripción, script) usando OpenRouter
- Descarga imágenes desde las APIs configuradas
- Genera narración con TTS (Deepgram o gTTS)
- Combina música de fondo (opcional)
- Crea el video

## APIs Externas

### OpenRouter (Generación de Contenido)

1. Registrarse en https://openrouter.ai/
2. Obtener API Key
3. Configurar en panel administrativo -> Configuración Global

Modelos disponibles:
- `openai/gpt-4o-mini` (default)
- `openai/gpt-4o`
- `anthropic/claude-3.5-sonnet`
- `google/gemini-2.0-flash-exp`
- `meta-llama/llama-3.3-70b-instruct`

### Pexels (Imágenes)

1. Registrarse en https://www.pexels.com/api/
2. Obtener API Key
3. Configurar en panel administrativo

### Pixabay (Imágenes)

1. Registrarse en https://pixabay.com/es/api/
2. Obtener API Key
3. Configurar en panel administrativo

### Deepgram (Narración TTS)

1. Registrarse en https://deepgram.com/
2. Obtener API Key
3. Configurar en panel administrativo
4. Seleccionar voz (Español Latino: `aura-2-aquila-es` o `aura-2-selena-es`)

### Voces Deepgram Disponibles

**Español Latino:**
- `aura-2-aquila-es` - Masculino
- `aura-2-selena-es` - Femenino

**Español Mexicano:**
- `aura-2-estrella-es` - Femenino
- `aura-2-javier-es` - Masculino

**Español España:**
- `aura-2-nestor-es` - Masculino
- `aura-2-celeste-es` - Colombiano

## Descarga de Música

El sistema puede descargar música automáticamente desde YouTube:

### Uso programático

```python
from media_manager.services.music_downloader import MusicDownloader

downloader = MusicDownloader()

# Buscar y descargar música por tipo de contenido
results = downloader.download_music_by_content_type('viajes')
# Resultados: 3 pistas de música descargadas

# Buscar música específica
results = downloader.search_and_download('relaxing background music', 'neutral', max_results=3)
```

### Música disponible por tipo de contenido

- `educativo`: Calm educational background music
- `tutorial`: Tutorial background music
- `entretenimiento`: Upbeat fun music
- `tecnologia`: Technology futuristic music
- `negocios`: Business corporate music
- `salud`: Wellness peaceful music
- `estilo_vida`: Lifestyle chill music
- `ciencia`: Discovery ambient music
- `manualidades`: Creative craft music
- `viajes`: Travel adventure music (default)
- `bienestar`: Relaxing meditation music
- `motivacion`: Inspirational motivational music
- `fitness`: Workout energy music
- `cocina`: Cooking kitchen music
- `neutral`: Royalty free background music

## Modelos de Datos

### GlobalConfig (Configuración Global)

| Campo | Descripción |
|-------|-------------|
| `language` | Idioma por defecto |
| `video_format` | Formato por defecto |
| `estimated_duration` | Duración estimada |
| `narration_speed` | Velocidad de narración |
| `pexels_api_key` | API Key de Pexels |
| `pixabay_api_key` | API Key de Pixabay |
| `unsplash_access_key` | Access Key de Unsplash |
| `deepgram_api_key` | API Key de Deepgram |
| `deepgram_voice` | Voz de Deepgram |
| `use_deepgram` | Usar Deepgram para TTS |
| `openrouter_api_key` | API Key de OpenRouter |
| `openrouter_model` | Modelo de OpenRouter |
| `use_openrouter` | Usar OpenRouter para contenido |
| `youtube_audio_enabled` | Habilitar música de YouTube |

### VideoContent

| Campo | Descripción |
|-------|-------------|
| `topic` | Tema del video |
| `title` | Título generado |
| `short_description` | Descripción corta |
| `long_description` | Descripción larga |
| `script` | Guión del video |
| `tags` | Tags SEO |
| `status` | PENDING/PROCESSING/DONE/ERROR |
| `template` | Relación con Template |

### GeneratedVideo

| Campo | Descripción |
|-------|-------------|
| `video_content` | Relación con VideoContent |
| `file_path` | Ruta del archivo |
| `duration` | Duración en segundos |
| `resolution` | Resolución (ej: 720x1280) |
| `file_size` | Tamaño en bytes |
| `status` | Estado de generación |

### MediaMusic

| Campo | Descripción |
|-------|-------------|
| `title` | Título de la música |
| `artist` | Artista |
| `source` | youtube/local |
| `url` | URL original |
| `local_path` | Ruta local del archivo |
| `content_type` | Tipo de contenido |
| `is_cached` | Descargada localmente |

## Servicios

### ContentGeneratorService

Genera contenido automáticamente para un tema:
- Título
- Descripción corta y larga
- Tags
- Script del video

Uso:
```python
from content_generator.services.content_generator import ContentGeneratorService
from templates_manager.models import Template

template = Template.objects.first()
service = ContentGeneratorService(
    topic='Mi tema', 
    template=template, 
    quantity=1
)
contents = service.create_pending_contents()
```

### VideoGenerator

Genera el video final con imágenes y audio:
- Descarga imágenes desde APIs configuradas
- Genera narración con TTS (Deepgram o gTTS)
- Mezcla música de fondo (si está disponible)
- Combina en video final

Uso:
```python
from video_processor.services.video_generator import VideoGenerator
from content_generator.models import VideoContent

content = VideoContent.objects.first()
generator = VideoGenerator(content)
result = generator.generate_video()
```

### MusicDownloader

Descarga música desde YouTube:
- Busca música royalty-free
- Descarga audio (m4a/webm)
- Guarda en `media/music/`

## Comandos de Gestión

### seed_data

Inicializa datos base (idiomas, formatos, plantillas):

```bash
venv\Scripts\python manage.py seed_data
```

### process_videos

Procesa videos pendientes (alternativo al procesamiento automático):

```bash
# Una vez
venv\Scripts\python manage.py process_videos --once

# Loop continuo (cada 5 segundos)
venv\Scripts\python manage.py process_videos
```

## Solución de Problemas

### Error de memoria al generar videos

El sistema tiene limitaciones de memoria en Windows. El video se genera con:
- Resolución estándar (720x1280 para vertical)
- FPS reducido (15)
- Bitrate optimizado

Para mejorar, considerar:
- Usar un servidor con más RAM
- Reducir número de escenas

### No se generan imágenes

1. Verificar que las APIs estén configuradas
2. Verificar conexión a internet
3. Revisar los logs

### Error en TTS

Si Deepgram falla (límite de caracteres), el sistema usa gTTS como fallback automáticamente.

## Tecnologías Usadas

- **Django 6.0** - Framework web
- **MoviePy** - Procesamiento de video
- **gTTS** - Narración gratuita (Google)
- **Deepgram** - Narración premium
- **OpenRouter** - Generación de contenido IA
- **Pexels/Pixabay/Unsplash** - Imágenes
- **yt-dlp** - Descarga de música
- **Pillow** - Procesamiento de imágenes
- **Bootstrap 5** - UI

## Licencia

MIT License
