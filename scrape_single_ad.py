#!/usr/bin/env python3
"""
Single Ad Scraper - Enhanced version for specific URLs
"""

import os
import sys
import django
from pathlib import Path

# Setup Django environment
sys.path.append('/root/.openclaw/workspace/facebook-ads-downloader-main')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'youtube_ads_downloader.settings')
django.setup()

from enhanced_scraper import EnhancedFacebookScraper

def scrape_single_ad(url):
    """Scrape a single Facebook ad with enhanced extraction"""
    
    print("🎯 **Enhanced Facebook Ad Scraper**")
    print(f"🔗 **Processing:** {url}")
    print("=" * 60)
    
    scraper = EnhancedFacebookScraper()
    
    try:
        # Extract comprehensive data
        print("📊 **Extracting comprehensive ad data...**")
        ad_data = scraper.extract_comprehensive_ad_data(url)
        
        if ad_data:
            print("✅ **Ad data extraction successful!**")
            print(f"   📱 Brand: {ad_data.get('page_name', 'Unknown')}")
            print(f"   📝 Ad Copy: {'✅ Found' if ad_data.get('ad_text') else '❌ Not found'}")
            print(f"   🔗 Button: {ad_data.get('button_text', 'Not found')}")
            print(f"   🌐 Destination: {'✅ Found' if ad_data.get('destination_url') else '❌ Not found'}")
            
            # Download media
            print("\n📥 **Downloading media assets...**")
            has_media = scraper.download_media_with_progress(ad_data)
            
            # Save to database
            print("\n💾 **Saving to database...**")
            ad = scraper.save_enhanced_data(ad_data)
            
            print(f"\n🎉 **Ad Successfully Processed!**")
            print(f"**Database ID:** {ad.id}")
            print(f"**Quality Score:** {ad.quality_score}/100")
            print(f"**Gallery URL:** http://192.168.1.105:8000/gallery/")
            
            return ad
        else:
            print("❌ **Enhanced extraction failed**")
            return None
    
    except Exception as e:
        print(f"❌ **Error during scraping:** {e}")
        return None
    
    finally:
        scraper.close()

if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python scrape_single_ad.py <facebook_ad_url>")
        sys.exit(1)
    
    url = sys.argv[1]
    scrape_single_ad(url)