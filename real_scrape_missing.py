#!/usr/bin/env python3
"""
REAL scraping of missing ads - NO FAKE DATA
"""

import os
import sys
import subprocess
import time

def real_scrape_missing_ads():
    """Properly scrape the 6 missing ads with REAL data extraction"""
    
    # The 6 ads that need REAL scraping (not fake data)
    missing_urls = [
        "https://www.facebook.com/ads/library/?id=781985377490859",
        "https://www.facebook.com/ads/library/?id=766376522816153",  
        "https://www.facebook.com/ads/library/?id=733140869296371",
        "https://www.facebook.com/ads/library/?id=2274371703083684",
        "https://www.facebook.com/ads/library/?id=1367051991218877",
        "https://www.facebook.com/ads/library/?id=1192288426253726"
    ]
    
    print("🎯 REAL SCRAPING - Getting actual Facebook ad data")
    print("⚠️  NO FAKE DATA - Only real extracted information")
    print()
    
    success_count = 0
    
    for i, url in enumerate(missing_urls, 1):
        ad_id = url.split('=')[-1]
        print(f"[{i}/6] 🔍 Real scraping: {ad_id}")
        print(f"URL: {url}")
        
        try:
            # Use the enhanced scraper that extracts REAL data
            result = subprocess.run([
                'python', 
                '/root/.openclaw/workspace/skills/facebook-ads-scraper/scripts/enhanced_auto_scraper.py',
                url
            ], 
            cwd='/root/.openclaw/workspace/facebook-ads-downloader-main',
            capture_output=True, 
            text=True, 
            timeout=60
            )
            
            # Check if it worked
            if "Success" in result.stdout or "Fixed download:" in result.stdout:
                success_count += 1
                print(f"✅ REAL data extracted successfully")
                
                # Try to extract brand name from output
                if "Page name:" in result.stdout:
                    brand_line = [line for line in result.stdout.split('\n') if 'Page name:' in line]
                    if brand_line:
                        brand = brand_line[0].split('Page name:')[-1].strip()
                        print(f"   📈 Real brand: {brand}")
                
                # Try to extract CTA from output  
                if "Button:" in result.stdout:
                    cta_line = [line for line in result.stdout.split('\n') if 'Button:' in line]
                    if cta_line:
                        cta = cta_line[0].split('Button:')[-1].strip()
                        print(f"   🔘 Real CTA: {cta}")
                        
            else:
                print(f"❌ FAILED - No real data extracted")
                if result.stderr:
                    print(f"   Error: {result.stderr[:100]}")
                    
        except subprocess.TimeoutExpired:
            print(f"⏰ TIMEOUT - Facebook might be blocking")
            
        except Exception as e:
            print(f"❌ ERROR: {e}")
        
        print()
        
        # Pause between requests
        if i < len(missing_urls):
            time.sleep(3)
    
    print(f"📊 REAL SCRAPING RESULTS:")
    print(f"✅ Successfully scraped: {success_count}/6 ads")
    print(f"❌ Failed: {6 - success_count}/6 ads")
    
    return success_count

if __name__ == "__main__":
    real_scrape_missing_ads()