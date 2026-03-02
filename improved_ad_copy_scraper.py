#!/usr/bin/env python3
"""
Improved Ad Copy Scraper - Focus on capturing actual ad copy text
"""

import os
import sys
import django
import time
from pathlib import Path

# Setup Django environment
sys.path.append('/root/.openclaw/workspace/facebook-ads-downloader-main')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'youtube_ads_downloader.settings')
django.setup()

from downloader.models import FacebookAd, FacebookPage
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from bs4 import BeautifulSoup
import re
from urllib.parse import urlparse, parse_qs

class ImprovedAdCopyScraper:
    def __init__(self):
        self.setup_driver()
    
    def setup_driver(self):
        """Setup Chrome with enhanced options for Facebook"""
        options = Options()
        options.add_argument('--no-sandbox')
        options.add_argument('--disable-dev-shm-usage')
        options.add_argument('--disable-gpu')
        options.add_argument('--window-size=1920,1080')
        options.add_argument('--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36')
        options.add_experimental_option('excludeSwitches', ['enable-automation'])
        options.add_experimental_option('useAutomationExtension', False)
        
        self.driver = webdriver.Chrome(options=options)
        self.driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
        
    def extract_ad_copy_and_brand(self, url):
        """Extract ad copy and real brand name using multiple strategies"""
        
        print(f"🔍 **Analyzing Facebook Ad:** {url}")
        
        try:
            self.driver.get(url)
            time.sleep(5)  # Let page load
            
            # Wait for ad content to load
            WebDriverWait(self.driver, 20).until(
                EC.presence_of_element_located((By.TAG_NAME, "body"))
            )
            
            # Get page source for analysis
            html = self.driver.page_source
            soup = BeautifulSoup(html, 'html.parser')
            
            # Extract ad ID from URL
            parsed_url = urlparse(url)
            ad_id = parse_qs(parsed_url.query).get('id', [None])[0]
            
            print(f"📋 **Ad ID:** {ad_id}")
            
            # Strategy 1: Look for ad copy in various selectors
            ad_copy = self.extract_ad_copy_multiple_strategies(soup)
            print(f"📝 **Ad Copy Found:** {'✅ Yes' if ad_copy else '❌ No'}")
            if ad_copy:
                print(f"   **Text Preview:** {ad_copy[:100]}...")
            
            # Strategy 2: Extract real brand name
            brand_name = self.extract_brand_name_multiple_strategies(soup)
            print(f"🏷️ **Brand Name:** {brand_name}")
            
            # Strategy 3: Extract headline
            headline = self.extract_headline(soup)
            print(f"🎯 **Headline:** {headline or 'Not found'}")
            
            # Strategy 4: Extract CTA button and destination
            button_info = self.extract_button_and_destination(soup)
            print(f"🔘 **CTA Button:** {button_info.get('button_text', 'Not found')}")
            print(f"🔗 **Destination:** {button_info.get('destination_url', 'Not found')}")
            
            return {
                'ad_id': ad_id,
                'ad_copy': ad_copy,
                'brand_name': brand_name,
                'headline': headline,
                'button_text': button_info.get('button_text'),
                'destination_url': button_info.get('destination_url'),
                'raw_html': html[:5000]  # Store first 5000 chars for debugging
            }
            
        except Exception as e:
            print(f"❌ **Error extracting data:** {e}")
            return None
    
    def extract_ad_copy_multiple_strategies(self, soup):
        """Try multiple strategies to find the actual ad copy"""
        
        # Strategy 1: Look for common ad copy containers
        selectors = [
            '[data-testid*="ad-text"]',
            '[data-testid*="post-text"]', 
            '[aria-label*="ad copy"]',
            '.userContent',
            '[data-testid="post_message"]',
            '.text_exposed_show',
            '.text_exposed_hide',
            '[role="main"] p',
            '[role="article"] p',
            'div[data-testid] span[dir="auto"]'
        ]
        
        for selector in selectors:
            elements = soup.select(selector)
            for element in elements:
                text = element.get_text(strip=True)
                if text and len(text) > 20 and self.is_likely_ad_copy(text):
                    print(f"   ✅ Found via selector: {selector}")
                    return text
        
        # Strategy 2: Look for spans with meaningful text content
        spans = soup.find_all('span', {'dir': 'auto'})
        for span in spans:
            text = span.get_text(strip=True)
            if text and len(text) > 30 and self.is_likely_ad_copy(text):
                print(f"   ✅ Found in span element")
                return text
        
        # Strategy 3: Look in divs with text content
        divs = soup.find_all('div')
        for div in divs:
            text = div.get_text(strip=True)
            if text and 50 < len(text) < 1000 and self.is_likely_ad_copy(text):
                # Check if this div doesn't contain other major elements
                if not div.find_all(['img', 'video', 'button', 'a']):
                    print(f"   ✅ Found in div element")
                    return text
        
        return None
    
    def is_likely_ad_copy(self, text):
        """Determine if text is likely to be ad copy"""
        # Filter out common non-ad-copy text
        exclusions = [
            'facebook', 'meta', 'ad library', 'transparency', 'cookie',
            'privacy', 'terms', 'help', 'about', 'settings', 'log in',
            'sign up', 'create account', 'see more', 'see less'
        ]
        
        text_lower = text.lower()
        
        # Must not be primarily these excluded terms
        if any(excl in text_lower for excl in exclusions) and len(text) < 100:
            return False
            
        # Must have some marketing indicators
        marketing_indicators = [
            'shop', 'buy', 'get', 'discover', 'learn', 'save', 'free',
            'new', 'best', 'now', 'today', 'limited', 'special', 'offer'
        ]
        
        has_marketing = any(indicator in text_lower for indicator in marketing_indicators)
        
        # Should be substantial content
        is_substantial = 20 < len(text) < 2000
        
        return has_marketing and is_substantial
    
    def extract_brand_name_multiple_strategies(self, soup):
        """Extract real brand name using multiple strategies"""
        
        # Strategy 1: Look for page name in various selectors
        selectors = [
            '[data-testid*="page"]',
            '[aria-label*="page"]',
            'h1', 'h2', 'h3',
            '.profileName',
            '[role="heading"]'
        ]
        
        for selector in selectors:
            elements = soup.select(selector)
            for element in elements:
                text = element.get_text(strip=True)
                if text and text != 'Ad Library' and len(text) < 50:
                    print(f"   ✅ Brand found via: {selector}")
                    return text
        
        # Strategy 2: Look in meta tags
        meta_tags = soup.find_all('meta')
        for tag in meta_tags:
            if tag.get('property') == 'og:title' or tag.get('name') == 'title':
                content = tag.get('content', '')
                if content and 'Ad Library' not in content:
                    print(f"   ✅ Brand found in meta tag")
                    return content.split(' - ')[0]  # Take part before separator
        
        # Strategy 3: Look in strong/bold text that could be brand names
        strong_elements = soup.find_all(['strong', 'b'])
        for element in strong_elements:
            text = element.get_text(strip=True)
            if text and 2 < len(text) < 30 and text.istitle():
                print(f"   ✅ Brand found in strong element")
                return text
        
        return "Unknown Brand"
    
    def extract_headline(self, soup):
        """Extract ad headline"""
        headline_selectors = [
            '[data-testid*="headline"]',
            '.headline',
            '[role="heading"] span',
            'h4', 'h5', 'h6'
        ]
        
        for selector in headline_selectors:
            elements = soup.select(selector)
            for element in elements:
                text = element.get_text(strip=True)
                if text and 10 < len(text) < 200:
                    return text
        return None
    
    def extract_button_and_destination(self, soup):
        """Extract CTA button text and destination URL"""
        button_info = {}
        
        # Look for buttons
        buttons = soup.find_all(['button', 'a'])
        for button in buttons:
            text = button.get_text(strip=True)
            href = button.get('href', '')
            
            # Common CTA button texts
            cta_texts = ['shop now', 'learn more', 'sign up', 'get started', 'buy now', 'download', 'contact us']
            
            if any(cta in text.lower() for cta in cta_texts):
                button_info['button_text'] = text
                if href:
                    button_info['destination_url'] = href
                break
        
        return button_info
    
    def update_database_with_improved_data(self, ad_id, extracted_data):
        """Update the database with improved ad copy and brand data"""
        try:
            ad = FacebookAd.objects.filter(ad_id=ad_id).first()
            if not ad:
                print(f"❌ Ad with ID {ad_id} not found in database")
                return False
            
            # Update ad copy if we found it
            if extracted_data.get('ad_copy'):
                ad.ad_text = extracted_data['ad_copy']
                print(f"✅ Updated ad copy ({len(extracted_data['ad_copy'])} chars)")
            
            # Update headline if we found it
            if extracted_data.get('headline'):
                ad.headline = extracted_data['headline']
                print(f"✅ Updated headline")
            
            # Update/create page with real brand name
            if extracted_data.get('brand_name') and extracted_data['brand_name'] != 'Unknown Brand':
                page, created = FacebookPage.objects.get_or_create(
                    page_name=extracted_data['brand_name'],
                    defaults={'is_verified': False}
                )
                ad.page = page
                print(f"✅ Updated brand name: {extracted_data['brand_name']}")
            
            # Update button and destination if we found them
            if extracted_data.get('button_text'):
                ad.button_text = extracted_data['button_text']
                print(f"✅ Updated CTA button")
            
            if extracted_data.get('destination_url'):
                ad.destination_url = extracted_data['destination_url']
                print(f"✅ Updated destination URL")
            
            # Increase quality score since we have better data
            ad.quality_score = min(ad.quality_score + 15, 100)
            
            ad.save()
            print(f"🎉 **Database updated! New quality score: {ad.quality_score}/100**")
            return True
            
        except Exception as e:
            print(f"❌ Error updating database: {e}")
            return False
    
    def close(self):
        if hasattr(self, 'driver'):
            self.driver.quit()

def improve_existing_ad(ad_id):
    """Improve existing ad with better ad copy extraction"""
    print(f"🔄 **Improving Ad Copy for ID: {ad_id}**")
    print("=" * 60)
    
    # Get the ad URL
    try:
        ad = FacebookAd.objects.filter(ad_id=ad_id).first()
        if not ad:
            print(f"❌ Ad with ID {ad_id} not found")
            return
        
        scraper = ImprovedAdCopyScraper()
        
        try:
            # Re-extract with improved methods
            extracted_data = scraper.extract_ad_copy_and_brand(ad.ad_url)
            
            if extracted_data:
                # Update database
                success = scraper.update_database_with_improved_data(ad_id, extracted_data)
                if success:
                    print(f"\n🎯 **Improvement Complete!**")
                    print(f"**Gallery:** http://192.168.1.105:8000/gallery/")
            else:
                print("❌ Could not extract improved data")
                
        finally:
            scraper.close()
            
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python improved_ad_copy_scraper.py <facebook_ad_id>")
        sys.exit(1)
    
    ad_id = sys.argv[1]
    improve_existing_ad(ad_id)