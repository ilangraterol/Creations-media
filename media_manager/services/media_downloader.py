import os
import requests
import logging
from typing import Optional, List
from django.conf import settings
from media_manager.models import MediaImage, MediaMusic
from core.models import GlobalConfig

logger = logging.getLogger(__name__)


class MediaDownloader:
    def __init__(self):
        self.config = GlobalConfig.objects.first()
        self.media_dir = os.path.join(settings.MEDIA_ROOT, 'images')
        os.makedirs(self.media_dir, exist_ok=True)
    
    def search_and_download_images(self, query: str, orientation: str = 'vertical', 
                                   count: int = 5, width: int = 1080, height: int = 1920) -> List[MediaImage]:
        images = []
        
        existing = self._get_cached_images(query, orientation, count)
        images.extend(existing)
        
        needed = count - len(images)
        if needed > 0:
            if self.config and self.config.pexels_enabled and self.config.pexels_api_key:
                images.extend(self._download_from_pexels(query, orientation, needed, width, height))
            
            if len(images) < count and self.config and self.config.pixabay_enabled and self.config.pixabay_api_key:
                remaining = count - len(images)
                images.extend(self._download_from_pixabay(query, orientation, remaining, width, height))
            
            if len(images) < count and self.config and self.config.unsplash_enabled and self.config.unsplash_access_key:
                remaining = count - len(images)
                images.extend(self._download_from_unsplash(query, orientation, remaining, width, height))
        
        if not images:
            logger.info("No API keys configured, using fallback images")
            images = self._download_fallback_images(query, count, width, height)
        
        return images[:count]
    
    def _get_cached_images(self, query: str, orientation: str, count: int) -> List[MediaImage]:
        from django.db.models import Q
        
        query_normalized = query.lower().strip()
        cached = MediaImage.objects.filter(
            is_cached=True
        ).filter(
            Q(tags__icontains=query_normalized) | 
            Q(source='pexels') |
            Q(source='pixabay') |
            Q(source='unsplash')
        ).exclude(
            local_path=''
        ).order_by('-created_at')[:count]
        
        if cached:
            logger.info(f"Found {len(cached)} cached images for query: {query}")
            return list(cached)
        
        return []
    
    def _download_fallback_images(self, query: str, count: int, width: int, height: int) -> List[MediaImage]:
        images = []
        for i in range(count):
            try:
                url = f"https://picsum.photos/{width}/{height}?random={i}"
                img = self._download_image(
                    url=url,
                    source='picsum',
                    external_id=f"{i}",
                    photographer='Picsum',
                    width=width,
                    height=height,
                    orientation='vertical' if height > width else 'horizontal',
                    query=query
                )
                if img:
                    images.append(img)
            except Exception as e:
                logger.error(f"Error downloading fallback image: {str(e)}")
        return images
    
    def _download_from_pexels(self, query: str, orientation: str, count: int, 
                              width: int, height: int) -> List[MediaImage]:
        if not self.config or not self.config.pexels_api_key:
            return []
        
        try:
            orientation_map = {'vertical': 'portrait', 'horizontal': 'landscape', 'square': 'square'}
            orient = orientation_map.get(orientation, 'portrait')
            
            headers = {'Authorization': self.config.pexels_api_key}
            params = {'query': query, 'orientation': orient, 'size': 'large', 'per_page': count}
            
            response = requests.get('https://api.pexels.com/v1/search', headers=headers, params=params, timeout=30)
            response.raise_for_status()
            data = response.json()
            
            images = []
            for photo in data.get('photos', [])[:count]:
                img = self._download_image(
                    url=photo['src']['large'],
                    source='pexels',
                    external_id=str(photo['id']),
                    photographer=photo.get('photographer', ''),
                    width=photo.get('width', width),
                    height=photo.get('height', height),
                    orientation=orientation,
                    query=query
                )
                if img:
                    images.append(img)
            
            return images
            
        except Exception as e:
            logger.error(f"Error downloading from Pexels: {str(e)}")
            return []
    
    def _download_from_pixabay(self, query: str, orientation: str, count: int,
                               width: int, height: int) -> List[MediaImage]:
        if not self.config or not self.config.pixabay_api_key:
            return []
        
        try:
            orientation_map = {'vertical': 'vertical', 'horizontal': 'horizontal', 'square': 'square'}
            orient = orientation_map.get(orientation, 'vertical')
            
            params = {'key': self.config.pixabay_api_key, 'q': query, 'orientation': orient, 
                      'image_type': 'photo', 'per_page': count}
            
            response = requests.get('https://pixabay.com/api/', params=params, timeout=30)
            response.raise_for_status()
            data = response.json()
            
            images = []
            for hit in data.get('hits', [])[:count]:
                img = self._download_image(
                    url=hit['largeImageURL'],
                    source='pixabay',
                    external_id=str(hit['id']),
                    photographer=hit.get('user', ''),
                    width=hit.get('imageWidth', width),
                    height=hit.get('imageHeight', height),
                    orientation=orientation,
                    query=query
                )
                if img:
                    images.append(img)
            
            return images
            
        except Exception as e:
            logger.error(f"Error downloading from Pixabay: {str(e)})")
            return []
    
    def _download_from_unsplash(self, query: str, orientation: str, count: int,
                                width: int, height: int) -> List[MediaImage]:
        if not self.config or not self.config.unsplash_access_key:
            return []
        
        try:
            orientation_map = {'vertical': 'portrait', 'horizontal': 'landscape', 'square': 'squarish'}
            orient = orientation_map.get(orientation, 'portrait')
            
            headers = {'Authorization': f'Client-ID {self.config.unsplash_access_key}'}
            params = {'query': query, 'orientation': orient, 'per_page': count}
            
            response = requests.get('https://api.unsplash.com/search/photos', headers=headers, params=params, timeout=30)
            response.raise_for_status()
            data = response.json()
            
            images = []
            for photo in data.get('results', [])[:count]:
                img = self._download_image(
                    url=photo['urls']['raw'],
                    source='unsplash',
                    external_id=photo['id'],
                    photographer=photo.get('user', {}).get('name', ''),
                    width=photo.get('width', width),
                    height=photo.get('height', height),
                    orientation=orientation,
                    query=query
                )
                if img:
                    images.append(img)
            
            return images
            
        except Exception as e:
            logger.error(f"Error downloading from Unsplash: {str(e)}")
            return []
    
    def _download_image(self, url: str, source: str, external_id: str, 
                       photographer: str, width: int, height: int, 
                       orientation: str, query: str = '') -> Optional[MediaImage]:
        try:
            response = requests.get(url, timeout=60)
            response.raise_for_status()
            
            filename = f"{source}_{external_id}_{hash(url)}.jpg"
            filepath = os.path.join(self.media_dir, filename)
            
            with open(filepath, 'wb') as f:
                f.write(response.content)
            
            tags = query.lower() if query else source
            
            media_image = MediaImage.objects.create(
                external_id=external_id,
                source=source,
                url=url,
                local_path=filepath,
                width=width,
                height=height,
                orientation=orientation,
                photographer=photographer,
                tags=tags,
                is_cached=True
            )
            
            return media_image
            
        except Exception as e:
            logger.error(f"Error downloading image: {str(e)}")
            return None
