# Guía para Nuevo Operador - Video Automation System

## Bienvenida

Bienvenido al proyecto **Video Automation System**. Este documento te ayudará a ponerte al día rápidamente.

## ¿Qué es este proyecto?

Es un sistema Django que genera videos automáticamente a partir de un tema:
- Genera contenido (título, descripción, script) usando IA
- Descarga imágenes desde APIs gratuitas
- Crea narración con voz sintética
- Renderiza el video final

## Estado Actual

- **API Key de OpenRouter configurada** - Para generación de contenido
- **Videos de prueba generados** - En `media/videos/`
- **Música descargada** - En `media/music/`

## Primeros Pasos

### 1. Configurar el entorno

```bash
# En la carpeta del proyecto
cd C:\code\generador de video automatico

# Crear entorno virtual (si no existe)
python -m venv venv

# Activar
venv\Scripts\activate

# Instalar dependencias
pip install django moviepy gTTS pillow requests yt-dlp youtube-search imageio-ffmpeg
```

### 2. Iniciar el servidor

```bash
python manage.py runserver
```

### 3. Acceder a la aplicación

Abre en tu navegador: `http://localhost:8000/`

### 4. Panel de Administración

Ve a: `http://localhost:8000/admin/`
- Configura tus API keys en **Configuración Global**
- Gestiona plantillas en **Plantillas**

## Cómo Generar un Video

### Desde la UI:
1. Ve a "Crear Video"
2. Ingresa un tema (ej: "Beneficios del ejercicio")
3. Selecciona una plantilla
4. Click en "Crear Video"

### Desde Python:
```python
from content_generator.services.content_generator import ContentGeneratorService
from templates_manager.models import Template
from video_processor.services.video_generator import VideoGenerator
from content_generator.models import VideoContent

# Crear contenido
template = Template.objects.first()
service = ContentGeneratorService(topic='Tu tema', template=template)
content = service.create_pending_contents()[0]

# Generar video
generator = VideoGenerator(content)
result = generator.generate_video()
```

## Estructura del Proyecto

```
video_automation/
├── core/                  # Configuración global
├── templates_manager/     # Plantillas de video
├── content_generator/    # Generación de contenido IA
├── video_processor/      # Generación de video
├── media_manager/        # Imágenes y música
├── scheduler/            # Procesamiento de tareas
├── templates/            # HTML templates
├── media/                # Archivos multimedia
│   ├── videos/           # Videos generados
│   ├── music/            # Música descargada
│   └── audio/            # Audio temporal
└── video_automation/     # Configuración Django
```

## APIs Configuradas

| Servicio | Propósito | Estado |
|----------|-----------|--------|
| **OpenRouter** | Generar contenido (título, script) | ✅ Configurado |
| **Deepgram** | Narración TTS (voz) | Disponible |
| **gTTS** | Narración TTS (fallback) | ✅ Activo |
| **YouTube/yt-dlp** | Descarga de música | ✅ Configurado |

## Comandos Útiles

```bash
# Inicializar datos base
python manage.py seed_data

# Procesar videos pendientes
python manage.py process_videos

# Migraciones
python manage.py makemigrations
python manage.py migrate
```

## Subir Cambios a GitHub

### Si tienes GitHub CLI instalado:

```bash
# Crear repo en GitHub (una vez)
gh repo create video-automation --public --source=. --push

# O si ya tienes un repo:
git remote add origin https://github.com/tu-usuario/video-automation.git
git branch -M main
git push -u origin main
```

### Si NO tienes GitHub CLI:

1. Ve a https://github.com/new
2. Crea un nuevo repositorio
3. Copia los comandos que GitHub te da:
```bash
git remote add origin https://github.com/TU_USUARIO/NOMBRE_REPO.git
git branch -M main
git push -u origin main
```

## Resolver Problemas Comunes

### Error de memoria al generar videos:
- Reduce la resolución en `video_generator.py`
- Reduce el número de escenas

### No hay música en el video:
- Descarga música primero:
```python
from media_manager.services.music_downloader import MusicDownloader
downloader = MusicDownloader()
downloader.download_music_by_content_type('viajes')
```

### Deepgram falla:
- El sistema usa gTTS automáticamente como fallback

## Contacto

Para dudas o problemas, revisa el archivo `README.md` para documentación completa.

---

**Última actualización:** 5 de Abril 2026
