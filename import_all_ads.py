#!/usr/bin/env python3
"""
Import All Successful Ads Back Into Database
"""

import os
import sys
import django

# Setup Django
sys.path.append('/root/.openclaw/workspace/facebook-ads-downloader-main')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'youtube_ads_downloader.settings')
django.setup()

from downloader.models import FacebookAd, FacebookPage
import subprocess
import time

def import_all_ads():
    """Import all successfully downloaded ads back into database"""
    
    print("🚀 IMPORTING ALL SUCCESSFUL ADS")
    
    # List of all successful ad URLs (excluding duplicates)
    successful_ads = [
        "https://www.facebook.com/ads/library/?id=24901544972783841",  # Forever Family Insurance
        "https://www.facebook.com/ads/library/?id=1303301701283716",   # MCaffeine
        "https://www.facebook.com/ads/library/?id=2684968161860085",   # Pilgrim
        "https://www.facebook.com/ads/library/?id=1264511178800454",   # Hoodies For Heroes
        "https://www.facebook.com/ads/library/?id=1510308756674043",   # Flo Mattress
        "https://www.facebook.com/ads/library/?id=733140869296371",    # Meta Ad Library
        "https://www.facebook.com/ads/library/?id=2274371703083684",   # Business Ad
        "https://www.facebook.com/ads/library/?id=1367051991218877",   # Spacegoods
        "https://www.facebook.com/ads/library/?id=766376522816153",    # Hoodies For Heroes (2)
        "https://www.facebook.com/ads/library/?id=1192288426253726",   # Select Country
        "https://www.facebook.com/ads/library/?id=781985377490859",    # Select Country (2)
        "https://www.facebook.com/ads/library/?id=2217109615428864",   # Nutrition Goods (retry)
    ]
    
    success_count = 0
    error_count = 0
    
    for i, ad_url in enumerate(successful_ads, 1):
        ad_id = ad_url.split('=')[-1]
        print(f"\n[{i}/{len(successful_ads)}] Importing {ad_id}...")
        
        # Check if already exists
        existing = FacebookAd.objects.filter(ad_id=ad_id).first()
        if existing:
            print(f"   ✅ Already exists, skipping")
            success_count += 1
            continue
        
        try:
            # Run the scraper to import this ad
            result = subprocess.run([
                'python', '/root/.openclaw/workspace/skills/facebook-ads-scraper/scripts/enhanced_auto_scraper.py',
                ad_url
            ], capture_output=True, text=True, timeout=45)
            
            if "Fixed download:" in result.stdout or "Success" in result.stdout:
                success_count += 1
                print(f"   ✅ Successfully imported")
            else:
                error_count += 1
                print(f"   ❌ Failed to import")
                if result.stderr:
                    print(f"      Error: {result.stderr[:100]}")
                    
        except Exception as e:
            error_count += 1
            print(f"   ❌ Exception: {e}")
        
        # Brief pause between imports
        if i < len(successful_ads):
            time.sleep(2)
    
    print(f"\n📊 IMPORT COMPLETE")
    print(f"✅ Successful: {success_count}")
    print(f"❌ Failed: {error_count}")
    
    # Check final database count
    total_ads = FacebookAd.objects.count()
    print(f"📈 Total ads in database: {total_ads}")
    
    return success_count, error_count

if __name__ == "__main__":
    import_all_ads()