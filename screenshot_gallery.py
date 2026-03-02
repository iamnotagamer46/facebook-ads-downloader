#!/usr/bin/env python3
"""
Take a screenshot of the gallery page
"""

from selenium import webdriver
from selenium.webdriver.chrome.options import Options
import time

def screenshot_gallery():
    """Take screenshot of the current gallery"""
    
    print("📸 Taking screenshot of gallery...")
    
    # Setup headless Chrome
    options = Options()
    options.add_argument("--headless")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--disable-gpu")
    options.add_argument("--window-size=1920,1080")
    
    driver = webdriver.Chrome(options=options)
    
    try:
        # Load the gallery
        gallery_url = "http://127.0.0.1:1000/gallery/"
        print(f"🌐 Loading: {gallery_url}")
        
        driver.get(gallery_url)
        time.sleep(3)  # Wait for page to load
        
        print(f"📄 Page title: {driver.title}")
        print(f"🔗 Current URL: {driver.current_url}")
        
        # Take screenshot
        screenshot_path = "/root/.openclaw/workspace/gallery_screenshot.png"
        driver.save_screenshot(screenshot_path)
        
        print(f"✅ Screenshot saved to: {screenshot_path}")
        
        # Also get page source length for debugging
        print(f"📊 Page source length: {len(driver.page_source)}")
        
        return screenshot_path
        
    except Exception as e:
        print(f"❌ Error: {e}")
        return None
        
    finally:
        driver.quit()

if __name__ == "__main__":
    screenshot_path = screenshot_gallery()
    if screenshot_path:
        print(f"\n🎯 Screenshot ready: {screenshot_path}")
    else:
        print("\n❌ Screenshot failed")