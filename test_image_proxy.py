#!/usr/bin/env python
"""
Test image proxy functionality
"""

import os
import sys
import django

# Setup Django
sys.path.append('/root/.openclaw/workspace/facebook-ads-downloader-main')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'youtube_ads_downloader.settings')
django.setup()

from downloader.models import FacebookAd
import requests

def test_image_proxy():
    print("🖼️ TESTING IMAGE PROXY")
    print("=" * 40)
    
    # Get a recent ad with images
    recent_ads = FacebookAd.objects.filter(has_images=True).order_by('-id')[:3]
    
    if not recent_ads:
        print("❌ No ads with images found")
        return
    
    for ad in recent_ads:
        print(f"\n📄 Testing: {ad.page.page_name}")
        print(f"🖼️ Images in DB: {len(ad.image_urls)}")
        
        if ad.image_urls:
            test_url = ad.image_urls[0]
            print(f"🔗 Testing URL: {test_url[:50]}...")
            
            # Test direct access
            print("\n1️⃣ Testing direct access...")
            try:
                response = requests.get(test_url, timeout=5)
                print(f"   Direct: {response.status_code} - {'✅ Success' if response.status_code == 200 else '❌ Failed'}")
            except Exception as e:
                print(f"   Direct: ❌ Error - {e}")
            
            # Test proxy access
            print("2️⃣ Testing proxy access...")
            proxy_url = f"http://127.0.0.1:8000/proxy-image/?url={test_url}"
            try:
                response = requests.get(proxy_url, timeout=10)
                print(f"   Proxy: {response.status_code} - {'✅ Success' if response.status_code == 200 else '❌ Failed'}")
                if response.status_code == 200:
                    content_type = response.headers.get('content-type', 'unknown')
                    size = len(response.content)
                    print(f"   Content: {content_type}, Size: {size} bytes")
            except Exception as e:
                print(f"   Proxy: ❌ Error - {e}")
        
        # Show what URLs are available
        print(f"🔍 Available URLs:")
        print(f"   Primary Thumbnail: {ad.primary_thumbnail_url or 'None'}")
        print(f"   First Image: {ad.first_image_url or 'None'}")
    
    print(f"\n🌐 Gallery URL: http://192.168.1.105:8000/gallery/")
    print(f"Test proxy directly: http://192.168.1.105:8000/proxy-image/?url=<facebook_image_url>")

if __name__ == '__main__':
    test_image_proxy()