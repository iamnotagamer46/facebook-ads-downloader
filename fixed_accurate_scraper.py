#!/usr/bin/env python3
"""
Fixed Accurate Scraper - Using Sam's precise XPath selectors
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

class FixedAccurateScraper:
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
    
    def scrape_facebook_ad_with_precise_xpaths(self, url):
        """Extract Facebook ad data using Sam's precise XPath selectors"""
        
        print(f"🎯 **Fixed Accurate Scraper - Using Precise XPaths:** {url}")
        print("=" * 70)
        
        try:
            self.driver.get(url)
            
            # Wait for page to load
            WebDriverWait(self.driver, 15).until(EC.presence_of_element_located((By.TAG_NAME, "body")))
            time.sleep(5)  # Additional wait for dynamic content
            
            # Extract ad ID
            parsed_url = urlparse(url)
            ad_id = parse_qs(parsed_url.query).get('id', [None])[0]
            system_id = hashlib.sha256(ad_id.encode()).hexdigest()[:12]
            
            print(f"📋 **Facebook ID:** {ad_id}")
            print(f"🆔 **System ID:** {system_id}")
            
            # 1. Extract REAL PAGE NAME using Sam's XPath
            print("🏷️ **Extracting real page name...**")
            page_name = None
            page_name_selectors = [
                # Sam's precise XPath
                (By.XPATH, "/html/body/div[1]/div/div/div/div/div/div/div[1]/div/div/div/div[6]/div[1]/div[2]/div[2]/div[1]/div[2]/div/div[3]/div/div/div/div/div[1]/div/div/div/a/span"),
                # Additional selectors for page name
                (By.CSS_SELECTOR, "span.x8t9es0.x1fvot60.xxio538.x108nfp6.xq9mrsl.x1h4wwuj.x117nqv4.xeuugli"),
                (By.XPATH, "//span[contains(@class, 'x8t9es0') and contains(@class, 'xeuugli')]"),
                # Fallback selectors
                (By.XPATH, "//a[contains(@href, 'facebook.com')]//span[text()]"),
                (By.CSS_SELECTOR, "[data-testid*='page'] span"),
            ]
            
            for by, selector in page_name_selectors:
                try:
                    element = WebDriverWait(self.driver, 5).until(EC.presence_of_element_located((by, selector)))
                    page_name = element.text.strip()
                    if page_name and len(page_name) > 2 and page_name not in ['Ad Library', 'Meta', 'Facebook']:
                        print(f"   ✅ **Found page name via {selector}:** {page_name}")
                        break
                except Exception:
                    continue
            
            if not page_name:
                page_name = "Unknown Brand"
                print(f"   ❌ **Page name not found, using:** {page_name}")
            
            # 2. Extract AD COPY using original working selectors + new ones
            print("📝 **Extracting ad copy...**")
            ad_text = None
            ad_text_selectors = [
                # Original working selectors
                (By.XPATH, "/html/body/div[5]/div[1]/div[1]/div/div/div/div/div[2]/div[1]/div[2]/div[2]/div/div/div/div/div[3]/div/div/div/div/div[2]/div[1]/span/div[1]"),
                # Additional selectors for ad text
                (By.XPATH, "//div[contains(@data-testid, 'post_message')]"),
                (By.XPATH, "//span[contains(@data-ad-preview, 'message')]"),
                (By.CSS_SELECTOR, "[data-ad-preview='message']"),
                (By.XPATH, "//div[@data-ad-preview='message']"),
                # Look for text in main content areas
                (By.XPATH, "//div[contains(@style, 'line-height') and text()]"),
            ]
            
            for by, selector in ad_text_selectors:
                try:
                    element = WebDriverWait(self.driver, 5).until(EC.presence_of_element_located((by, selector)))
                    ad_text = element.text.strip()
                    if ad_text and len(ad_text) > 20:
                        print(f"   ✅ **Found ad copy:** {ad_text[:100]}...")
                        break
                except Exception:
                    continue
            
            # 3. Extract HEADLINE using Sam's precise XPath
            print("🎯 **Extracting headline...**")
            headline = None
            headline_selectors = [
                # Sam's precise XPath for headline
                (By.XPATH, "/html/body/div[1]/div/div/div/div/div/div/div[1]/div/div/div/div[6]/div[1]/div[2]/div[2]/div[1]/div[2]/div/div[3]/div/div/div/div/div[2]/div[3]/a/div/div[1]/div[2]/div/div"),
                # Alternative selectors
                (By.CSS_SELECTOR, "div._4ik4._4ik5"),
                (By.XPATH, "//div[contains(@class, '_4ik4') and contains(@class, '_4ik5')]"),
                # Original working selectors as fallback
                (By.XPATH, "/html/body/div[4]/div[1]/div[1]/div/div/div/div/div[2]/div[1]/div[2]/div[2]/div/div/div/div/div[3]/div/div/div/div/div[2]/div[3]/a/div/div[1]/div[2]/div/div"),
            ]
            
            for by, selector in headline_selectors:
                try:
                    element = WebDriverWait(self.driver, 5).until(EC.presence_of_element_located((by, selector)))
                    headline = element.text.strip()
                    if headline and len(headline) > 3:
                        print(f"   ✅ **Found headline:** {headline}")
                        break
                except Exception:
                    continue
            
            # 4. Extract REAL BUTTON TEXT and DESTINATION URL
            print("🔗 **Extracting button CTA and destination...**")
            button_text = None
            destination_url = None
            
            # First get the destination URL
            button_url_selectors = [
                (By.XPATH, "/html/body/div[5]/div[1]/div[1]/div/div/div/div/div[2]/div[1]/div[2]/div[2]/div/div/div/div/div[3]/div/div/div/div/div[2]/div[3]/a"),
                (By.CSS_SELECTOR, "a[href*='l.facebook.com']"),
                (By.XPATH, "//a[contains(@href, 'facebook.com/l')]"),
            ]
            
            button_element = None
            for by, selector in button_url_selectors:
                try:
                    button_element = WebDriverWait(self.driver, 5).until(EC.presence_of_element_located((by, selector)))
                    destination_url = button_element.get_attribute('href')
                    if destination_url:
                        print(f"   ✅ **Found destination URL:** {destination_url[:80]}...")
                        break
                except Exception:
                    continue
            
            # Extract CLEAN button text (CTA only, not URL)
            if button_element:
                try:
                    # Get all text from button element
                    full_button_text = button_element.text.strip()
                    
                    # Extract only the CTA part (Shop now, Learn more, etc.)
                    cta_patterns = [
                        r'(Shop now)',
                        r'(Learn more)',
                        r'(Get started)',
                        r'(Sign up)',
                        r'(Buy now)',
                        r'(Download)',
                        r'(Contact us)',
                        r'(Apply now)',
                        r'(Order now)',
                        r'(View more)',
                        r'(See more)',
                        r'(Join now)'
                    ]
                    
                    for pattern in cta_patterns:
                        match = re.search(pattern, full_button_text, re.IGNORECASE)
                        if match:
                            button_text = match.group(1)
                            break
                    
                    if not button_text and full_button_text:
                        # Fallback: take last line that looks like a CTA
                        lines = full_button_text.split('\\n')
                        for line in reversed(lines):
                            line = line.strip()
                            if len(line) > 3 and len(line) < 20 and not 'http' in line.lower():
                                button_text = line
                                break
                    
                    if button_text:
                        print(f"   ✅ **Extracted CTA button:** {button_text}")
                    else:
                        button_text = "Shop now"  # Default fallback
                        print(f"   ⚠️ **Using fallback CTA:** {button_text}")
                        
                except Exception:
                    button_text = "Shop now"
                    print(f"   ⚠️ **Error extracting CTA, using fallback:** {button_text}")
            
            # 5. Extract video URL
            print("📹 **Extracting video URL...**")
            video_url = None
            
            # Method 1: Search page source for HD video URLs
            page_source = self.driver.page_source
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
                'destination_url': destination_url,
                'video_url': video_url,
                'brand_name': page_name,
                'has_video': bool(video_url),
                'quality_indicators': {
                    'has_ad_copy': bool(ad_text),
                    'has_headline': bool(headline),
                    'has_destination': bool(destination_url),
                    'has_video': bool(video_url),
                    'has_real_brand': page_name != "Unknown Brand"
                }
            }
            
        except Exception as e:
            print(f"❌ **Error during extraction:** {e}")
            return None
    
    def download_media_fixed(self, ad_data):
        """Download media with FIXED file paths"""
        print("📥 **Downloading media assets...**")
        
        media_files = []
        
        # Download video if available
        if ad_data.get('video_url'):
            try:
                response = requests.get(ad_data['video_url'], stream=True, timeout=30)
                if response.status_code == 200:
                    # FIXED PATH: Use videos/ directly, not media/videos/
                    video_filename = f"{ad_data['system_id']}_video.mp4"
                    video_path = f"videos/{video_filename}"  # FIXED: Remove extra "media/"
                    
                    # Create directory
                    full_path = f"media/{video_path}"  # Only add media/ here for file system
                    os.makedirs(os.path.dirname(full_path), exist_ok=True)
                    
                    with open(full_path, 'wb') as f:
                        for chunk in response.iter_content(chunk_size=8192):
                            f.write(chunk)
                    
                    file_size = os.path.getsize(full_path)
                    print(f"   ✅ **Video downloaded:** {video_filename} ({file_size/1024/1024:.1f}MB)")
                    print(f"   📁 **File path (DB):** {video_path}")  # This is what goes in DB
                    media_files.append(video_path)
                    
            except Exception as e:
                print(f"   ❌ **Video download failed:** {e}")
        
        return media_files
    
    def save_to_database_fixed(self, ad_data, media_files):
        """Save data to database with fixed paths"""
        print("💾 **Saving to database with fixed data...**")
        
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
            
            # Media information with FIXED paths
            if media_files:
                video_file = next((f for f in media_files if f.endswith('.mp4')), None)
                if video_file:
                    ad.video_file_path = video_file  # This is now just "videos/filename.mp4"
                    ad.has_video = True
                    full_path = f"media/{video_file}"
                    if os.path.exists(full_path):
                        ad.video_file_size = os.path.getsize(full_path)
            
            # Calculate enhanced quality score
            quality_score = 30  # Base score
            if ad_data.get('ad_text'): quality_score += 25
            if ad_data.get('headline'): quality_score += 15
            if ad_data.get('destination_url'): quality_score += 15
            if ad_data.get('video_url'): quality_score += 10
            if ad_data.get('brand_name') != 'Unknown Brand': quality_score += 5
            
            ad.quality_score = min(quality_score, 100)
            ad.save()
            
            print(f"   ✅ **Saved to database - Quality Score: {ad.quality_score}/100**")
            print(f"   🆔 **Database ID:** {ad.id}")
            print(f"   🏷️ **Brand Name:** {brand_name}")
            print(f"   📁 **Video Path:** {ad.video_file_path}")
            
            return ad
            
        except Exception as e:
            print(f"   ❌ **Database error:** {e}")
            return None
    
    def close(self):
        if hasattr(self, 'driver'):
            self.driver.quit()

def scrape_facebook_ad_fixed(url):
    """Main function to scrape Facebook ad with all fixes"""
    
    print("🚀 **FIXED ACCURATE FACEBOOK AD SCRAPER**")
    print("🎯 **Using Sam's Precise XPaths + Fixed Video Paths**")
    print("=" * 80)
    
    scraper = FixedAccurateScraper()
    
    try:
        # Extract comprehensive ad data
        ad_data = scraper.scrape_facebook_ad_with_precise_xpaths(url)
        
        if not ad_data:
            print("❌ **Failed to extract ad data**")
            return None
        
        # Download media with fixed paths
        media_files = scraper.download_media_fixed(ad_data)
        
        # Save to database
        ad = scraper.save_to_database_fixed(ad_data, media_files)
        
        if ad:
            print(f"\\n🎉 **SUCCESS! Ad Processed with All Fixes Applied**")
            print(f"**Database ID:** {ad.id}")
            print(f"**Real Brand:** {ad.page.page_name}")
            print(f"**Ad Copy:** {'✅ Extracted' if ad.ad_text else '❌ Not found'} ({len(ad.ad_text or '')} chars)")
            print(f"**Headline:** {'✅ Extracted' if ad.headline else '❌ Not found'}")
            print(f"**Button CTA:** {ad.button_text or 'Not found'}")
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
        print("Usage: python fixed_accurate_scraper.py <facebook_ad_url>")
        sys.exit(1)
    
    url = sys.argv[1]
    scrape_facebook_ad_fixed(url)