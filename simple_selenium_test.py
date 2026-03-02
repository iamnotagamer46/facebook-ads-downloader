#!/usr/bin/env python3
"""
Simple Selenium test with proxy - headless mode
"""

import time
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By

def test_selenium_with_proxy():
    """Test Selenium with proxy in headless mode"""
    
    # Your proxy details
    proxy_host = "63.125.92.96"
    proxy_port = "50100" 
    proxy_user = "brahimakosovo"
    proxy_pass = "RRhIcHhHyk"
    
    chrome_options = Options()
    chrome_options.add_argument("--headless")
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    chrome_options.add_argument("--disable-gpu")
    chrome_options.add_argument("--window-size=1920,1080")
    
    # Set proxy
    chrome_options.add_argument(f"--proxy-server=http://{proxy_host}:{proxy_port}")
    
    # Disable images for speed
    prefs = {"profile.managed_default_content_settings.images": 2}
    chrome_options.add_experimental_option("prefs", prefs)
    
    driver = None
    try:
        print("🚀 Starting Chrome in headless mode...")
        driver = webdriver.Chrome(options=chrome_options)
        
        # Test 1: Check IP
        print("📍 Testing IP through proxy...")
        driver.get("http://httpbin.org/ip")
        time.sleep(2)
        
        ip_text = driver.find_element(By.TAG_NAME, "body").text
        print(f"✅ Response: {ip_text}")
        
        # Test 2: Try Facebook (simple)
        print("🔍 Testing Facebook access...")
        driver.get("https://www.facebook.com")
        time.sleep(5)
        
        title = driver.title
        print(f"📄 Page title: {title}")
        
        # Take screenshot
        driver.save_screenshot("/tmp/facebook_selenium_test.png")
        print("📸 Screenshot saved: /tmp/facebook_selenium_test.png")
        
        # Check page source for clues
        if len(driver.page_source) > 1000:
            print(f"✅ Got substantial page content ({len(driver.page_source)} chars)")
        else:
            print(f"⚠️ Limited content received ({len(driver.page_source)} chars)")
        
        # Test 3: Try Facebook Ad Library
        print("📚 Testing Facebook Ad Library...")
        driver.get("https://www.facebook.com/ads/library/")
        time.sleep(5)
        
        ad_lib_title = driver.title
        print(f"📄 Ad Library title: {ad_lib_title}")
        
        driver.save_screenshot("/tmp/ad_library_selenium_test.png")
        print("📸 Ad Library screenshot: /tmp/ad_library_selenium_test.png")
        
        return True
        
    except Exception as e:
        print(f"❌ Error: {e}")
        return False
        
    finally:
        if driver:
            driver.quit()
            print("🔐 Browser closed")

if __name__ == "__main__":
    test_selenium_with_proxy()