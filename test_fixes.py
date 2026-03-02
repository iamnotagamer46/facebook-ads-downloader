#!/usr/bin/env python
"""
Quick test script to verify swipefile media fixes
Run this to check if the fixes are working
"""

import os
import sys
import django

# Setup Django
sys.path.append('/root/.openclaw/workspace/facebook-ads-downloader-main')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'youtube_ads_downloader.settings')
django.setup()

from django.conf import settings
from downloader.models import FacebookAd

def main():
    print("🎯 SWIPEFILE FIX VERIFICATION")
    print("=" * 40)
    
    # Check settings
    print("1. CHECKING DJANGO SETTINGS...")
    media_root = getattr(settings, 'MEDIA_ROOT', None)
    media_url = getattr(settings, 'MEDIA_URL', None)
    
    if media_root and media_url:
        print(f"✅ MEDIA_ROOT: {media_root}")
        print(f"✅ MEDIA_URL: {media_url}")
    else:
        print("❌ Media settings missing")
        return
    
    # Check directory structure
    print("\n2. CHECKING DIRECTORIES...")
    if os.path.exists(media_root):
        print(f"✅ Media directory exists: {media_root}")
        
        subdirs = ['videos', 'images', 'thumbnails']
        for subdir in subdirs:
            subdir_path = os.path.join(media_root, subdir)
            if os.path.exists(subdir_path):
                files = len(os.listdir(subdir_path))
                print(f"✅ {subdir}: {files} files")
            else:
                print(f"⚠️  {subdir}: Creating directory...")
                os.makedirs(subdir_path, exist_ok=True)
    else:
        print(f"⚠️  Creating media directory: {media_root}")
        os.makedirs(media_root, exist_ok=True)
    
    # Check database
    print("\n3. CHECKING DATABASE...")
    total_ads = FacebookAd.objects.count()
    ads_with_video = FacebookAd.objects.filter(has_video=True).count()
    ads_with_images = FacebookAd.objects.filter(has_images=True).count()
    
    print(f"📊 Total Ads: {total_ads}")
    print(f"📹 With Video: {ads_with_video}")
    print(f"🖼️  With Images: {ads_with_images}")
    
    if total_ads > 0:
        print("\n4. CHECKING RECENT ADS...")
        recent_ads = FacebookAd.objects.all()[:3]
        
        for i, ad in enumerate(recent_ads, 1):
            print(f"\n--- Ad {i}: {ad.page.page_name[:30]} ---")
            print(f"Video URL: {ad.video_file_url or 'None'}")
            print(f"Image URL: {ad.first_image_url or 'None'}")
            print(f"Status: {ad.media_download_status}")
            
            # Check file existence
            missing = ad.verify_media_files_exist()
            if missing:
                print(f"❌ Missing: {missing}")
            else:
                print(f"✅ Files OK")
    
    print("\n" + "=" * 40)
    print("🎯 NEXT STEPS:")
    print("1. Restart your Django server")
    print("2. Go to /gallery/ in your browser") 
    print("3. Check if images show up properly")
    print("4. Try clicking on a video for full-screen playback")
    print("\nIf issues persist, send me the page names and URLs you mentioned!")

if __name__ == '__main__':
    main()