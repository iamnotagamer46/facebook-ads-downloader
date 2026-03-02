#!/usr/bin/env python
"""
Test enhanced scraper to extract links and buttons
"""

import os
import sys
import django

# Setup Django
sys.path.append('/root/.openclaw/workspace/facebook-ads-downloader-main')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'youtube_ads_downloader.settings')
django.setup()

from downloader.views_enhanced import FacebookAdScraper

def test_enhanced_extraction():
    """Test enhanced extraction on one of Sam's URLs"""
    
    test_url = "https://www.facebook.com/ads/library/?id=766376522816153"  # Hoodies For Heroes
    
    print("🧪 TESTING ENHANCED SCRAPER")
    print("=" * 50)
    print(f"URL: {test_url}")
    
    scraper = FacebookAdScraper()
    
    try:
        success, ad_data, warnings = scraper.scrape_facebook_ad(test_url)
        
        if success:
            print(f"✅ Scraping successful!")
            print(f"\n📄 PAGE INFO:")
            print(f"   Name: '{ad_data.get('page_name')}'")
            print(f"   Logo URL: '{ad_data.get('page_logo_url', 'Not found')}'")
            print(f"   Verified: {ad_data.get('is_verified')}")
            
            print(f"\n🔗 LINKS & BUTTONS:")
            print(f"   Call to Action: '{ad_data.get('call_to_action', 'Not found')}'")
            print(f"   Button Text: '{ad_data.get('button_text', 'Not found')}'")
            print(f"   Destination URL: '{ad_data.get('destination_url', 'Not found')}'")
            
            print(f"\n📝 CONTENT:")
            print(f"   Ad Text: '{ad_data.get('ad_text', 'Not found')[:100]}...'")
            print(f"   Headline: '{ad_data.get('headline', 'Not found')}'")
            
            print(f"\n📊 PERFORMANCE:")
            print(f"   Impressions: {ad_data.get('impressions_estimate', 0):,}")
            
            print(f"\n🖼️ MEDIA:")
            print(f"   Video: {ad_data.get('has_video')}")
            print(f"   Images: {ad_data.get('has_images')} ({len(ad_data.get('image_urls', []))} URLs)")
            
            print(f"\n⚠️ WARNINGS ({len(warnings)}):")
            for warning in warnings[:3]:
                print(f"   • {warning}")
            
        else:
            print(f"❌ Scraping failed!")
            print(f"Warnings: {warnings}")
            
    except Exception as e:
        print(f"💥 Error: {e}")
    
    finally:
        scraper.close()
    
    print(f"\n🎯 Next: Run update_page_logos.py to set the working logo URLs")

if __name__ == '__main__':
    test_enhanced_extraction()