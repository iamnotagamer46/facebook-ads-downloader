#!/usr/bin/env python3
"""
Test Selenium without proxy to confirm it's working
"""

import time
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By

def test_selenium_no_proxy():
    """Test Selenium without proxy"""
    
    chrome_options = Options()
    chrome_options.add_argument("--headless")
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    chrome_options.add_argument("--disable-gpu")
    chrome_options.add_argument("--window-size=1920,1080")
    
    driver = None
    try:
        print("🚀 Starting Chrome without proxy...")
        driver = webdriver.Chrome(options=chrome_options)
        
        # Test 1: Check IP
        print("📍 Testing IP without proxy...")
        driver.get("http://httpbin.org/ip")
        time.sleep(2)
        
        ip_text = driver.find_element(By.TAG_NAME, "body").text
        print(f"✅ Our IP: {ip_text}")
        
        # Test 2: Try Facebook
        print("🔍 Testing Facebook access without proxy...")
        driver.get("https://www.facebook.com")
        time.sleep(3)
        
        title = driver.title
        print(f"📄 Page title: '{title}'")
        print(f"📏 Page content length: {len(driver.page_source)}")
        
        # Save screenshot
        driver.save_screenshot("/tmp/facebook_no_proxy.png")
        print("📸 Screenshot saved: /tmp/facebook_no_proxy.png")
        
        # Test 3: Facebook Ad Library
        print("📚 Testing Facebook Ad Library...")
        driver.get("https://www.facebook.com/ads/library/")
        time.sleep(3)
        
        ad_lib_title = driver.title
        print(f"📄 Ad Library title: '{ad_lib_title}'")
        print(f"📏 Ad Library content length: {len(driver.page_source)}")
        
        driver.save_screenshot("/tmp/ad_library_no_proxy.png")
        print("📸 Ad Library screenshot: /tmp/ad_library_no_proxy.png")
        
        # Check for search elements
        try:
            search_elements = driver.find_elements(By.CSS_SELECTOR, "input")
            print(f"🔍 Found {len(search_elements)} input elements")
            
            for i, elem in enumerate(search_elements[:3]):
                placeholder = elem.get_attribute("placeholder") or ""
                print(f"  Input {i+1}: {placeholder}")
                
        except Exception as e:
            print(f"❌ Error finding search elements: {e}")
        
        return True
        
    except Exception as e:
        print(f"❌ Error: {e}")
        return False
        
    finally:
        if driver:
            driver.quit()
            print("🔐 Browser closed")

if __name__ == "__main__":
    test_selenium_no_proxy()