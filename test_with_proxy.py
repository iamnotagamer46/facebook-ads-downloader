#!/usr/bin/env python3
"""
Test Facebook Ad Scraper with Proxy Support
Usage: python test_with_proxy.py <ad_url> [proxy_host] [proxy_port] [proxy_username] [proxy_password]
"""

import sys
import os
import django

# Setup Django environment
sys.path.append('/root/.openclaw/workspace/facebook-ads-downloader-main')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'youtube_ads_downloader.settings')
django.setup()

from enhanced_scraper import EnhancedFacebookScraper
from downloader.views_enhanced import save_ad_to_database

def test_proxy_scraper(ad_url, proxy_host=None, proxy_port=None, proxy_username=None, proxy_password=None):
    """Test the enhanced scraper with proxy support"""
    
    print("🚀 FACEBOOK AD SCRAPER WITH PROXY SUPPORT")
    print("=" * 50)
    
    if proxy_host and proxy_port:
        print(f"🌐 Proxy: {proxy_host}:{proxy_port}")
        if proxy_username:
            print(f"👤 Auth: {proxy_username}:***")
        print()
    else:
        print("⚠️  No proxy configured - using direct connection")
        print()
    
    scraper = EnhancedFacebookScraper(
        proxy_host=proxy_host,
        proxy_port=proxy_port,
        proxy_username=proxy_username,
        proxy_password=proxy_password
    )
    
    try:
        print(f"🔍 Scraping: {ad_url}")
        print()
        
        ad_data = scraper.extract_comprehensive_ad_data(ad_url)
        
        if ad_data:
            print("✅ SCRAPING SUCCESS!")
            print(f"📋 Ad ID: {ad_data.get('ad_id')}")
            print(f"🏢 Page: {ad_data.get('page_name', 'Unknown')}")
            print(f"📝 Text: {ad_data.get('ad_text', 'Not found')[:100]}...")
            print(f"🎯 CTA: {ad_data.get('button_text', 'None')}")
            print(f"🔗 URL: {ad_data.get('destination_url', 'None')}")
            print(f"📹 Video: {ad_data.get('has_video', False)}")
            print(f"🖼️  Images: {len(ad_data.get('image_urls', []))}")
            print()
            
            # Save to database
            print("💾 Saving to database...")
            ad, created = save_ad_to_database(ad_data)
            print(f"✅ {'Created new' if created else 'Updated'} ad: {ad.ad_id}")
            
        else:
            print("❌ SCRAPING FAILED!")
            print("No ad data returned.")
        
    except Exception as e:
        print(f"💥 ERROR: {e}")
    
    finally:
        scraper.close()
        print("\n🏁 Test completed!")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python test_with_proxy.py <ad_url> [proxy_host] [proxy_port] [proxy_username] [proxy_password]")
        print()
        print("Examples:")
        print("  python test_with_proxy.py 'https://www.facebook.com/ads/library/?id=123456789'")
        print("  python test_with_proxy.py 'https://www.facebook.com/ads/library/?id=123456789' proxy.example.com 8080")
        print("  python test_with_proxy.py 'https://www.facebook.com/ads/library/?id=123456789' proxy.example.com 8080 username password")
        sys.exit(1)
    
    ad_url = sys.argv[1]
    proxy_host = sys.argv[2] if len(sys.argv) > 2 else None
    proxy_port = int(sys.argv[3]) if len(sys.argv) > 3 else None
    proxy_username = sys.argv[4] if len(sys.argv) > 4 else None
    proxy_password = sys.argv[5] if len(sys.argv) > 5 else None
    
    test_proxy_scraper(ad_url, proxy_host, proxy_port, proxy_username, proxy_password)