from django.urls import path
from . import views_enhanced
from .image_proxy import image_proxy
from .debug_view import debug_images_view, download_video_hd
from .simple_test_view import simple_links_test
from .image_download import download_image_hd
from .video_server import serve_media_fixed

urlpatterns = [
    # Enhanced swipe file collector
    path('', views_enhanced.enhanced_download_view, name='enhanced_download'),
    path('gallery/', views_enhanced.modern_gallery_view, name='gallery'),
    path('gallery-old/', views_enhanced.gallery_view, name='gallery_old'),
    path('media/<path:file_path>', serve_media_fixed, name='serve_media'),
    path('proxy-image/', image_proxy, name='image_proxy'),
    path('debug-images/', debug_images_view, name='debug_images'),
    path('download-video-hd/', download_video_hd, name='download_video_hd'),
    path('download-image-hd/', download_image_hd, name='download_image_hd'),
    path('test-links/', simple_links_test, name='test_links'),
]
