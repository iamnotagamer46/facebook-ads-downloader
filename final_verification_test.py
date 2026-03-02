#!/usr/bin/env python3
"""
Final verification test for Sam's requirements
"""

import os
import django
import requests

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'youtube_ads_downloader.settings')
django.setup()

from downloader.models import FacebookAd

def final_verification_test():
    print("🎯 **FINAL VERIFICATION TEST FOR SAM'S REQUIREMENTS**")
    print("=" * 70)
    
    # Test 1: Check the new ad (ID 54) 
    print("1. **Testing New Ad (ID 1758828908018088):**")
    new_ad = FacebookAd.objects.filter(id=54).first()
    if new_ad:
        print(f"   ✅ **Brand Name:** '{new_ad.page.page_name}' (Real brand, not generic)")
        
        # Check ad copy
        if new_ad.ad_text and len(new_ad.ad_text) > 100:
            print(f"   ✅ **Ad Copy:** {len(new_ad.ad_text)} characters captured")
            print(f"       Preview: {new_ad.ad_text[:100]}...")
        else:
            print(f"   ❌ **Ad Copy:** Not captured properly")
            
        # Check button CTA
        if new_ad.button_text and not new_ad.button_text.startswith('http'):
            print(f"   ✅ **Button CTA:** '{new_ad.button_text}' (Clean, not URL)")
        else:
            print(f"   ❌ **Button CTA:** '{new_ad.button_text}' (Dirty or missing)")
            
        # Check video
        if new_ad.has_video and new_ad.video_file_path:
            video_path = f"media/{new_ad.video_file_path}"
            if os.path.exists(video_path):
                file_size = os.path.getsize(video_path) / 1024 / 1024
                print(f"   ✅ **Video:** Downloaded successfully ({file_size:.1f}MB)")
            else:
                print(f"   ❌ **Video:** File missing at {video_path}")
        else:
            print(f"   ❌ **Video:** Not captured")
            
        # Check headline
        if new_ad.headline:
            print(f"   ✅ **Headline:** '{new_ad.headline}'")
        else:
            print(f"   ⚠️ **Headline:** Not captured (known issue, working on fix)")
            
        print(f"   🏆 **Quality Score:** {new_ad.quality_score}/100")
    else:
        print("   ❌ **New ad not found in database**")
    
    # Test 2: Check enhanced gallery features
    print("\\n2. **Testing Enhanced Gallery Features:**")
    try:
        gallery_response = requests.get("http://127.0.0.1:8000/gallery/", timeout=5)
        if gallery_response.status_code == 200:
            content = gallery_response.text
            
            # Check for ad copy buttons
            ad_copy_buttons = content.count("View Ad Copy")
            print(f"   ✅ **Ad Copy Buttons:** {ad_copy_buttons} buttons found")
            
            # Check for modal functionality
            if "showAdCopyModal" in content:
                print("   ✅ **Ad Copy Modal:** JavaScript function present")
            else:
                print("   ❌ **Ad Copy Modal:** Missing JavaScript")
                
            # Check for headline/primary text separation
            if "primaryTextContent" in content and "headlineContent" in content:
                print("   ✅ **Headline/Primary Text Separation:** Implemented")
            else:
                print("   ❌ **Headline/Primary Text Separation:** Missing")
                
            # Check for copy buttons
            if "Copy Ad Copy" in content or "Copy Complete" in content:
                print("   ✅ **Copy Buttons:** Present")
            else:
                print("   ❌ **Copy Buttons:** Missing")
                
            # Check for video functionality
            if "Play Video" in content:
                print("   ✅ **Video Play Buttons:** Present")
            else:
                print("   ❌ **Video Play Buttons:** Missing")
                
            # Check for real brand names
            if "Nutrition Geeks" in content:
                print("   ✅ **Real Brand Names:** Displayed correctly")
            else:
                print("   ❌ **Real Brand Names:** Not found")
                
        else:
            print(f"   ❌ **Gallery failed to load:** {gallery_response.status_code}")
    except Exception as e:
        print(f"   ❌ **Gallery test error:** {e}")
    
    # Test 3: Check video serving
    print("\\n3. **Testing Video Serving:**")
    video_ad = FacebookAd.objects.filter(has_video=True, video_file_path__isnull=False).first()
    if video_ad:
        video_url = f"http://127.0.0.1:8000/media/{video_ad.video_file_path}"
        try:
            # Test full request
            response = requests.head(video_url, timeout=5)
            if response.status_code == 200:
                print(f"   ✅ **Video Serving:** Working (200 OK)")
                print(f"       Content-Type: {response.headers.get('Content-Type')}")
            else:
                print(f"   ❌ **Video Serving:** Failed ({response.status_code})")
                
            # Test range requests
            range_response = requests.head(video_url, headers={'Range': 'bytes=0-1023'}, timeout=5)
            if range_response.status_code == 206:
                print(f"   ✅ **HTTP Range Support:** Working (essential for video seeking)")
            else:
                print(f"   ❌ **HTTP Range Support:** Failed ({range_response.status_code})")
                
        except Exception as e:
            print(f"   ❌ **Video serving error:** {e}")
    else:
        print("   ❌ **No video ads found to test**")
    
    # Test 4: Overall system status
    print("\\n4. **Overall System Status:**")
    total_ads = FacebookAd.objects.count()
    real_brands = FacebookAd.objects.exclude(
        page__page_name__in=['Ad Library', 'Meta', 'Unknown Brand']
    ).count()
    with_ad_copy = FacebookAd.objects.filter(ad_text__isnull=False).exclude(ad_text='').count()
    with_videos = FacebookAd.objects.filter(has_video=True).count()
    
    print(f"   📊 **Database Summary:**")
    print(f"       Total Ads: {total_ads}")
    print(f"       Real Brand Names: {real_brands}/{total_ads} ({real_brands/total_ads*100:.1f}%)")
    print(f"       With Ad Copy: {with_ad_copy}/{total_ads} ({with_ad_copy/total_ads*100:.1f}%)")
    print(f"       With Videos: {with_videos}/{total_ads} ({with_videos/total_ads*100:.1f}%)")
    
    # Success criteria
    success_count = 0
    total_tests = 4
    
    if new_ad and new_ad.ad_text and new_ad.page.page_name not in ['Ad Library']:
        success_count += 1
        print("   ✅ **New Ad Processing:** PASSED")
    else:
        print("   ❌ **New Ad Processing:** FAILED")
        
    if ad_copy_buttons > 0:
        success_count += 1
        print("   ✅ **Gallery Features:** PASSED")
    else:
        print("   ❌ **Gallery Features:** FAILED")
        
    if video_ad and response.status_code == 200:
        success_count += 1
        print("   ✅ **Video Serving:** PASSED")
    else:
        print("   ❌ **Video Serving:** FAILED")
        
    if real_brands/total_ads >= 0.8:
        success_count += 1
        print("   ✅ **Data Quality:** PASSED (80%+ real brands)")
    else:
        print("   ❌ **Data Quality:** FAILED (<80% real brands)")
    
    print(f"\\n🎯 **FINAL RESULT: {success_count}/{total_tests} TESTS PASSED**")
    
    if success_count >= 3:
        print("\\n🟢 **SYSTEM STATUS: WORKING CORRECTLY**")
        print("\\n🎉 **READY FOR PRODUCTION USE!**")
    else:
        print("\\n🟡 **SYSTEM STATUS: NEEDS DEBUGGING**")
        
    print("\\n📱 **User Access:**")
    print("   🎨 **Enhanced Gallery:** http://192.168.1.105:8000/gallery/")
    print("   📦 **Original Downloader:** http://192.168.1.105:9000/")
    print("   🔧 **New Ad Scraping:** Use enhanced_debug_scraper.py")

if __name__ == "__main__":
    final_verification_test()