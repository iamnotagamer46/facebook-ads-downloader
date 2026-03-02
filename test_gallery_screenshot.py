#!/usr/bin/env python3
"""
Take a screenshot of the updated gallery to verify download buttons
"""

from selenium import webdriver
from selenium.webdriver.chrome.options import Options
import time

def take_gallery_screenshot():
    """Take screenshot of the updated gallery"""
    
    # Setup Chrome
    options = Options()
    options.add_argument("--headless")
    options.add_argument("--disable-gpu")
    options.add_argument("--no-sandbox")
    options.add_argument("--window-size=1400x900")
    options.add_argument("--disable-dev-shm-usage")
    
    driver = webdriver.Chrome(options=options)
    
    try:
        # Load gallery
        driver.get("http://localhost:8000/gallery/")
        time.sleep(5)
        
        # Take screenshot
        driver.save_screenshot("/root/.openclaw/workspace/facebook-ads-downloader-main/updated_gallery_screenshot.png")
        print("✅ Screenshot saved: updated_gallery_screenshot.png")
        
        # Get page title
        title = driver.title
        print(f"📄 Page title: {title}")
        
        # Check for download buttons
        download_buttons = driver.find_elements("css selector", ".download-button")
        print(f"📥 Download buttons found: {len(download_buttons)}")
        
        # Check for update notice
        update_notices = driver.find_elements("css selector", ".update-notice")
        print(f"📢 Update notices found: {len(update_notices)}")
        
        return True
        
    except Exception as e:
        print(f"❌ Screenshot failed: {e}")
        return False
    finally:
        driver.quit()

if __name__ == "__main__":
    take_gallery_screenshot()