from django.shortcuts import render, redirect
from django.contrib import messages
from django.views.generic import ListView, CreateView, UpdateView, DeleteView
from django.contrib.messages.views import SuccessMessageMixin
from django.urls import reverse_lazy
from core.models import GlobalConfig, Language, VideoFormat
from templates_manager.models import Template
from content_generator.models import VideoContent
from video_processor.models import GeneratedVideo
from content_generator.services.content_generator import ContentGeneratorService
from video_processor.services.video_generator import VideoGenerator
import threading


def dashboard(request):
    context = {
        'total_videos': VideoContent.objects.count(),
        'pending_videos': VideoContent.objects.filter(status='PENDING').count(),
        'processing_videos': VideoContent.objects.filter(status='PROCESSING').count(),
        'completed_videos': VideoContent.objects.filter(status='DONE').count(),
        'error_videos': VideoContent.objects.filter(status='ERROR').count(),
        'total_templates': Template.objects.count(),
        'active_templates': Template.objects.filter(status='active').count(),
        'recent_videos': VideoContent.objects.order_by('-created_at')[:10],
    }
    return render(request, 'core/dashboard.html', context)


def create_video(request):
    templates = Template.objects.filter(status='active')
    languages = Language.objects.filter(is_active=True)
    
    if request.method == 'POST':
        topic = request.POST.get('topic')
        template_id = request.POST.get('template')
        quantity = int(request.POST.get('quantity', 1))
        
        template = None
        if template_id:
            template = Template.objects.get(id=template_id)
        
        service = ContentGeneratorService(topic=topic, template=template, quantity=quantity)
        contents = service.create_pending_contents()
        
        content_ids = [c.id for c in contents]
        
        def process_videos_async(content_ids):
            from video_processor.services.video_generator import VideoGenerator
            from content_generator.models import VideoContent
            from content_generator.services.content_generator import ContentGeneratorService
            import logging
            logger = logging.getLogger(__name__)
            
            for content_id in content_ids:
                try:
                    content = VideoContent.objects.get(id=content_id)
                    
                    if not content.title:
                        gen_service = ContentGeneratorService(topic=content.topic, template=content.template, quantity=1)
                        gen_service.generate_content(content)
                        content.refresh_from_db()
                    
                    video_gen = VideoGenerator(content)
                    result = video_gen.generate_video()
                    logger.info(f"Video {content_id} processed: {result.get('success', False)}")
                except Exception as e:
                    logger.error(f"Error processing video {content_id}: {str(e)}")
        
        thread = threading.Thread(target=process_videos_async, args=(content_ids,))
        thread.daemon = True
        thread.start()
        
        messages.success(request, f'Se crearon {len(contents)} videos. El procesamiento comenzó en segundo plano.')
        return redirect('dashboard')
    
    return render(request, 'core/create_video.html', {
        'templates': templates,
        'languages': languages,
    })


def video_list(request):
    videos = VideoContent.objects.all()
    status_filter = request.GET.get('status')
    
    if status_filter:
        videos = videos.filter(status=status_filter)
    
    videos = videos.order_by('-created_at')
    return render(request, 'core/video_list.html', {
        'videos': videos,
        'status_filter': status_filter,
    })


def template_list(request):
    templates = Template.objects.all().order_by('-created_at')
    return render(request, 'core/template_list.html', {'templates': templates})


def settings_view(request):
    config = GlobalConfig.objects.first()
    languages = Language.objects.all()
    video_formats = VideoFormat.objects.all()
    
    if request.method == 'POST':
        if not config:
            config = GlobalConfig()
        
        config.language_id = request.POST.get('language')
        config.video_format_id = request.POST.get('video_format')
        config.estimated_duration = int(request.POST.get('estimated_duration', 60))
        
        narration_speed_val = request.POST.get('narration_speed', '1.0')
        config.narration_speed = float(narration_speed_val) if narration_speed_val else 1.0
        
        config.pexels_enabled = 'pexels_enabled' in request.POST
        config.pexels_api_key = request.POST.get('pexels_api_key', '')
        config.pixabay_enabled = 'pixabay_enabled' in request.POST
        config.pixabay_api_key = request.POST.get('pixabay_api_key', '')
        config.unsplash_enabled = 'unsplash_enabled' in request.POST
        config.unsplash_access_key = request.POST.get('unsplash_access_key', '')
        
        config.use_deepgram = 'use_deepgram' in request.POST
        config.deepgram_api_key = request.POST.get('deepgram_api_key', '')
        config.deepgram_voice = request.POST.get('deepgram_voice', 'aura-2-thalia-en')
        config.use_gtts_fallback = 'use_gtts_fallback' in request.POST
        
        config.use_openrouter = 'use_openrouter' in request.POST
        config.openrouter_api_key = request.POST.get('openrouter_api_key', '')
        config.openrouter_model = request.POST.get('openrouter_model', 'openai/gpt-4o-mini')
        
        config.youtube_audio_enabled = 'youtube_audio_enabled' in request.POST
        config.max_workers = int(request.POST.get('max_workers', 2))
        config.retry_attempts = int(request.POST.get('retry_attempts', 3))
        config.retry_delay = int(request.POST.get('retry_delay', 60))
        config.save()
        
        messages.success(request, 'Configuración guardada correctamente')
        return redirect('settings')
    
    return render(request, 'core/settings.html', {
        'config': config,
        'languages': languages,
        'video_formats': video_formats,
    })
