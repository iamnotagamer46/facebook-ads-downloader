#!/usr/bin/env python3
"""
Manual XPath finder - Get HTML and manually parse for missing elements
"""

from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from bs4 import BeautifulSoup
import time
import re

def get_missing_elements():
    """Get the missing elements by manual inspection"""
    
    options = Options()
    options.add_argument("--headless")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--disable-gpu")
    options.add_argument("--window-size=1920x1080")
    options.add_argument("--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36")
    
    driver = webdriver.Chrome(options=options)
    
    try:
        url = "https://www.facebook.com/ads/library/?id=3350254755243210"
        print(f"🌐 Loading: {url}")
        driver.get(url)
        WebDriverWait(driver, 20).until(EC.presence_of_element_located((By.TAG_NAME, "body")))
        time.sleep(8)
        
        # Manual element finding based on common Facebook ad patterns
        
        # 1. Find page name - look for advertiser name
        print("\\n🏷️ **FINDING PAGE NAME:**")
        
        page_name = None
        
        # Try different selectors for page name
        page_name_selectors = [
            "span[dir='auto']",
            "a[role='link'] span",
            "div[data-pagelet] span",
        ]
        
        for selector in page_name_selectors:
            try:
                elements = driver.find_elements(By.CSS_SELECTOR, selector)
                for element in elements:
                    text = element.text.strip()
                    if text and len(text) < 100 and text not in ['Sponsored', 'Learn more', 'Shop now']:
                        # Check if this looks like a brand name
                        if not any(skip in text.lower() for skip in ['view search', 'facebook', 'ad library']):
                            print(f"   📍 Potential page name: '{text}' via {selector}")
                            if not page_name and len(text) > 2:
                                page_name = text
            except Exception as e:
                print(f"   ❌ Failed {selector}: {e}")
        
        # 2. Find ad copy - look for main ad text
        print("\\n📝 **FINDING AD COPY:**")
        
        ad_copy = None
        
        # Look for divs with substantial text content
        try:
            all_divs = driver.find_elements(By.TAG_NAME, "div")
            for div in all_divs:
                text = div.text.strip()
                if text and 20 < len(text) < 1000:
                    # Look for ad-like indicators
                    if any(indicator in text for indicator in ['%', 'free', 'save', 'offer', 'limited', 'now']):
                        print(f"   📍 Potential ad copy ({len(text)} chars): {text[:100]}...")
                        if not ad_copy:
                            ad_copy = text
        except Exception as e:
            print(f"   ❌ Failed finding ad copy: {e}")
        
        # 3. Find description - look for descriptive text
        print("\\n📄 **FINDING DESCRIPTION:**")
        
        description = None
        
        # Look for medium-length descriptive text
        try:
            text_elements = driver.find_elements(By.XPATH, "//*[text()]")
            for element in text_elements:
                text = element.text.strip()
                if text and 10 < len(text) < 200:
                    # Look for description-like content
                    if any(keyword in text.lower() for keyword in ['insurance', 'life', 'coverage', 'benefits', 'options']):
                        print(f"   📍 Potential description: '{text}'")
                        if not description:
                            description = text
        except Exception as e:
            print(f"   ❌ Failed finding description: {e}")
        
        # 4. Try to get page HTML for manual analysis
        html_content = driver.page_source
        
        # Save HTML for manual inspection
        with open('current_ad_html.html', 'w', encoding='utf-8') as f:
            f.write(html_content)
        print(f"\\n💾 **HTML saved to: current_ad_html.html**")
        
        # 5. Use BeautifulSoup to find text patterns
        print("\\n🔍 **BEAUTIFULSOUP ANALYSIS:**")
        
        soup = BeautifulSoup(html_content, 'html.parser')
        
        # Find all text nodes with useful content
        all_text = []
        for element in soup.find_all(text=True):
            text = element.strip()
            if text and len(text) > 3:
                all_text.append(text)
        
        # Look for patterns in the text
        print("\\n📊 **TEXT PATTERNS FOUND:**")
        
        insurance_texts = [text for text in all_text if 'insurance' in text.lower()]
        print(f"   • Insurance-related texts: {len(insurance_texts)}")
        for text in insurance_texts[:5]:
            print(f"     - {text[:80]}...")
        
        life_texts = [text for text in all_text if 'life' in text.lower() and len(text) > 5]
        print(f"   • Life-related texts: {len(life_texts)}")
        for text in life_texts[:5]:
            print(f"     - {text[:80]}...")
        
        # Summary of findings
        print("\\n✅ **MANUAL EXTRACTION RESULTS:**")
        print(f"   • Page Name: {page_name or 'Not found'}")
        print(f"   • Ad Copy: {ad_copy[:100] + '...' if ad_copy else 'Not found'}")
        print(f"   • Description: {description or 'Not found'}")
        
        return {
            'page_name': page_name,
            'ad_copy': ad_copy, 
            'description': description,
            'html_saved': True
        }
        
    except Exception as e:
        print(f"❌ Error: {e}")
        return None
    finally:
        driver.quit()

if __name__ == "__main__":
    results = get_missing_elements()