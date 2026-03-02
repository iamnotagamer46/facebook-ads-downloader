from django.shortcuts import render
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from .models import FacebookAd

def debug_images_view(request):
    """Debug view to show all images with identification"""
    
    ads = FacebookAd.objects.all().order_by('-id')[:10]
    
    debug_data = []
    
    for ad in ads:
        ad_info = {
            'id': ad.id,
            'ad_id': ad.ad_id,
            'page_name': ad.page.page_name,
            'has_video': ad.has_video,
            'has_images': ad.has_images,
            'video_url': ad.video_file_url,
            'video_thumbnail': ad.video_thumbnail_url,
            'primary_thumbnail': ad.primary_thumbnail_url,
            'first_image': ad.first_image_url,
            'all_image_urls': ad.image_urls,
            'download_status': ad.media_download_status,
            'collected_at': ad.collected_at
        }
        
        # Add all possible image sources
        image_sources = []
        
        if ad.primary_thumbnail_url:
            image_sources.append({
                'type': 'Primary Thumbnail',
                'url': ad.primary_thumbnail_url,
                'local': '/media/' in ad.primary_thumbnail_url
            })
            
        if ad.first_image_url:
            image_sources.append({
                'type': 'First Image',
                'url': ad.first_image_url,
                'local': '/media/' in ad.first_image_url
            })
            
        # Add all original Facebook URLs
        for i, img_url in enumerate(ad.image_urls):
            image_sources.append({
                'type': f'Facebook URL {i+1}',
                'url': img_url,
                'local': False
            })
        
        ad_info['image_sources'] = image_sources
        debug_data.append(ad_info)
    
    return render(request, 'downloader/debug_images.html', {
        'debug_data': debug_data
    })

@csrf_exempt
def download_video_hd(request):
    """Download HD video for an ad"""
    if request.method == 'POST':
        ad_id = request.POST.get('ad_id')
        
        try:
            ad = FacebookAd.objects.get(id=ad_id)
            
            if ad.has_video and ad.video_file_path:
                # Return the HD video file
                import os
                from django.http import FileResponse
                from django.conf import settings
                
                video_path = os.path.join(settings.MEDIA_ROOT, ad.video_file_path)
                
                if os.path.exists(video_path):
                    response = FileResponse(
                        open(video_path, 'rb'),
                        content_type='video/mp4'
                    )
                    response['Content-Disposition'] = f'attachment; filename="{ad.page.page_name}_{ad.ad_id}.mp4"'
                    return response
                else:
                    return JsonResponse({'error': 'Video file not found on disk'})
            else:
                return JsonResponse({'error': 'No HD video available for this ad'})
                
        except FacebookAd.DoesNotExist:
            return JsonResponse({'error': 'Ad not found'})
    
    return JsonResponse({'error': 'Invalid request'})