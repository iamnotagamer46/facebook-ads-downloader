#!/usr/bin/env python3
"""
Screenshot Facebook without proxy to show normal layout
"""

from selenium import webdriver
from selenium.webdriver.chrome.options import Options
import time

def screenshot_facebook_no_proxy():
    """Screenshot Facebook ad without proxy"""
    
    print("📸 Taking screenshot of Facebook ad WITHOUT proxy (for layout reference)...")
    
    options = Options()
    options.add_argument("--headless")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--disable-gpu")
    options.add_argument("--window-size=1400,1000")
    options.add_argument("--user-agent=Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")
    
    driver = webdriver.Chrome(options=options)
    driver.set_page_load_timeout(15)
    
    try:
        facebook_url = "https://www.facebook.com/ads/library/?id=1877813482640272"
        print(f"🌐 Loading WITHOUT proxy: {facebook_url}")
        
        driver.get(facebook_url)
        time.sleep(3)
        
        print(f"📄 Page title: {driver.title}")
        print(f"📊 Page source length: {len(driver.page_source)}")
        
        screenshot_path = "/root/.openclaw/workspace/facebook_no_proxy.png"
        driver.save_screenshot(screenshot_path)
        
        print(f"✅ Screenshot saved: {screenshot_path}")
        
        # Check what we got
        page_content = driver.page_source.lower()
        if "blocked" in page_content or "access denied" in page_content:
            print("🚫 IP blocked by Facebook")
        elif "temporarily down" in page_content:
            print("❌ Facebook error page")
        elif len(page_content) > 10000:
            print("✅ Got substantial content")
        else:
            print(f"❓ Got {len(page_content)} characters of content")
        
        return screenshot_path
        
    except Exception as e:
        print(f"❌ Error: {e}")
        return None
    finally:
        driver.quit()

if __name__ == "__main__":
    screenshot_facebook_no_proxy()