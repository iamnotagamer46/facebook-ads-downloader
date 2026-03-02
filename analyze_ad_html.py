#!/usr/bin/env python3
"""
Simple HTML analyzer to get the Facebook ad page content
and find specific element XPaths manually
"""

from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time
import re

def analyze_ad_html(url):
    """Get HTML and analyze for specific elements"""
    
    options = Options()
    options.add_argument("--headless")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--disable-gpu")
    options.add_argument("--window-size=1920x1080")
    
    driver = webdriver.Chrome(options=options)
    
    try:
        print(f"🌐 Loading: {url}")
        driver.get(url)
        WebDriverWait(driver, 20).until(EC.presence_of_element_located((By.TAG_NAME, "body")))
        time.sleep(8)
        
        # Get page HTML
        html = driver.page_source
        
        # Save HTML for analysis
        with open('ad_page_source.html', 'w', encoding='utf-8') as f:
            f.write(html)
        print("📄 HTML saved to: ad_page_source.html")
        
        # Analyze key elements
        print("\\n🔍 **ANALYZING KEY ELEMENTS:**")
        
        # 1. Look for page names in spans
        spans = driver.find_elements(By.TAG_NAME, "span")
        print(f"\\n📊 Found {len(spans)} span elements")
        
        potential_brands = []
        for i, span in enumerate(spans):
            try:
                text = span.text.strip()
                if text and 3 < len(text) < 50:
                    # Skip obvious non-brands
                    if not any(skip in text.lower() for skip in ['sponsored', 'view search', 'learn more', 'shop now']):
                        potential_brands.append((text, i))
            except:
                continue
        
        print(f"🏷️  **Potential brand names:**")
        for text, idx in potential_brands[:10]:
            print(f"   • '{text}' (span {idx})")
        
        # 2. Look for images (logos)
        images = driver.find_elements(By.TAG_NAME, "img")
        print(f"\\n🖼️  **Found {len(images)} images:**")
        
        for i, img in enumerate(images[:10]):
            try:
                src = img.get_attribute('src')
                alt = img.get_attribute('alt') or ""
                width = img.get_attribute('width') or "auto"
                if src and 'scontent' in src:
                    print(f"   • Image {i}: {alt} ({width}px)")
            except:
                continue
        
        # 3. Look for substantial text blocks (ad copy)
        divs = driver.find_elements(By.TAG_NAME, "div")
        print(f"\\n📝 **Text blocks analysis (from {len(divs)} divs):**")
        
        text_blocks = []
        for div in divs:
            try:
                text = div.text.strip()
                if text and 20 < len(text) < 500:
                    text_blocks.append(text)
            except:
                continue
        
        for i, text in enumerate(text_blocks[:5]):
            print(f"   • Block {i+1} ({len(text)} chars): {text[:80]}...")
        
        # 4. Look for links (buttons/CTAs)
        links = driver.find_elements(By.TAG_NAME, "a")
        print(f"\\n🔗 **Found {len(links)} links:**")
        
        for i, link in enumerate(links[:10]):
            try:
                text = link.text.strip()
                href = link.get_attribute('href') or ""
                if text or 'facebook.com' not in href:
                    print(f"   • Link {i}: '{text}' -> {href[:60]}")
            except:
                continue
        
        return html
        
    except Exception as e:
        print(f"❌ Error: {e}")
        return None
    finally:
        driver.quit()

if __name__ == "__main__":
    url = "https://www.facebook.com/ads/library/?id=3350254755243210"
    html = analyze_ad_html(url)