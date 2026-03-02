#!/usr/bin/env python3
"""
Complete Browser Verification - Compare scraped data with actual page content
"""

from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time
import os
import sys
import django

# Setup Django for database comparison
sys.path.append('/root/.openclaw/workspace/facebook-ads-downloader-main')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'youtube_ads_downloader.settings')
django.setup()

from downloader.models import FacebookAd, FacebookPage

def verify_browser_vs_database():
    """Complete verification of scraped data vs actual browser content"""
    
    print("🔍 **COMPLETE BROWSER VERIFICATION**")
    print("=" * 70)
    
    # Setup browser
    options = Options()
    options.add_argument("--headless")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--disable-gpu")
    options.add_argument("--window-size=1400x900")
    options.add_argument("--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")
    
    driver = webdriver.Chrome(options=options)
    
    try:
        # Load the Facebook ad page
        url = "https://www.facebook.com/ads/library/?id=3350254755243210"
        print(f"🌐 Loading: {url}")
        driver.get(url)
        WebDriverWait(driver, 20).until(EC.presence_of_element_located((By.TAG_NAME, "body")))
        time.sleep(10)  # Allow full page load
        
        # Take verification screenshot
        screenshot_path = "browser_verification_screenshot.png"
        driver.save_screenshot(screenshot_path)
        print(f"📸 Screenshot saved: {screenshot_path}")
        
        # Get our scraped data from database
        ad_id = "3350254755243210"
        try:
            scraped_ad = FacebookAd.objects.get(ad_id=ad_id)
            print(f"\\n📊 **SCRAPED DATA FROM DATABASE:**")
            print(f"   • Page Name: '{scraped_ad.page.page_name}'")
            print(f"   • Headline: '{scraped_ad.headline}'")
            print(f"   • Description: '{scraped_ad.description}'")
            print(f"   • Ad Text: '{scraped_ad.ad_text}'")
            print(f"   • Button Text: '{scraped_ad.button_text}'")
            print(f"   • Destination: '{scraped_ad.destination_url}'")
            print(f"   • Logo URL: '{scraped_ad.page.page_logo_url}'")
        except FacebookAd.DoesNotExist:
            print("❌ **Ad not found in database!**")
            return False
        
        # Now extract what's ACTUALLY visible on the page
        print(f"\\n🔍 **ACTUAL BROWSER CONTENT:**")
        
        # 1. Find ALL text content
        all_text_elements = []
        body = driver.find_element(By.TAG_NAME, "body")
        all_text = body.text
        
        # Save full page text
        with open('full_page_text.txt', 'w', encoding='utf-8') as f:
            f.write(all_text)
        print(f"💾 Full page text saved to: full_page_text.txt")
        
        # 2. Find specific elements with their XPaths
        print(f"\\n🎯 **ELEMENT-BY-ELEMENT ANALYSIS:**")
        
        # Find page/advertiser name
        print(f"\\n🏷️ **PAGE/ADVERTISER NAME SEARCH:**")
        potential_names = []
        
        # Look in spans
        spans = driver.find_elements(By.TAG_NAME, "span")
        for i, span in enumerate(spans):
            try:
                text = span.text.strip()
                if text and 2 < len(text) < 100:
                    # Skip obvious non-names
                    skip_terms = ['sponsored', 'view search', 'learn more', 'shop now', 'facebook', 'ad library', 'see fewer', 'report ad']
                    if not any(skip in text.lower() for skip in skip_terms):
                        # Get XPath
                        xpath = get_xpath(driver, span)
                        potential_names.append({
                            'text': text,
                            'xpath': xpath,
                            'index': i
                        })
                        print(f"   📍 Span {i}: '{text}'")
                        print(f"      XPath: {xpath}")
            except:
                continue
        
        # Look in links
        links = driver.find_elements(By.TAG_NAME, "a")
        for i, link in enumerate(links):
            try:
                text = link.text.strip()
                href = link.get_attribute('href') or ""
                if text and 2 < len(text) < 100 and 'facebook.com' not in href:
                    xpath = get_xpath(driver, link)
                    potential_names.append({
                        'text': text,
                        'xpath': xpath,
                        'type': 'link',
                        'href': href
                    })
                    print(f"   📍 Link: '{text}' -> {href[:50]}")
                    print(f"      XPath: {xpath}")
            except:
                continue
        
        # 3. Find ad copy/text content
        print(f"\\n📝 **AD COPY/TEXT SEARCH:**")
        
        # Look for substantial text blocks
        text_blocks = []
        divs = driver.find_elements(By.TAG_NAME, "div")
        for div in divs:
            try:
                text = div.text.strip()
                if text and 20 < len(text) < 1000:
                    # Look for ad-like content
                    ad_indicators = ['%', 'free', 'save', 'offer', 'limited', 'now', 'get', 'buy', 'shop', 'learn']
                    if any(indicator in text.lower() for indicator in ad_indicators):
                        xpath = get_xpath(driver, div)
                        text_blocks.append({
                            'text': text[:200] + "..." if len(text) > 200 else text,
                            'xpath': xpath,
                            'full_length': len(text)
                        })
                        print(f"   📍 Text block ({len(text)} chars): {text[:100]}...")
                        print(f"      XPath: {xpath}")
            except:
                continue
        
        # 4. Find all images (logos, media)
        print(f"\\n🖼️ **IMAGES/MEDIA SEARCH:**")
        
        images = driver.find_elements(By.TAG_NAME, "img")
        for i, img in enumerate(images):
            try:
                src = img.get_attribute('src')
                alt = img.get_attribute('alt') or ""
                width = img.get_attribute('width') or "auto"
                height = img.get_attribute('height') or "auto"
                
                if src:
                    xpath = get_xpath(driver, img)
                    print(f"   📍 Image {i}: {alt} ({width}x{height})")
                    print(f"      Src: {src[:80]}...")
                    print(f"      XPath: {xpath}")
            except:
                continue
        
        # 5. Find videos
        videos = driver.find_elements(By.TAG_NAME, "video")
        if videos:
            print(f"\\n🎥 **VIDEOS FOUND: {len(videos)}**")
            for i, video in enumerate(videos):
                try:
                    src = video.get_attribute('src')
                    xpath = get_xpath(driver, video)
                    print(f"   📍 Video {i}: {src[:80] if src else 'No src'}")
                    print(f"      XPath: {xpath}")
                except:
                    continue
        
        # 6. Check for missing data
        print(f"\\n❓ **DATA COMPARISON:**")
        
        # Compare page name
        scraped_name = scraped_ad.page.page_name
        browser_names = [item['text'] for item in potential_names]
        print(f"   📊 Scraped page name: '{scraped_name}'")
        print(f"   📊 Browser potential names: {browser_names[:5]}")
        
        if scraped_name == "AVZ Benefits":
            print(f"   ✅ Page name looks reasonable")
        else:
            print(f"   ⚠️ Page name might need improvement")
        
        # Check for ad copy
        if not scraped_ad.ad_text:
            print(f"   ❌ Missing ad copy - found {len(text_blocks)} potential text blocks")
        else:
            print(f"   ✅ Ad copy present")
        
        # 7. Generate recommendations
        print(f"\\n🎯 **RECOMMENDATIONS:**")
        
        if len(potential_names) > 0:
            print(f"   💡 Try these XPaths for page name:")
            for i, name in enumerate(potential_names[:3]):
                print(f"      {i+1}. {name['xpath']} -> '{name['text']}'")
        
        if len(text_blocks) > 0:
            print(f"   💡 Try these XPaths for ad copy:")
            for i, block in enumerate(text_blocks[:3]):
                print(f"      {i+1}. {block['xpath']} -> {block['full_length']} chars")
        
        # 8. Save HTML for manual inspection
        html = driver.page_source
        with open('verification_page_source.html', 'w', encoding='utf-8') as f:
            f.write(html)
        print(f"\\n💾 **HTML saved to: verification_page_source.html**")
        
        return True
        
    except Exception as e:
        print(f"❌ **Verification failed: {e}**")
        import traceback
        traceback.print_exc()
        return False
    finally:
        driver.quit()

def get_xpath(driver, element):
    """Generate XPath for element"""
    try:
        return driver.execute_script("""
            function getXPath(element) {
                if (element.id !== '') {
                    return '//*[@id="' + element.id + '"]';
                }
                if (element === document.body) {
                    return '/html/body';
                }
                
                var ix = 0;
                var siblings = element.parentNode.childNodes;
                for (var i = 0; i < siblings.length; i++) {
                    var sibling = siblings[i];
                    if (sibling === element) {
                        return getXPath(element.parentNode) + '/' + element.tagName.toLowerCase() + '[' + (ix + 1) + ']';
                    }
                    if (sibling.nodeType === 1 && sibling.tagName === element.tagName) {
                        ix++;
                    }
                }
            }
            return getXPath(arguments[0]);
        """, element)
    except:
        return "Unable to generate XPath"

if __name__ == "__main__":
    verify_browser_vs_database()