#!/usr/bin/env python3
"""
Enhanced Accurate Scraper - Combines the original downloader's accurate extraction
with the enhanced gallery system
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
from downloader.media_downloader import MediaDownloader
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from urllib.parse import urlparse, parse_qs
import hashlib

class EnhancedAccurateScraper:
    def __init__(self):
        self.setup_driver()
        self.downloader = MediaDownloader()
    
    def setup_driver(self):
        """Setup Chrome with optimized options"""
        options = Options()
        options.add_argument("--headless")
        options.add_argument("--disable-gpu")
        options.add_argument("--no-sandbox")
        options.add_argument("--window-size=1920x1080")
        options.add_argument("--log-level=3")
        options.add_argument("--disable-dev-shm-usage")
        options.add_argument("--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")
        options.add_experimental_option('excludeSwitches', ['enable-automation'])
        options.add_experimental_option('useAutomationExtension', False)
        
        self.driver = webdriver.Chrome(options=options)
        self.driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
    
    def scrape_facebook_ad_comprehensive(self, url):
        """Complete Facebook ad scraping using proven accurate methods"""
        
        print(f"🎯 **Enhanced Accurate Scraper - Processing:** {url}")
        print("=" * 70)
        
        try:
            self.driver.get(url)
            
            # Wait for video to load
            WebDriverWait(self.driver, 15).until(EC.presence_of_element_located((By.TAG_NAME, "video")))
            page_source = self.driver.page_source
            
            # Extract ad ID
            parsed_url = urlparse(url)
            ad_id = parse_qs(parsed_url.query).get('id', [None])[0]
            system_id = hashlib.sha256(ad_id.encode()).hexdigest()[:12]
            
            print(f"📋 **Facebook ID:** {ad_id}")
            print(f"🆔 **System ID:** {system_id}")
            
            # 1. ACCURATE Ad Text Extraction (from original downloader)
            print("📝 **Extracting ad copy...**")
            ad_text = None
            ad_text_selectors = [
                (By.XPATH, "/html/body/div[5]/div[1]/div[1]/div/div/div/div/div[2]/div[1]/div[2]/div[2]/div/div/div/div/div[3]/div/div/div/div/div[2]/div[1]/span/div[1]"),
                (By.XPATH, "//div[@data-ad-preview='message']"), 
                (By.XPATH, "//div[contains(@data-testid, 'post_message')]"),
                (By.XPATH, "//span[contains(@data-ad-preview, 'message')]"),
                (By.CSS_SELECTOR, "[data-ad-preview='message']")
            ]
            
            for by, selector in ad_text_selectors:
                try:
                    element = WebDriverWait(self.driver, 5).until(EC.presence_of_element_located((by, selector)))
                    ad_text = element.text.strip()
                    if ad_text and len(ad_text) > 20:
                        print(f"   ✅ **Found via {selector}:** {ad_text[:100]}...")
                        break
                except Exception:
                    continue
            
            # 2. ACCURATE Description/Headline Extraction 
            print("🎯 **Extracting headline...**")
            headline = None
            description_selectors = [
                (By.XPATH, "/html/body/div[4]/div[1]/div[1]/div/div/div/div/div[2]/div[1]/div[2]/div[2]/div/div/div/div/div[3]/div/div/div/div/div[2]/div[3]/a/div/div[1]/div[2]/div/div"),
                (By.CSS_SELECTOR, "div.xw7yly9:nth-child(1) > div:nth-child(1) > div:nth-child(4) > div:nth-child(1) > div:nth-child(1) > div:nth-child(1) > div:nth-child(1) > div:nth-child(2) > div:nth-child(3) > a:nth-child(1) > div:nth-child(1) > div:nth-child(1) > div:nth-child(2) > div:nth-child(1) > div:nth-child(1)"),
                (By.XPATH, "//a[contains(@href, 'http')]//div[contains(@style, 'font')]"),
                (By.XPATH, "//div[contains(@data-testid, 'headline')]")
            ]
            
            for by, selector in description_selectors:
                try:
                    element = WebDriverWait(self.driver, 5).until(EC.presence_of_element_located((by, selector)))
                    headline = element.text.strip()
                    if headline and len(headline) > 5:
                        print(f"   ✅ **Found headline:** {headline}")
                        break
                except Exception:
                    continue
            
            # 3. ACCURATE Button URL Extraction
            print("🔗 **Extracting destination URL...**")
            button_url = None
            button_text = None
            
            button_selectors = [
                (By.XPATH, "/html/body/div[5]/div[1]/div[1]/div/div/div/div/div[2]/div[1]/div[2]/div[2]/div/div/div/div/div[3]/div/div/div/div/div[2]/div[3]/a"),
                (By.CSS_SELECTOR, "a[href*='l.facebook.com']"),
                (By.XPATH, "//a[contains(@href, 'facebook.com/l')]"),
                (By.XPATH, "//a[contains(text(), 'Shop') or contains(text(), 'Learn') or contains(text(), 'Get')]")
            ]
            
            for by, selector in button_selectors:
                try:
                    button_element = WebDriverWait(self.driver, 5).until(EC.presence_of_element_located((by, selector)))
                    button_url = button_element.get_attribute('href')
                    button_text = button_element.text.strip() or "Shop now"
                    if button_url:
                        print(f"   ✅ **Found destination:** {button_url[:100]}...")
                        print(f"   ✅ **Button text:** {button_text}")
                        break
                except Exception:
                    continue
            
            # 4. Extract Brand Name (improved logic)
            brand_name = self.extract_brand_accurately(ad_text, headline, button_url)
            print(f"🏷️ **Brand extracted:** {brand_name}")
            
            # 5. ACCURATE Video URL Extraction
            print("📹 **Extracting video URL...**")
            video_url = None
            
            # Method 1: Search page source for HD video URLs
            hd_patterns = [
                r'"video_hd_url"\\s*:\\s*"([^"]+)"',
                r'"hd_src"\\s*:\\s*"([^"]+)"',
                r'"playable_url_quality_hd":\\s*"([^"]+)"',
                r'"playable_url":\\s*"([^"]+)"'
            ]
            
            for pattern in hd_patterns:
                match = re.search(pattern, page_source)
                if match:
                    video_url = match.group(1).replace("\\\\/", "/").replace("\\", "")
                    print(f"   ✅ **HD video found in page source**")
                    break
            
            # Method 2: Get from video element
            if not video_url:
                try:
                    video_element = self.driver.find_element(By.TAG_NAME, "video")
                    video_url = video_element.get_attribute('src')
                    if video_url:
                        print(f"   ✅ **Video found in video element**")
                except:
                    pass
            
            return {
                'ad_id': ad_id,
                'system_id': system_id,
                'ad_url': url,
                'ad_text': ad_text,
                'headline': headline,
                'button_text': button_text,
                'destination_url': button_url,
                'video_url': video_url,
                'brand_name': brand_name,
                'has_video': bool(video_url),
                'quality_indicators': {
                    'has_ad_copy': bool(ad_text),
                    'has_headline': bool(headline),
                    'has_destination': bool(button_url),
                    'has_video': bool(video_url)
                }
            }
            
        except Exception as e:
            print(f"❌ **Error during extraction:** {e}")
            return None
    
    def extract_brand_accurately(self, ad_text, headline, button_url):
        """Extract brand name using multiple strategies"""
        
        # Strategy 1: Extract from ad text (look for brand mentions)
        if ad_text:
            # Look for common brand patterns
            brand_patterns = [
                r"with ([A-Z][a-z]+['s]*)",  # "with Pilgrim's"
                r"([A-Z][a-z]+['s]*) [Aa]dvanced",  # "Pilgrim's Advanced"
                r"([A-Z][a-z]+['s]*) [Pp]roduct",  # "Brand Product"
                r"([A-Z][a-z]+) [Hh]air [Gg]rowth",  # "Pilgrim Hair Growth"
            ]
            
            for pattern in brand_patterns:
                match = re.search(pattern, ad_text)
                if match:
                    brand = match.group(1).replace("'s", "").strip()
                    if len(brand) > 2 and brand.isalpha():
                        return brand
            
            # Look for capitalized words that could be brands
            words = ad_text.split()
            for word in words:
                if (word.istitle() and len(word) > 3 and word.isalpha() and 
                    word not in ['See', 'Shop', 'Get', 'Buy', 'Your', 'The', 'And', 'With', 'Just', 'Days', 'Hair', 'Growth', 'Serum']):
                    return word
        
        # Strategy 2: Extract from destination URL
        if button_url:
            try:
                decoded = requests.utils.unquote(button_url)
                domain_match = re.search(r'https?://(?:www\\.)?([^./?]+)', decoded)
                if domain_match:
                    domain = domain_match.group(1)
                    # Clean up domain to get brand
                    if 'discover' in domain:
                        brand = domain.replace('discover', '').strip()
                    else:
                        brand = domain.split('.')[0]
                    
                    return brand.title()
            except:
                pass
        
        # Strategy 3: Extract from headline
        if headline:
            words = headline.split()
            for word in words:
                if word.istitle() and len(word) > 3 and word.isalpha():
                    return word
        
        return "Unknown Brand"
    
    def download_media_enhanced(self, ad_data):
        """Download media using enhanced methods"""
        print("📥 **Downloading media assets...**")
        
        media_files = []
        
        # Download video if available
        if ad_data.get('video_url'):
            try:
                response = requests.get(ad_data['video_url'], stream=True, timeout=30)
                if response.status_code == 200:
                    video_filename = f"{ad_data['system_id']}_video.mp4"
                    video_path = f"media/videos/{video_filename}"
                    
                    os.makedirs(os.path.dirname(video_path), exist_ok=True)
                    
                    with open(video_path, 'wb') as f:
                        for chunk in response.iter_content(chunk_size=8192):
                            f.write(chunk)
                    
                    file_size = os.path.getsize(video_path)
                    print(f"   ✅ **Video downloaded:** {video_filename} ({file_size/1024/1024:.1f}MB)")
                    media_files.append(video_path)
                    
            except Exception as e:
                print(f"   ❌ **Video download failed:** {e}")
        
        return media_files
    
    def save_to_database_enhanced(self, ad_data, media_files):
        """Save comprehensive ad data to database"""
        print("💾 **Saving to enhanced database...**")
        
        try:
            # Create or get the page/brand
            brand_name = ad_data.get('brand_name', 'Unknown Brand')
            page, created = FacebookPage.objects.get_or_create(
                page_name=brand_name,
                defaults={
                    'page_id': f"brand_{brand_name.lower().replace(' ', '_')}_{ad_data['ad_id']}",
                    'page_url': ad_data.get('destination_url', ''),
                    'is_verified': False
                }
            )
            
            if created:
                print(f"   ✅ **Created brand:** {brand_name}")
            
            # Create or update the ad
            ad, created = FacebookAd.objects.get_or_create(
                ad_id=ad_data['ad_id'],
                defaults={
                    'ad_url': ad_data['ad_url'],
                    'page': page
                }
            )
            
            # Update all fields with accurate data
            ad.ad_text = ad_data.get('ad_text', '')
            ad.headline = ad_data.get('headline', '')
            ad.button_text = ad_data.get('button_text', '')
            ad.destination_url = ad_data.get('destination_url', '')
            ad.page = page
            
            # Media information
            if media_files:
                video_file = next((f for f in media_files if f.endswith('.mp4')), None)
                if video_file:
                    ad.video_file_path = video_file
                    ad.has_video = True
                    ad.video_file_size = os.path.getsize(video_file)
            
            # Calculate quality score
            quality_score = 40  # Base score
            if ad_data.get('ad_text'): quality_score += 25
            if ad_data.get('headline'): quality_score += 15
            if ad_data.get('destination_url'): quality_score += 15
            if ad_data.get('video_url'): quality_score += 5
            
            ad.quality_score = min(quality_score, 100)
            ad.save()
            
            print(f"   ✅ **Saved to database - Quality Score: {ad.quality_score}/100**")
            print(f"   🆔 **Database ID:** {ad.id}")
            
            return ad
            
        except Exception as e:
            print(f"   ❌ **Database error:** {e}")
            return None
    
    def close(self):
        if hasattr(self, 'driver'):
            self.driver.quit()

def scrape_facebook_ad_enhanced(url):
    """Main function to scrape Facebook ad with enhanced accuracy"""
    
    print("🚀 **ENHANCED ACCURATE FACEBOOK AD SCRAPER**")
    print("🎯 **Combining Original Downloader Logic + Enhanced Gallery**")
    print("=" * 80)
    
    scraper = EnhancedAccurateScraper()
    
    try:
        # Extract comprehensive ad data
        ad_data = scraper.scrape_facebook_ad_comprehensive(url)
        
        if not ad_data:
            print("❌ **Failed to extract ad data**")
            return None
        
        # Download media
        media_files = scraper.download_media_enhanced(ad_data)
        
        # Save to database
        ad = scraper.save_to_database_enhanced(ad_data, media_files)
        
        if ad:
            print(f"\\n🎉 **SUCCESS! Ad Processed with Enhanced Accuracy**")
            print(f"**Database ID:** {ad.id}")
            print(f"**Brand:** {ad.page.page_name}")
            print(f"**Ad Copy:** {'✅ Extracted' if ad.ad_text else '❌ Not found'}")
            print(f"**Headline:** {'✅ Extracted' if ad.headline else '❌ Not found'}")
            print(f"**Destination:** {'✅ Extracted' if ad.destination_url else '❌ Not found'}")
            print(f"**Video:** {'✅ Downloaded' if ad.has_video else '❌ Not found'}")
            print(f"**Quality Score:** {ad.quality_score}/100")
            print(f"**Gallery:** http://192.168.1.105:8000/gallery/")
            
            return ad
        
    except Exception as e:
        print(f"❌ **Error:** {e}")
        return None
    
    finally:
        scraper.close()

if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python enhanced_accurate_scraper.py <facebook_ad_url>")
        sys.exit(1)
    
    url = sys.argv[1]
    scrape_facebook_ad_enhanced(url)