#!/usr/bin/env python3
"""
Take screenshot of actual Facebook ad with proxy
"""

from selenium import webdriver
from selenium.webdriver.chrome.options import Options
import time

def screenshot_facebook_ad():
    """Screenshot the actual Facebook ad"""
    
    print("📸 Taking screenshot of ACTUAL FACEBOOK AD with proxy...")
    
    options = Options()
    options.add_argument("--headless")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--disable-gpu")
    options.add_argument("--window-size=1400,1000")
    
    # Use the proxy format that worked in our tests
    options.add_argument("--proxy-server=146.19.28.161:12323")
    # Note: Chrome proxy auth is problematic, so we'll see what we get
    
    options.add_argument("--user-agent=Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")
    
    driver = webdriver.Chrome(options=options)
    driver.set_page_load_timeout(30)
    
    try:
        facebook_url = "https://www.facebook.com/ads/library/?id=1877813482640272"
        print(f"🌐 Loading: {facebook_url}")
        
        driver.get(facebook_url)
        time.sleep(5)  # Wait for page load
        
        print(f"📄 Page title: {driver.title}")
        print(f"🔗 Current URL: {driver.current_url}")
        print(f"📊 Page source length: {len(driver.page_source)}")
        
        # Take screenshot
        screenshot_path = "/root/.openclaw/workspace/facebook_actual.png"
        driver.save_screenshot(screenshot_path)
        
        # Save page source for debugging
        with open("/root/.openclaw/workspace/facebook_page_source.html", "w", encoding="utf-8") as f:
            f.write(driver.page_source)
        
        print(f"✅ Facebook screenshot saved: {screenshot_path}")
        print("💾 Page source saved for debugging")
        
        # Quick analysis
        page_content = driver.page_source.lower()
        if "temporarily down" in page_content:
            print("❌ Facebook shows 'temporarily down' error")
        elif "blocked" in page_content:
            print("❌ Facebook shows blocked message")
        elif len(page_content) < 1000:
            print("❌ Very short page content - likely error")
        elif "ads library" in page_content:
            print("✅ Looks like we got the ads library page")
        else:
            print("❓ Unknown page content")
        
        return screenshot_path
        
    except Exception as e:
        print(f"❌ Error: {e}")
        return None
    finally:
        driver.quit()

if __name__ == "__main__":
    screenshot_facebook_ad()