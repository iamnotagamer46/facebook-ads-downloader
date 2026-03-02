#!/usr/bin/env python3
"""
Test the improved system end-to-end
"""

import os
import django

# Setup Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'youtube_ads_downloader.settings')
django.setup()

from downloader.models import FacebookAd, FacebookPage
import requests

def test_gallery_and_video_paths():
    print("🧪 **Testing Improved Gallery System**")
    print("=" * 50)
    
    # Test database state
    print("1. **Database Test:**")
    ads = FacebookAd.objects.select_related('page').order_by('-collected_at')[:3]
    for i, ad in enumerate(ads, 1):
        print(f"   {i}. **{ad.page.page_name}** - Quality: {ad.quality_score}/100")
        print(f"      Ad Copy: {'✅ Yes' if ad.ad_text else '❌ No'} ({len(ad.ad_text or '')} chars)")
        print(f"      Headline: {ad.headline or 'None'}")
        print(f"      Button CTA: {ad.button_text or 'None'}")
        print(f"      Video Path: {ad.video_file_path or 'None'}")
        
        # Test video file existence
        if ad.video_file_path:
            video_full_path = f"media/{ad.video_file_path}"
            if os.path.exists(video_full_path):
                file_size = os.path.getsize(video_full_path)
                print(f"      Video File: ✅ Exists ({file_size/1024/1024:.1f}MB)")
            else:
                print(f"      Video File: ❌ Missing at {video_full_path}")
        print()
    
    # Test gallery response
    print("2. **Gallery Response Test:**")
    try:
        response = requests.get("http://127.0.0.1:8000/gallery/", timeout=10)
        print(f"   Status Code: {response.status_code}")
        
        if response.status_code == 200:
            # Check for key content
            content = response.text
            if "Nutrition Geeks" in content:
                print("   ✅ Real brand names found")
            if "videos/" in content and "media/media/" not in content:
                print("   ✅ Video paths are fixed (no double media/)")
            if "View Ad Copy" in content:
                print("   ✅ Ad copy buttons found")
            if "Play Video" in content:
                print("   ✅ Video play buttons found")
        else:
            print(f"   ❌ Gallery failed to load: {response.status_code}")
    except Exception as e:
        print(f"   ❌ Error testing gallery: {e}")
    
    # Test video serving
    print("\\n3. **Video Serving Test:**")
    nutrition_geeks_ad = FacebookAd.objects.filter(page__page_name="Nutrition Geeks").first()
    if nutrition_geeks_ad and nutrition_geeks_ad.video_file_path:
        try:
            video_url = f"http://127.0.0.1:8000/media/{nutrition_geeks_ad.video_file_path}"
            response = requests.head(video_url, timeout=5)
            print(f"   Video URL: {video_url}")
            print(f"   Status Code: {response.status_code}")
            if response.status_code == 200:
                print(f"   ✅ Video serves correctly")
                print(f"   Content-Type: {response.headers.get('Content-Type', 'Unknown')}")
            else:
                print(f"   ❌ Video serving failed")
        except Exception as e:
            print(f"   ❌ Error testing video: {e}")
    
    print("\\n4. **Data Quality Summary:**")
    total_ads = FacebookAd.objects.count()
    high_quality = FacebookAd.objects.filter(quality_score__gte=80).count()
    with_ad_copy = FacebookAd.objects.filter(ad_text__isnull=False).exclude(ad_text='').count()
    with_videos = FacebookAd.objects.filter(has_video=True).count()
    
    print(f"   Total Ads: {total_ads}")
    print(f"   High Quality (80+): {high_quality} ({high_quality/total_ads*100:.1f}%)")
    print(f"   With Ad Copy: {with_ad_copy} ({with_ad_copy/total_ads*100:.1f}%)")
    print(f"   With Videos: {with_videos} ({with_videos/total_ads*100:.1f}%)")
    
    print("\\n🎯 **System Status:** All tests completed!")

if __name__ == "__main__":
    test_gallery_and_video_paths()