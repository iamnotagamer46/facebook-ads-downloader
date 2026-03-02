#!/usr/bin/env python3
"""
Refresh All Ads Script - Re-download all ads with the fixed method
"""

import os
import sys
import django
from pathlib import Path

# Setup Django environment
sys.path.append('/root/.openclaw/workspace/facebook-ads-downloader-main')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'youtube_ads_downloader.settings')
django.setup()

from downloader.models import FacebookAd, FacebookPage
import subprocess
import time
import json

class AdRefresher:
    def __init__(self):
        self.fixed_scraper_path = "/root/.openclaw/workspace/skills/facebook-ads-scraper/scripts/enhanced_auto_scraper.py"
        self.success_count = 0
        self.error_count = 0
        
    def get_all_ads(self):
        """Get all ads that need refreshing"""
        ads = FacebookAd.objects.all().order_by('-collected_at')
        return [(ad.ad_url, ad.ad_id, ad.page.page_name if ad.page else 'Unknown') for ad in ads]
    
    def refresh_single_ad(self, ad_url, ad_id, brand_name):
        """Refresh a single ad using the fixed scraper"""
        print(f"\n🔄 Refreshing: {ad_id} ({brand_name})")
        print(f"   URL: {ad_url}")
        
        try:
            # Run the fixed scraper
            cmd = [
                'python', 
                self.fixed_scraper_path,
                ad_url
            ]
            
            result = subprocess.run(
                cmd, 
                capture_output=True, 
                text=True, 
                timeout=60,
                cwd="/root/.openclaw/workspace/facebook-ads-downloader-main"
            )
            
            if result.returncode == 0:
                try:
                    response = json.loads(result.stdout)
                    if response.get('success'):
                        self.success_count += 1
                        print(f"   ✅ Success: {response.get('page_name', 'Unknown')} - {response.get('download_status', 'unknown')}")
                        return True
                    else:
                        self.error_count += 1
                        print(f"   ❌ Failed: {response.get('error', 'Unknown error')}")
                        return False
                except:
                    # Try to parse partial output
                    if "Fixed download:" in result.stdout:
                        self.success_count += 1
                        print(f"   ✅ Success: Downloads detected in output")
                        return True
                    else:
                        self.error_count += 1
                        print(f"   ❌ Failed: Could not parse result")
                        return False
            else:
                self.error_count += 1
                print(f"   ❌ Error: Process failed with code {result.returncode}")
                if result.stderr:
                    print(f"      {result.stderr[:200]}")
                return False
                
        except Exception as e:
            self.error_count += 1
            print(f"   ❌ Exception: {e}")
            return False
    
    def refresh_all(self):
        """Refresh all ads"""
        print("🚀 REFRESHING ALL ADS WITH FIXED DOWNLOADER")
        
        ads = self.get_all_ads()
        total_ads = len(ads)
        
        print(f"📊 Found {total_ads} ads to refresh")
        print("=" * 50)
        
        for i, (ad_url, ad_id, brand_name) in enumerate(ads, 1):
            print(f"\n[{i}/{total_ads}] Processing...")
            
            success = self.refresh_single_ad(ad_url, ad_id, brand_name)
            
            if i < total_ads:
                print("   ⏳ Waiting 3 seconds...")
                time.sleep(3)
        
        print("\n" + "=" * 50)
        print(f"📊 REFRESH COMPLETE")
        print(f"✅ Successful: {self.success_count}")
        print(f"❌ Failed: {self.error_count}")
        print(f"📈 Success Rate: {(self.success_count / total_ads * 100):.1f}%")
        
        return self.success_count, self.error_count

def main():
    """Run the ad refresh process"""
    
    # First, fix the thumbnail issue in the scraper
    print("🔧 Fixing thumbnail issue in scraper...")
    fix_thumbnail_issue()
    
    # Now refresh all ads
    refresher = AdRefresher()
    success, errors = refresher.refresh_all()
    
    if success > 0:
        print(f"\n🎉 Successfully refreshed {success} ads!")
        print("✅ Check the gallery at: http://127.0.0.1:8000/gallery/")
        print("✅ Images should now be loading instead of placeholders!")
    else:
        print(f"\n⚠️ No successful refreshes. Check the error messages above.")

def fix_thumbnail_issue():
    """Quick fix for the thumbnail path issue"""
    scraper_path = "/root/.openclaw/workspace/skills/facebook-ads-scraper/scripts/enhanced_auto_scraper.py"
    
    try:
        with open(scraper_path, 'r') as f:
            content = f.read()
        
        # Fix the thumbnail issue by making thumbnail_path optional
        if "'thumbnail_path'" in content and "downloaded_images.append" in content:
            content = content.replace(
                "downloaded_images.append({",
                "downloaded_images_fixed.append({"
            )
            content = content.replace(
                "'width': 'unknown',\n                                'height': 'unknown'",
                "'width': 'unknown',\n                                'height': 'unknown',\n                                'thumbnail_path': None"
            )
            
            with open(scraper_path, 'w') as f:
                f.write(content)
            
            print("✅ Thumbnail issue fixed in scraper")
        else:
            print("✅ Thumbnail issue already fixed")
    except Exception as e:
        print(f"⚠️ Could not fix thumbnail issue: {e}")

if __name__ == "__main__":
    main()