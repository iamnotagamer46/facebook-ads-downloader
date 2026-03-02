#!/usr/bin/env python3
"""
Accurate Ad Scraper - Using the same logic as the original downloader
"""

import os
import sys
import django
import time
import re
import requests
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
from urllib.parse import urlparse, parse_qs

class AccurateAdScraper:
    def __init__(self):
        self.setup_driver()
    
    def setup_driver(self):
        """Setup Chrome with same options as original downloader"""
        options = Options()
        options.add_argument("--headless")
        options.add_argument("--disable-gpu")
        options.add_argument("--no-sandbox")
        options.add_argument("--window-size=1920x1080")
        options.add_argument("--log-level=3")
        options.add_argument("--disable-dev-shm-usage")
        
        self.driver = webdriver.Chrome(options=options)
    
    def extract_accurate_ad_data(self, url):
        """Extract ad data using the same selectors as the original downloader"""
        
        print(f"🔍 **Analyzing with Original Downloader Logic:** {url}")
        
        try:
            self.driver.get(url)
            
            # Wait for video to load (same as original)
            WebDriverWait(self.driver, 15).until(EC.presence_of_element_located((By.TAG_NAME, "video")))
            page_source = self.driver.page_source
            
            # Extract ad ID from URL
            parsed_url = urlparse(url)
            ad_id = parse_qs(parsed_url.query).get('id', [None])[0]
            print(f"📋 **Ad ID:** {ad_id}")
            
            # 1. Ad Text Extraction (EXACT selectors from original)
            ad_text = "Ad Text (Post Message) not found."
            ad_text_selectors = [
                (By.XPATH, "/html/body/div[5]/div[1]/div[1]/div/div/div/div/div[2]/div[1]/div[2]/div[2]/div/div/div/div/div[3]/div/div/div/div/div[2]/div[1]/span/div[1]"),
                (By.XPATH, "//div[@data-ad-preview='message']"), 
                (By.XPATH, "//div[contains(@data-testid, 'post_message')]")
            ]
            for by, selector in ad_text_selectors:
                try:
                    ad_text = WebDriverWait(self.driver, 5).until(EC.presence_of_element_located((by, selector))).text
                    print(f"✅ **Ad Text Found:** {ad_text[:100]}...")
                    break
                except Exception:
                    pass
            
            # 2. Description Extraction (EXACT selectors from original)
            description_text = "Description (Headline/Link) not found."
            description_selectors = [
                (By.XPATH, "/html/body/div[4]/div[1]/div[1]/div/div/div/div/div[2]/div[1]/div[2]/div[2]/div/div/div/div/div[3]/div/div/div/div/div[2]/div[3]/a/div/div[1]/div[2]/div/div"),
                (By.CSS_SELECTOR, "div.xw7yly9:nth-child(1) > div:nth-child(1) > div:nth-child(4) > div:nth-child(1) > div:nth-child(1) > div:nth-child(1) > div:nth-child(1) > div:nth-child(2) > div:nth-child(3) > a:nth-child(1) > div:nth-child(1) > div:nth-child(1) > div:nth-child(2) > div:nth-child(1) > div:nth-child(1)")
            ]
            for by, selector in description_selectors:
                try:
                    description_text = WebDriverWait(self.driver, 5).until(EC.presence_of_element_located((by, selector))).text
                    print(f"✅ **Description Found:** {description_text}")
                    break
                except Exception:
                    pass
            
            # 3. Button URL Extraction (EXACT selectors from original)
            button_url = "Video Button URL (Call to Action) not found."
            button_url_selectors = [
                (By.XPATH, "/html/body/div[5]/div[1]/div[1]/div/div/div/div/div[2]/div[1]/div[2]/div[2]/div/div/div/div/div[3]/div/div/div/div/div[2]/div[3]/a")
            ]
            for by, selector in button_url_selectors:
                try:
                    button_element = WebDriverWait(self.driver, 5).until(EC.presence_of_element_located((by, selector)))
                    url = button_element.get_attribute('href')
                    if url:
                        button_url = url
                        print(f"✅ **Button URL Found:** {button_url[:100]}...")
                        break
                except Exception:
                    pass
            
            # 4. Extract HD Video URL (same logic as original)
            video_src_url = None
            hd_patterns = [r'"video_hd_url"\\s*:\\s*"([^"]+)"', r'"hd_src"\\s*:\\s*"([^"]+)"']
            for pattern in hd_patterns:
                match = re.search(pattern, page_source)
                if match:
                    video_src_url = match.group(1).replace("\\\/", "/")
                    print(f"✅ **HD Video URL Found in page source**")
                    break
            
            if not video_src_url:
                try:
                    video_element = self.driver.find_element(By.TAG_NAME, "video")
                    video_src_url = video_element.get_attribute('src')
                    if video_src_url:
                        print(f"✅ **Video URL Found in video element**")
                except:
                    pass
            
            # Extract brand name from ad text or description
            brand_name = self.extract_brand_from_content(ad_text, description_text, button_url)
            
            return {
                'ad_id': ad_id,
                'ad_text': ad_text if ad_text != "Ad Text (Post Message) not found." else None,
                'headline': description_text if description_text != "Description (Headline/Link) not found." else None,
                'button_url': button_url if button_url != "Video Button URL (Call to Action) not found." else None,
                'video_url': video_src_url,
                'brand_name': brand_name,
                'page_source_sample': page_source[:1000]  # For debugging
            }
            
        except Exception as e:
            print(f"❌ **Error during extraction:** {e}")
            return None
    
    def extract_brand_from_content(self, ad_text, description, button_url):
        """Extract brand name from content using heuristics"""
        
        # Try to extract from destination URL
        if button_url and "http" in button_url:
            try:
                # Look for domain in Facebook redirect URL
                if "l.facebook.com" in button_url:
                    # Extract the actual URL from Facebook redirect
                    import urllib.parse
                    decoded = urllib.parse.unquote(button_url)
                    domain_match = re.search(r'https?://([^/?]+)', decoded)
                    if domain_match:
                        domain = domain_match.group(1).replace('www.', '')
                        brand = domain.split('.')[0].title()
                        return brand
            except:
                pass
        
        # Try to extract from ad text (look for capitalized words)
        if ad_text and ad_text != "Ad Text (Post Message) not found.":
            # Look for brand mentions in text
            words = ad_text.split()
            for word in words:
                if word.istitle() and len(word) > 3 and word.isalpha():
                    # Could be a brand name
                    if word not in ['See', 'Shop', 'Get', 'Buy', 'Your', 'The', 'And', 'With']:
                        return word
        
        return "Unknown Brand"
    
    def save_accurate_data(self, extracted_data):
        """Save the accurately extracted data to database"""
        try:
            ad_id = extracted_data['ad_id']
            
            # Find existing ad or create new one
            ad = FacebookAd.objects.filter(ad_id=ad_id).first()
            if not ad:
                print(f"❌ Ad with ID {ad_id} not found in database")
                return False
            
            # Update with accurate data
            if extracted_data.get('ad_text'):
                ad.ad_text = extracted_data['ad_text']
                print(f"✅ **Updated Ad Copy:** {len(extracted_data['ad_text'])} characters")
            
            if extracted_data.get('headline'):
                ad.headline = extracted_data['headline']
                print(f"✅ **Updated Headline:** {extracted_data['headline']}")
            
            if extracted_data.get('button_url'):
                ad.destination_url = extracted_data['button_url']
                print(f"✅ **Updated Destination URL**")
            
            # Update/create page with accurate brand name
            if extracted_data.get('brand_name') and extracted_data['brand_name'] != 'Unknown Brand':
                page, created = FacebookPage.objects.get_or_create(
                    page_name=extracted_data['brand_name'],
                    defaults={'is_verified': False}
                )
                ad.page = page
                if created:
                    print(f"✅ **Created New Brand:** {extracted_data['brand_name']}")
                else:
                    print(f"✅ **Updated Brand:** {extracted_data['brand_name']}")
            
            # Increase quality score significantly since we have accurate data
            ad.quality_score = min(ad.quality_score + 25, 100)
            
            ad.save()
            print(f"🎉 **Database Updated! New Quality Score: {ad.quality_score}/100**")
            return True
            
        except Exception as e:
            print(f"❌ Error updating database: {e}")
            return False
    
    def close(self):
        if hasattr(self, 'driver'):
            self.driver.quit()

def improve_ad_with_accurate_scraper(ad_id):
    """Improve existing ad using accurate scraper logic"""
    print(f"🔄 **Improving Ad with Accurate Scraper - ID: {ad_id}**")
    print("=" * 70)
    
    try:
        # Get the ad URL
        ad = FacebookAd.objects.filter(ad_id=ad_id).first()
        if not ad:
            print(f"❌ Ad with ID {ad_id} not found")
            return
        
        scraper = AccurateAdScraper()
        
        try:
            # Re-extract with accurate methods
            extracted_data = scraper.extract_accurate_ad_data(ad.ad_url)
            
            if extracted_data:
                # Update database
                success = scraper.save_accurate_data(extracted_data)
                if success:
                    print(f"\\n🎯 **Accurate Extraction Complete!**")
                    print(f"**Gallery:** http://192.168.1.105:8000/gallery/")
                    
                    # Show comparison
                    print(f"\\n📊 **Data Comparison:**")
                    print(f"**Ad Copy:** {'✅ Extracted' if extracted_data.get('ad_text') else '❌ Not found'}")
                    print(f"**Brand:** {extracted_data.get('brand_name', 'Unknown')}")
                    print(f"**Headline:** {'✅ Found' if extracted_data.get('headline') else '❌ Not found'}")
                    print(f"**Destination:** {'✅ Found' if extracted_data.get('button_url') else '❌ Not found'}")
            else:
                print("❌ Could not extract data with accurate scraper")
                
        finally:
            scraper.close()
            
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python accurate_ad_scraper.py <facebook_ad_id>")
        sys.exit(1)
    
    ad_id = sys.argv[1]
    improve_ad_with_accurate_scraper(ad_id)