#!/usr/bin/env python3
"""
Test browser console for errors on port 9000
"""

from selenium import webdriver
from selenium.webdriver.chrome.options import Options
import time
import json

def test_gallery_console():
    # Setup Chrome options
    chrome_options = Options()
    chrome_options.add_argument('--headless')
    chrome_options.add_argument('--no-sandbox')
    chrome_options.add_argument('--disable-dev-shm-usage')
    chrome_options.add_argument('--disable-gpu')
    chrome_options.add_argument('--window-size=1200,800')
    
    driver = webdriver.Chrome(options=chrome_options)
    
    try:
        print("🌐 Testing gallery on http://localhost:9000/gallery/")
        driver.get("http://localhost:9000/gallery/")
        
        # Wait for page to load
        time.sleep(3)
        
        # Get page title
        print(f"📄 Page title: {driver.title}")
        
        # Check for JavaScript errors in console
        logs = driver.get_log('browser')
        if logs:
            print("⚠️  Browser console errors found:")
            for log in logs:
                print(f"   {log['level']}: {log['message']}")
        else:
            print("✅ No browser console errors found")
        
        # Check if page loaded properly
        body_text = driver.find_element("tag name", "body").text
        if "Scale Labs Swipe File" in body_text or "Flo Mattress" in body_text:
            print("✅ Gallery content loaded successfully")
        else:
            print("⚠️  Gallery content may not have loaded properly")
        
        # Take screenshot
        driver.save_screenshot("/root/.openclaw/workspace/facebook-ads-downloader-main/port_9000_test.png")
        print("📸 Screenshot saved: port_9000_test.png")
        
        return True
        
    except Exception as e:
        print(f"❌ Error testing gallery: {e}")
        return False
        
    finally:
        driver.quit()

if __name__ == "__main__":
    test_gallery_console()