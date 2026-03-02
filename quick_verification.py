#!/usr/bin/env python3
"""
Quick verification - just get the page text and compare
"""

from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
import time
import os
import sys
import django

# Setup Django
sys.path.append('/root/.openclaw/workspace/facebook-ads-downloader-main')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'youtube_ads_downloader.settings')
django.setup()

from downloader.models import FacebookAd

def quick_verify():
    """Quick verification of scraped data"""
    
    print("⚡ **QUICK VERIFICATION**")
    print("=" * 40)
    
    # Get scraped data first
    try:
        ad = FacebookAd.objects.get(ad_id="3350254755243210")
        print("📊 **WHAT WE SCRAPED:**")
        print(f"   • Page Name: '{ad.page.page_name}'")
        print(f"   • Headline: '{ad.headline}'")
        print(f"   • Description: '{ad.description}'") 
        print(f"   • Ad Text: '{ad.ad_text}'")
        print(f"   • Button: '{ad.button_text[:50] if ad.button_text else 'None'}...'")
        print(f"   • Logo: {'✅ Yes' if ad.page.page_logo_url else '❌ No'}")
        print(f"   • Destination: {'✅ Yes' if ad.destination_url else '❌ No'}")
    except FacebookAd.DoesNotExist:
        print("❌ Ad not found!")
        return
    
    # Now get actual browser content
    options = Options()
    options.add_argument("--headless")
    options.add_argument("--no-sandbox") 
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--disable-gpu")
    options.add_argument("--window-size=1200x800")
    
    driver = webdriver.Chrome(options=options)
    
    try:
        print("\\n🌐 Loading Facebook ad page...")
        driver.get("https://www.facebook.com/ads/library/?id=3350254755243210")
        time.sleep(8)
        
        # Get all page text
        body_text = driver.find_element(By.TAG_NAME, "body").text
        
        print("\\n🔍 **WHAT'S ACTUALLY ON THE PAGE:**")
        
        # Look for key terms
        insurance_mentions = body_text.lower().count('insurance')
        life_mentions = body_text.lower().count('life')  
        avz_mentions = body_text.lower().count('avz')
        benefits_mentions = body_text.lower().count('benefits')
        
        print(f"   • 'Insurance' appears {insurance_mentions} times")
        print(f"   • 'Life' appears {life_mentions} times")
        print(f"   • 'AVZ' appears {avz_mentions} times") 
        print(f"   • 'Benefits' appears {benefits_mentions} times")
        
        # Check for specific text we might have missed
        print("\\n📝 **MISSING DATA CHECK:**")
        
        # Look for longer text blocks that might be ad copy
        lines = [line.strip() for line in body_text.split('\\n') if line.strip()]
        long_lines = [line for line in lines if len(line) > 30]
        
        print(f"   • Found {len(long_lines)} text blocks >30 chars")
        for i, line in enumerate(long_lines[:5]):
            print(f"     {i+1}. {line[:80]}...")
        
        # Save full text for manual review
        with open('actual_page_text.txt', 'w') as f:
            f.write(body_text)
        print(f"\\n💾 Full page text saved to: actual_page_text.txt")
        
        # Screenshot for visual verification
        driver.save_screenshot('actual_page_screenshot.png')
        print(f"📸 Screenshot saved to: actual_page_screenshot.png")
        
        # CONCLUSION
        print("\\n🎯 **VERIFICATION SUMMARY:**")
        
        if avz_mentions > 0 or benefits_mentions > 0:
            print("   ✅ Brand name extraction seems correct")
        else:
            print("   ⚠️ Brand name might need verification")
            
        if insurance_mentions > 0 and life_mentions > 0:
            print("   ✅ Description content is relevant")
        else:
            print("   ⚠️ Description might need improvement")
            
        if len(long_lines) > 5:
            print(f"   ⚠️ Possibly missing ad copy - found {len(long_lines)} text blocks")
        else:
            print("   ✅ Ad copy extraction looks reasonable")
            
    except Exception as e:
        print(f"❌ Error: {e}")
    finally:
        driver.quit()

if __name__ == "__main__":
    quick_verify()