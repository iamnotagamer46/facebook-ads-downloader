#!/usr/bin/env python
"""
Check the current database state
"""

import os
import sys
import django

# Setup Django
sys.path.append('/root/.openclaw/workspace/facebook-ads-downloader-main')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'youtube_ads_downloader.settings')
django.setup()

from downloader.models import FacebookAd, FacebookPage

def check_database():
    print("📊 CURRENT DATABASE STATE")
    print("=" * 50)
    
    # Show all ads with their details
    ads = FacebookAd.objects.all().order_by('-id')
    
    print(f"Total ads: {ads.count()}")
    
    for ad in ads:
        print(f"\n📄 Ad Database ID: {ad.id}")
        print(f"   🆔 Ad ID: {ad.ad_id}")
        print(f"   📄 Page: {ad.page.page_name}")
        print(f"   📝 URL: {ad.ad_url}")
        print(f"   📅 Created: {ad.collected_at}")
        print(f"   📹 Video: {ad.has_video}")
        print(f"   🖼️ Images: {ad.has_images} ({len(ad.image_urls)} URLs)")

if __name__ == '__main__':
    check_database()