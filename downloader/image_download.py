from django.shortcuts import get_object_or_404
from django.http import HttpResponse, Http404
from django.views.decorators.http import require_GET
from .models import FacebookAd
import requests

@require_GET
def download_image_hd(request):
    """Download HD image for an ad"""
    ad_id = request.GET.get('ad_id')
    
    if not ad_id:
        raise Http404("No ad ID provided")
    
    try:
        ad = get_object_or_404(FacebookAd, id=ad_id)
        
        # Get the best image URL
        image_url = None
        
        # Try primary thumbnail first
        if ad.primary_thumbnail_url_display:
            image_url = ad.primary_thumbnail_url_display
        # Then try first image URL
        elif ad.image_urls:
            image_url = ad.image_urls[0]
        
        if not image_url:
            raise Http404("No image available for this ad")
        
        # If it's a local file, serve it directly
        if image_url.startswith('/media/'):
            from django.conf import settings
            import os
            file_path = os.path.join(settings.MEDIA_ROOT, image_url.replace('/media/', ''))
            if os.path.exists(file_path):
                with open(file_path, 'rb') as f:
                    response = HttpResponse(f.read(), content_type='image/jpeg')
                    response['Content-Disposition'] = f'attachment; filename="{ad.page.page_name}_{ad.ad_id}_image.jpg"'
                    return response
        else:
            # Download from Facebook URL
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
                'Referer': 'https://www.facebook.com/'
            }
            
            try:
                img_response = requests.get(image_url, headers=headers, timeout=10)
                img_response.raise_for_status()
                
                response = HttpResponse(img_response.content, content_type='image/jpeg')
                response['Content-Disposition'] = f'attachment; filename="{ad.page.page_name}_{ad.ad_id}_image.jpg"'
                return response
                
            except requests.RequestException:
                raise Http404("Could not download image")
        
    except FacebookAd.DoesNotExist:
        raise Http404("Ad not found")