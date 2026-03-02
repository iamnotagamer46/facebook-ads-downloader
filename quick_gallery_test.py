#!/usr/bin/env python
"""
Quick test to see gallery URLs
"""

import os
import sys
import django

# Setup Django
sys.path.append('/root/.openclaw/workspace/facebook-ads-downloader-main')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'youtube_ads_downloader.settings')
django.setup()

from downloader.models import FacebookAd

def show_gallery_status():
    print("📊 GALLERY STATUS CHECK")
    print("=" * 40)
    
    ads = FacebookAd.objects.all().order_by('-id')[:5]
    
    print(f"Total ads in database: {FacebookAd.objects.count()}")
    print(f"Recent ads:")
    
    for ad in ads:
        print(f"\n📄 {ad.page.page_name} (ID: {ad.id})")
        print(f"   📹 Has Video: {ad.has_video}")
        print(f"   🖼️ Has Images: {ad.has_images}")
        print(f"   📷 Primary Thumbnail: {ad.primary_thumbnail_url or 'None'}")
        print(f"   🎨 First Image: {ad.first_image_url or 'None'}")
        print(f"   💾 Download Status: {ad.media_download_status}")
        
        if ad.image_urls:
            print(f"   🔗 Original FB URLs: {len(ad.image_urls)}")
            print(f"      Sample: {ad.image_urls[0][:60]}...")
    
    print(f"\n🌐 Gallery: http://192.168.1.105:8000/gallery/")
    print(f"🔧 Collector: http://192.168.1.105:8000/")
    
    print(f"\n🎯 What should work now:")
    print(f"   ✅ Page names display correctly")
    print(f"   ✅ Videos open full-screen")  
    print(f"   ✅ Images show directly from Facebook URLs")
    print(f"   ✅ Graceful fallbacks when images can't load")

if __name__ == '__main__':
    show_gallery_status()