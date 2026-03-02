#!/usr/bin/env python3
"""
Comprehensive Facebook Ad Page Inspection
Get correct XPaths for all elements by examining the actual page
"""

from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time
import re
from urllib.parse import urlparse, parse_qs

class FacebookAdInspector:
    def __init__(self):
        self.setup_driver()
    
    def setup_driver(self):
        """Setup Chrome with debugging options"""
        options = Options()
        options.add_argument("--headless")
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")
        options.add_argument("--disable-gpu")
        options.add_argument("--window-size=1920x1080")
        options.add_argument("--log-level=3")
        options.add_argument("--disable-extensions")
        options.add_argument("--disable-plugins")
        options.add_argument("--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")
        options.add_experimental_option('excludeSwitches', ['enable-automation'])
        options.add_experimental_option('useAutomationExtension', False)
        
        self.driver = webdriver.Chrome(options=options)
        self.driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
    
    def inspect_ad_page(self, url):
        """Comprehensive inspection of Facebook ad page"""
        
        print("🔍 **COMPREHENSIVE FACEBOOK AD INSPECTION**")
        print("=" * 70)
        
        try:
            self.driver.get(url)
            WebDriverWait(self.driver, 15).until(EC.presence_of_element_located((By.TAG_NAME, "body")))
            time.sleep(10)  # Allow full page load
            
            # Extract ad ID
            parsed_url = urlparse(url)
            ad_id = parse_qs(parsed_url.query).get('id', [None])[0]
            print(f"📋 **Ad ID:** {ad_id}")
            
            # Take screenshot for reference
            screenshot_path = f"ad_inspection_{ad_id}.png"
            self.driver.save_screenshot(screenshot_path)
            print(f"📸 **Screenshot saved:** {screenshot_path}")
            
            # 1. Find ALL potential page name elements
            print("\\n🏷️ **PAGE NAME DETECTION:**")
            page_name_elements = self.find_page_name_elements()
            
            # 2. Find ALL potential logo elements  
            print("\\n🖼️ **PAGE LOGO DETECTION:**")
            logo_elements = self.find_logo_elements()
            
            # 3. Find ALL potential ad copy elements
            print("\\n📝 **AD COPY DETECTION:**")
            ad_copy_elements = self.find_ad_copy_elements()
            
            # 4. Find ALL potential headline elements
            print("\\n🎯 **HEADLINE DETECTION:**")
            headline_elements = self.find_headline_elements()
            
            # 5. Find ALL potential description elements
            print("\\n📄 **DESCRIPTION DETECTION:**")
            description_elements = self.find_description_elements()
            
            # 6. Find ALL potential button/CTA elements
            print("\\n🔗 **BUTTON/CTA DETECTION:**")
            button_elements = self.find_button_elements()
            
            # 7. Generate working XPaths
            print("\\n✅ **RECOMMENDED XPATH SELECTORS:**")
            self.generate_xpath_recommendations(
                page_name_elements, logo_elements, ad_copy_elements,
                headline_elements, description_elements, button_elements
            )
            
            return True
            
        except Exception as e:
            print(f"\\n❌ **INSPECTION FAILED:** {e}")
            return False
    
    def find_page_name_elements(self):
        """Find all potential page name elements"""
        elements = []
        
        # Strategy 1: Look for spans with text content
        spans = self.driver.find_elements(By.TAG_NAME, "span")
        for i, span in enumerate(spans[:50]):  # Limit to first 50
            try:
                text = span.text.strip()
                if text and len(text) < 50 and len(text) > 2:
                    # Skip common non-brand text
                    skip_words = ['Sponsored', 'View search', 'Learn more', 'Shop now', 'Facebook', 'Ad']
                    if not any(skip in text for skip in skip_words):
                        xpath = self.get_xpath_from_element(span)
                        elements.append({
                            'text': text,
                            'xpath': xpath,
                            'classes': span.get_attribute('class'),
                            'index': i
                        })
                        print(f"   📍 Potential brand: '{text}' - {xpath}")
            except:
                continue
        
        return elements
    
    def find_logo_elements(self):
        """Find all potential logo elements"""
        elements = []
        
        # Strategy 1: Look for profile images
        images = self.driver.find_elements(By.TAG_NAME, "img")
        for i, img in enumerate(images):
            try:
                src = img.get_attribute('src')
                alt = img.get_attribute('alt') or ""
                width = img.get_attribute('width') or ""
                
                if src and 'scontent' in src:  # Facebook CDN
                    # Check if it looks like a profile/logo
                    if any(keyword in alt.lower() for keyword in ['profile', 'logo']) or width in ['32', '40', '48', '50']:
                        xpath = self.get_xpath_from_element(img)
                        elements.append({
                            'src': src[:100] + "..." if len(src) > 100 else src,
                            'alt': alt,
                            'width': width,
                            'xpath': xpath
                        })
                        print(f"   📍 Potential logo: {alt} ({width}px) - {xpath}")
            except:
                continue
        
        return elements
    
    def find_ad_copy_elements(self):
        """Find all potential ad copy elements"""
        elements = []
        
        # Strategy 1: Look for divs with substantial text
        divs = self.driver.find_elements(By.TAG_NAME, "div")
        for div in divs:
            try:
                text = div.text.strip()
                if text and 20 < len(text) < 1000:
                    # Look for ad-like content
                    if any(indicator in text for indicator in ['⭐', '"', 'Free shipping', 'delivery', '%']):
                        xpath = self.get_xpath_from_element(div)
                        elements.append({
                            'text': text[:150] + "..." if len(text) > 150 else text,
                            'xpath': xpath,
                            'length': len(text)
                        })
                        print(f"   📍 Potential ad copy ({len(text)} chars): {text[:50]}... - {xpath}")
            except:
                continue
        
        return elements
    
    def find_headline_elements(self):
        """Find all potential headline elements"""
        elements = []
        
        # Strategy 1: Look for short, prominent text
        all_elements = self.driver.find_elements(By.XPATH, "//*[text()]")
        for element in all_elements:
            try:
                text = element.text.strip()
                if text and 5 < len(text) < 100:
                    # Skip non-headline text
                    if text != "Sponsored" and not text.startswith('View search'):
                        # Check if it looks like a headline (short, not in a long paragraph)
                        parent_text = element.find_element(By.XPATH, "..").text.strip()
                        if len(parent_text) - len(text) < 50:  # Not buried in long text
                            xpath = self.get_xpath_from_element(element)
                            elements.append({
                                'text': text,
                                'xpath': xpath,
                                'tag': element.tag_name
                            })
                            print(f"   📍 Potential headline: '{text}' - {xpath}")
            except:
                continue
        
        return elements
    
    def find_description_elements(self):
        """Find all potential description elements"""
        elements = []
        
        # Look for medium-length descriptive text
        text_elements = self.driver.find_elements(By.XPATH, "//*[text()]")
        for element in text_elements:
            try:
                text = element.text.strip()
                if text and 10 < len(text) < 300:
                    # Look for description indicators
                    if any(keyword in text.lower() for keyword in ['free', 'shipping', 'delivery', 'product', 'quality', 'customer']):
                        xpath = self.get_xpath_from_element(element)
                        elements.append({
                            'text': text,
                            'xpath': xpath,
                            'length': len(text)
                        })
                        print(f"   📍 Potential description: '{text[:50]}...' - {xpath}")
            except:
                continue
        
        return elements
    
    def find_button_elements(self):
        """Find all potential button/CTA elements"""
        elements = []
        
        # Strategy 1: Look for links and buttons
        buttons = self.driver.find_elements(By.TAG_NAME, "a") + self.driver.find_elements(By.TAG_NAME, "button")
        for button in buttons:
            try:
                text = button.text.strip()
                href = button.get_attribute('href') or ""
                
                if text or href:
                    xpath = self.get_xpath_from_element(button)
                    elements.append({
                        'text': text,
                        'href': href[:100] + "..." if len(href) > 100 else href,
                        'xpath': xpath,
                        'tag': button.tag_name
                    })
                    if text:
                        print(f"   📍 Potential button: '{text}' -> {href[:50]} - {xpath}")
            except:
                continue
        
        return elements
    
    def get_xpath_from_element(self, element):
        """Generate XPath for an element"""
        try:
            return self.driver.execute_script("""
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
    
    def generate_xpath_recommendations(self, page_names, logos, ad_copies, headlines, descriptions, buttons):
        """Generate recommended XPath selectors based on findings"""
        
        print("\\n🎯 **BEST XPATH SELECTORS FOR SCRAPER:**")
        print("=" * 50)
        
        # Page name recommendations
        if page_names:
            print("📝 **PAGE NAME XPaths:**")
            for i, element in enumerate(page_names[:3]):
                print(f"   {i+1}. \"{element['xpath']}\"  # Text: {element['text']}")
        
        # Logo recommendations
        if logos:
            print("\\n📝 **PAGE LOGO XPaths:**")
            for i, element in enumerate(logos[:3]):
                print(f"   {i+1}. \"{element['xpath']}\"  # Alt: {element['alt']}")
        
        # Ad copy recommendations
        if ad_copies:
            print("\\n📝 **AD COPY XPaths:**")
            for i, element in enumerate(ad_copies[:3]):
                print(f"   {i+1}. \"{element['xpath']}\"  # Length: {element['length']} chars")
        
        # Headline recommendations
        if headlines:
            print("\\n📝 **HEADLINE XPaths:**")
            for i, element in enumerate(headlines[:3]):
                print(f"   {i+1}. \"{element['xpath']}\"  # Text: {element['text']}")
        
        # Description recommendations
        if descriptions:
            print("\\n📝 **DESCRIPTION XPaths:**")
            for i, element in enumerate(descriptions[:3]):
                print(f"   {i+1}. \"{element['xpath']}\"  # Length: {element['length']} chars")
        
        # Button recommendations
        if buttons:
            print("\\n📝 **BUTTON/CTA XPaths:**")
            for i, element in enumerate([b for b in buttons if b['text']])[:3]:
                print(f"   {i+1}. \"{element['xpath']}\"  # Text: {element['text']}")
    
    def cleanup(self):
        """Cleanup driver"""
        if hasattr(self, 'driver'):
            self.driver.quit()

if __name__ == "__main__":
    inspector = FacebookAdInspector()
    try:
        result = inspector.inspect_ad_page('https://www.facebook.com/ads/library/?id=3350254755243210')
        print(f"\\nInspection completed: {'Success' if result else 'Failed'}")
    finally:
        inspector.cleanup()