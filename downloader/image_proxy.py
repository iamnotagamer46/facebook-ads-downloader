import requests
from django.http import HttpResponse, Http404
from django.views.decorators.cache import cache_control
from django.views.decorators.http import require_GET
import urllib.parse

@require_GET
@cache_control(max_age=86400)  # Cache for 24 hours
def image_proxy(request):
    """
    Simple proxy to fetch Facebook images with proper headers
    Usage: /proxy-image/?url=<facebook_image_url>
    """
    image_url = request.GET.get('url')
    
    if not image_url:
        raise Http404("No URL provided")
    
    # Validate it's a Facebook image URL
    if 'fbcdn.net' not in image_url and 'facebook.com' not in image_url:
        raise Http404("Invalid image source")
    
    try:
        # Enhanced headers for Facebook image access
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Referer': 'https://www.facebook.com/ads/library/',
            'Accept': 'image/webp,image/apng,image/svg+xml,image/*,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.9',
            'Accept-Encoding': 'gzip, deflate, br',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
            'Sec-Fetch-Dest': 'image',
            'Sec-Fetch-Mode': 'no-cors',
            'Sec-Fetch-Site': 'cross-site',
            'Cache-Control': 'max-age=0'
        }
        
        # Try to fetch the image with optimized settings
        session = requests.Session()
        session.headers.update(headers)
        response = session.get(image_url, timeout=5, stream=True, allow_redirects=True)
        response.raise_for_status()
        
        # Determine content type
        content_type = response.headers.get('content-type', 'image/jpeg')
        
        # Stream the image back
        django_response = HttpResponse(
            response.content, 
            content_type=content_type
        )
        
        # Add some cache headers
        django_response['Cache-Control'] = 'public, max-age=3600'
        django_response['Access-Control-Allow-Origin'] = '*'
        
        return django_response
        
    except requests.exceptions.RequestException as e:
        # If proxy fails, return a placeholder
        return create_placeholder_image(str(e))

def create_placeholder_image(error_msg="Image not available"):
    """Create a simple SVG placeholder when image fetch fails"""
    svg_content = f'''
    <svg width="300" height="200" xmlns="http://www.w3.org/2000/svg">
        <rect width="100%" height="100%" fill="#f8f9fa"/>
        <text x="50%" y="45%" text-anchor="middle" font-family="Arial" font-size="14" fill="#666">
            🖼️ Image Restricted
        </text>
        <text x="50%" y="65%" text-anchor="middle" font-family="Arial" font-size="10" fill="#999">
            Facebook blocked access
        </text>
    </svg>
    '''
    
    return HttpResponse(svg_content, content_type='image/svg+xml')