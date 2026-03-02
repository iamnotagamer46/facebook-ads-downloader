#!/usr/bin/env python
"""
Test complete swipefile flow from scraping to display
"""

import os
import sys
import django
import requests

# Setup Django
sys.path.append('/root/.openclaw/workspace/facebook-ads-downloader-main')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'youtube_ads_downloader.settings')
django.setup()

from downloader.views_enhanced import FacebookAdScraper, save_ad_to_database
from downloader.models import FacebookAd

def test_complete_flow():
    print("🧪 TESTING COMPLETE SWIPEFILE FLOW")
    print("=" * 50)
    
    # Test URL (Hoodies For Heroes)
    test_url = "https://www.facebook.com/ads/library/?id=766376522816153"
    expected_page = "Hoodies For Heroes"
    
    print(f"📱 Testing URL: {test_url}")
    print(f"🏷️ Expected Page: {expected_page}")
    
    # Step 1: Scrape the ad
    print("\n1️⃣ SCRAPING AD...")
    scraper = FacebookAdScraper()
    
    try:
        success, ad_data, warnings = scraper.scrape_facebook_ad(test_url)
        
        if success:
            print(f"✅ Scraping successful!")
            print(f"📄 Page: '{ad_data.get('page_name')}'")
            print(f"📝 Ad Text: '{ad_data.get('ad_text', 'Not found')[:50]}...'")
            print(f"📊 Impressions: {ad_data.get('impressions_estimate')}")
            print(f"📹 Video: {ad_data.get('has_video')}")
            print(f"🖼️ Images: {ad_data.get('has_images')} ({len(ad_data.get('image_urls', []))} URLs)")
            print(f"💾 Download Status: {ad_data.get('media_download_status')}")
            
            if warnings:
                print(f"⚠️ Warnings: {len(warnings)}")
                for warning in warnings[:3]:
                    print(f"   • {warning}")
            
            # Step 2: Save to database
            print("\n2️⃣ SAVING TO DATABASE...")
            try:
                ad_obj, created = save_ad_to_database(ad_data)
                if created:
                    print(f"✅ New ad saved to database: ID {ad_obj.id}")
                else:
                    print(f"✅ Existing ad updated: ID {ad_obj.id}")
                    
                # Step 3: Test database retrieval
                print("\n3️⃣ TESTING DATABASE RETRIEVAL...")
                saved_ad = FacebookAd.objects.get(id=ad_obj.id)
                print(f"📄 Saved Page: {saved_ad.page.page_name}")
                print(f"📹 Video URL: {saved_ad.video_file_url or 'None'}")
                print(f"🖼️ Primary Image: {saved_ad.primary_thumbnail_url or 'None'}")
                print(f"💾 Status: {saved_ad.media_download_status}")
                
                # Step 4: Check for file existence
                print("\n4️⃣ CHECKING FILE EXISTENCE...")
                missing_files = saved_ad.verify_media_files_exist()
                if missing_files:
                    print(f"❌ Missing files: {missing_files}")
                else:
                    print(f"✅ All referenced files exist")
                
                print(f"\n🎯 SUCCESS! Ad saved as ID {ad_obj.id}")
                print(f"🌐 View in gallery: http://192.168.1.105:8000/gallery/")
                
            except Exception as e:
                print(f"❌ Database save failed: {e}")
        
        else:
            print(f"❌ Scraping failed!")
            print(f"Warnings: {warnings}")
            
    except Exception as e:
        print(f"💥 Error: {e}")
    
    finally:
        scraper.close()
    
    print("\n" + "=" * 50)
    print("🏁 COMPLETE FLOW TEST FINISHED")

if __name__ == '__main__':
    test_complete_flow()