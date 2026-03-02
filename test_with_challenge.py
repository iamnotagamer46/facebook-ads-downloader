#!/usr/bin/env python3
"""
Test Facebook ad scraping with challenge handling
"""

from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time

def test_facebook_with_challenge():
    """Test Facebook access with proper challenge handling"""
    
    print("🔍 TESTING FACEBOOK WITH CHALLENGE HANDLING")
    print("=" * 50)
    
    # Setup Chrome options
    options = Options()
    options.add_argument("--headless")
    options.add_argument("--disable-gpu")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--window-size=1920x1080")
    options.add_argument("--disable-blink-features=AutomationControlled")
    
    # Add proper user agent
    options.add_argument("--user-agent=Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")
    
    # Disable automation flags
    options.add_experimental_option("excludeSwitches", ["enable-automation"])
    options.add_experimental_option('useAutomationExtension', False)
    
    # Add proxy using requests-style format
    options.add_argument("--proxy-server=146.19.28.161:12323")
    options.add_argument("--proxy-auth=14a6882b108ed:8e9da00e05")
    
    driver = webdriver.Chrome(options=options)
    driver.set_page_load_timeout(30)
    
    # Execute script to hide webdriver properties
    driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
    
    try:
        ad_url = "https://www.facebook.com/ads/library/?id=1877813482640272"
        print(f"🌐 Loading: {ad_url}")
        
        driver.get(ad_url)
        print(f"📄 Initial page title: {driver.title}")
        print(f"🔗 Current URL: {driver.current_url}")
        
        # Check if we got a challenge page
        if driver.title == "Ad Library" and len(driver.page_source) < 1000:
            print("🔄 Detected challenge page - waiting for reload...")
            
            # Wait for the challenge to complete and page to reload
            wait = WebDriverWait(driver, 20)
            
            # Wait for either the page to change or content to load
            try:
                # Wait for more substantial content to load
                wait.until(lambda driver: len(driver.page_source) > 10000 or driver.title != "Ad Library")
                print("✅ Page reloaded after challenge!")
            except:
                print("⏰ Timeout waiting for challenge resolution")
        
        # Give it extra time to fully load
        print("⏳ Waiting additional 5 seconds for full page load...")
        time.sleep(5)
        
        print(f"📄 Final page title: {driver.title}")
        print(f"🔗 Final URL: {driver.current_url}")
        print(f"📊 Page source length: {len(driver.page_source)}")
        
        # Save the final page source
        with open('/tmp/facebook_final.html', 'w', encoding='utf-8') as f:
            f.write(driver.page_source)
        print("💾 Saved final page to /tmp/facebook_final.html")
        
        # Look for actual ad content
        page_source = driver.page_source.lower()
        
        indicators = {
            "ads library": "🎯" if "ads library" in page_source else "❌",
            "impression": "📊" if "impression" in page_source else "❌", 
            "video": "📹" if "<video" in page_source else "❌",
            "img scontent": "🖼️" if "scontent" in page_source else "❌",
            "shop now": "🛒" if "shop now" in page_source else "❌",
            "learn more": "📚" if "learn more" in page_source else "❌"
        }
        
        print("\n🔍 Content indicators:")
        for indicator, status in indicators.items():
            print(f"   {status} {indicator}")
        
        # Check for errors
        error_indicators = ["temporarily down", "error", "blocked", "access denied"]
        errors_found = [err for err in error_indicators if err in page_source]
        
        if errors_found:
            print(f"\n❌ Errors found: {', '.join(errors_found)}")
        else:
            print("\n✅ No obvious errors detected!")
            
        return len(driver.page_source) > 10000 and not errors_found
        
    except Exception as e:
        print(f"💥 Error: {e}")
        return False
    
    finally:
        driver.quit()

if __name__ == "__main__":
    success = test_facebook_with_challenge()
    print(f"\n🏁 Test result: {'✅ SUCCESS' if success else '❌ FAILED'}")