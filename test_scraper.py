#!/usr/bin/env python
"""
Test scraper on specific Facebook Ad Library URLs
"""

import os
import sys
import django

# Setup Django
sys.path.append('/root/.openclaw/workspace/facebook-ads-downloader-main')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'youtube_ads_downloader.settings')
django.setup()

from downloader.views_enhanced import FacebookAdScraper

def test_urls():
    urls = [
        "https://www.facebook.com/ads/library/?id=2217109615428864",  # Spacegoods
        "https://www.facebook.com/ads/library/?id=766376522816153"    # Nutrition Goods
    ]
    
    expected_pages = ["Spacegoods", "Nutrition Goods"]
    
    scraper = FacebookAdScraper()
    
    for i, (url, expected_page) in enumerate(zip(urls, expected_pages)):
        print(f"\n{'='*60}")
        print(f"🧪 TESTING URL {i+1}: {expected_page}")
        print(f"URL: {url}")
        print('='*60)
        
        try:
            success, ad_data, warnings = scraper.scrape_facebook_ad(url)
            
            if success:
                print(f"✅ Scraping successful!")
                print(f"📄 Page Name: '{ad_data.get('page_name', 'NOT FOUND')}' (Expected: '{expected_page}')")
                print(f"🆔 Page ID: {ad_data.get('page_id', 'NOT FOUND')}")
                print(f"🔗 Page URL: {ad_data.get('page_url', 'NOT FOUND')}")
                print(f"📝 Ad Text: {ad_data.get('ad_text', 'NOT FOUND')[:100]}...")
                print(f"📊 Impressions: {ad_data.get('impressions_estimate', 'NOT FOUND')}")
                print(f"📹 Has Video: {ad_data.get('has_video', False)}")
                print(f"🖼️  Has Images: {ad_data.get('has_images', False)}")
                print(f"📷 Image URLs Found: {len(ad_data.get('image_urls', []))}")
                
                if ad_data.get('image_urls'):
                    print("🔍 Sample Image URLs:")
                    for j, img_url in enumerate(ad_data['image_urls'][:3]):
                        print(f"   {j+1}. {img_url}")
                
                # Check if page name matches
                if expected_page.lower() in ad_data.get('page_name', '').lower():
                    print(f"✅ Page name correct!")
                else:
                    print(f"❌ Page name WRONG! Got '{ad_data.get('page_name')}', expected '{expected_page}'")
                
                # Check warnings
                if warnings:
                    print(f"⚠️  Warnings: {warnings}")
                    
            else:
                print(f"❌ Scraping failed!")
                print(f"Warnings: {warnings}")
                
        except Exception as e:
            print(f"💥 Error: {e}")
    
    scraper.close()
    print(f"\n{'='*60}")
    print("🎯 TEST COMPLETE")

if __name__ == '__main__':
    test_urls()