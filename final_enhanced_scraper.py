#!/usr/bin/env python3
"""
Final Enhanced Facebook Ad Scraper - Complete with all Sam's requirements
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
from urllib.parse import urlparse, parse_qs, unquote
import hashlib

class FinalEnhancedScraper:
    def __init__(self):
        self.setup_driver()
    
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
    
    def extract_final_destination_url(self, facebook_redirect_url):
        """Extract final destination URL from Facebook redirect"""
        if not facebook_redirect_url or 'l.facebook.com' not in facebook_redirect_url:
            return facebook_redirect_url
        
        try:
            # Parse the Facebook redirect URL
            parsed = urlparse(facebook_redirect_url)
            query_params = parse_qs(parsed.query)
            
            # Extract the 'u' parameter which contains the actual destination
            if 'u' in query_params:
                final_url = unquote(query_params['u'][0])
                print(f"   ✅ **Final destination extracted:** {final_url[:60]}...")
                return final_url
            else:
                print(f"   ⚠️ **Could not extract final URL from:** {facebook_redirect_url[:60]}...")
                return facebook_redirect_url
                
        except Exception as e:
            print(f"   ❌ **URL extraction error:** {e}")
            return facebook_redirect_url
    
    def safe_extract_element(self, selectors, element_name):
        """Safely extract element with multiple fallback selectors"""
        for i, (by, selector, description) in enumerate(selectors):
            try:
                element = WebDriverWait(self.driver, 3).until(
                    EC.presence_of_element_located((by, selector))
                )
                text = element.text.strip()
                if text and len(text) > 2:
                    print(f"   ✅ **{element_name} found via {description}:** {text[:80]}...")
                    return text
            except Exception:
                print(f"   ❌ **{description} failed**")
                continue
        
        print(f"   ⚠️ **{element_name} not found - trying alternative methods**")
        return None
    
    def extract_page_logo(self):
        """Extract page logo using Sam's XPath"""
        logo_selectors = [
            (By.XPATH, "/html/body/div[1]/div/div/div/div/div/div/div[1]/div/div/div/div[6]/div[1]/div[2]/div[2]/div[1]/div[7]/div/div[3]/div/div/div/div/div[1]/div/img", "Sam_Logo_XPath"),
            (By.CSS_SELECTOR, "img._8nqq.img", "CSS_8nqq_Class"),
            (By.XPATH, "//img[contains(@class, '_8nqq')]", "Generic_8nqq_Class")
        ]
        
        for by, selector, description in logo_selectors:
            try:
                element = WebDriverWait(self.driver, 3).until(
                    EC.presence_of_element_located((by, selector))
                )
                src = element.get_attribute('src')
                alt = element.get_attribute('alt')
                
                if src:
                    print(f"   ✅ **Logo found via {description}:** {alt}")
                    return {'src': src, 'alt': alt}
            except Exception:
                continue
        
        print(f"   ⚠️ **Page logo not found**")
        return None
    
    def scrape_complete_facebook_ad(self, url):
        """Complete Facebook ad scraping with all requirements"""
        
        print("🎯 **FINAL ENHANCED FACEBOOK AD SCRAPER**")
        print("🚀 **Complete Implementation with All Requirements**")
        print("=" * 70)
        
        try:
            self.driver.get(url)
            WebDriverWait(self.driver, 15).until(EC.presence_of_element_located((By.TAG_NAME, "body")))
            time.sleep(8)
            
            # Extract ad ID
            parsed_url = urlparse(url)
            ad_id = parse_qs(parsed_url.query).get('id', [None])[0]
            system_id = hashlib.sha256(ad_id.encode()).hexdigest()[:12]
            
            print(f"📋 **Facebook ID:** {ad_id}")
            print(f"🆔 **System ID:** {system_id}")
            
            # 1. Extract Page Name with error handling
            print("\\n🏷️ **Extracting Page Name:**")
            page_name_selectors = [
                (By.XPATH, "/html/body/div[1]/div/div/div/div/div/div/div[1]/div/div/div/div[6]/div[1]/div[2]/div[2]/div[1]/div[2]/div/div[3]/div/div/div/div/div[1]/div/div/div/a/span", "Sam_XPath"),
                (By.CSS_SELECTOR, "span.x8t9es0.x1fvot60.xxio538.x108nfp6.xq9mrsl.x1h4wwuj.x117nqv4.xeuugli", "CSS_Classes"),
                (By.XPATH, "//span[contains(@class, 'x8t9es0')]", "Generic_Spans")
            ]
            page_name = self.safe_extract_element(page_name_selectors, "Page Name") or "Unknown Brand"
            
            # 2. Extract Page Logo
            print("\\n🖼️ **Extracting Page Logo:**")
            logo_info = self.extract_page_logo()
            
            # 3. Extract Ad Copy with error handling
            print("\\n📝 **Extracting Ad Copy:**")
            ad_copy_selectors = [
                (By.XPATH, "/html/body/div[5]/div[1]/div[1]/div/div/div/div/div[2]/div[1]/div[2]/div[2]/div/div/div/div/div[3]/div/div/div/div/div[2]/div[1]/span/div[1]", "Original_Working_XPath"),
                (By.XPATH, "//div[contains(@data-testid, 'post_message')]", "Data_Testid"),
                (By.XPATH, "//span[contains(@data-ad-preview, 'message')]", "Ad_Preview")
            ]
            ad_text = self.safe_extract_element(ad_copy_selectors, "Ad Copy")
            
            # 4. Extract Headline with error handling
            print("\\n🎯 **Extracting Headline:**")
            headline_selectors = [
                (By.XPATH, "/html/body/div[1]/div/div/div/div/div/div/div[1]/div/div/div/div[6]/div[1]/div[2]/div[2]/div[1]/div[2]/div/div[3]/div/div/div/div/div[2]/div[3]/a/div/div[1]/div[2]/div/div", "Sam_Headline_XPath"),
                (By.CSS_SELECTOR, "div._4ik4._4ik5", "CSS_4ik4_Classes"),
                (By.XPATH, "//div[contains(@class, '_4ik4')]", "Generic_4ik4")
            ]
            headline = self.safe_extract_element(headline_selectors, "Headline")
            
            # 5. Extract Description with Sam's new XPath
            print("\\n📄 **Extracting Description:**")
            description_selectors = [
                (By.XPATH, "/html/body/div[1]/div/div/div/div/div/div/div[1]/div/div/div/div[6]/div[1]/div[2]/div[2]/div[1]/div[18]/div/div[3]/div/div/div/div/div[2]/div[3]/a/div/div[1]/div[3]/div/div", "Sam_Description_XPath"),
                (By.CSS_SELECTOR, "div._4ik4._4ik5", "CSS_Description_Classes"),
                (By.XPATH, "//div[contains(text(), 'Free') or contains(text(), 'Shipping') or contains(text(), 'Delivery')]", "Free_Shipping_Text")
            ]
            description = self.safe_extract_element(description_selectors, "Description")
            
            # 6. Extract Button and URL with final destination extraction
            print("\\n🔗 **Extracting Button CTA and Final Destination:**")
            button_text = None
            raw_destination_url = None
            final_destination_url = None
            
            button_selectors = [
                (By.XPATH, "/html/body/div[5]/div[1]/div[1]/div/div/div/div/div[2]/div[1]/div[2]/div[2]/div/div/div/div/div[3]/div/div/div/div/div[2]/div[3]/a", "Original_Button_XPath"),
                (By.CSS_SELECTOR, "a[href*='l.facebook.com']", "FB_Redirect_Links")
            ]
            
            for by, selector, desc in button_selectors:
                try:
                    button_element = WebDriverWait(self.driver, 3).until(
                        EC.presence_of_element_located((by, selector))
                    )
                    raw_destination_url = button_element.get_attribute('href')
                    full_button_text = button_element.text.strip()
                    
                    # Extract clean CTA text
                    cta_patterns = [r'(Shop now)', r'(Learn more)', r'(Get started)', r'(Sign up)', r'(Buy now)']
                    for pattern in cta_patterns:
                        match = re.search(pattern, full_button_text, re.IGNORECASE)
                        if match:
                            button_text = match.group(1)
                            break
                    
                    if not button_text and full_button_text:
                        # Fallback: take last clean line
                        lines = full_button_text.split('\\n')
                        for line in reversed(lines):
                            line = line.strip()
                            if 3 < len(line) < 20 and 'http' not in line.lower():
                                button_text = line
                                break
                    
                    if raw_destination_url:
                        print(f"   ✅ **Button found via {desc}:** '{button_text or 'Shop now'}'")
                        # Extract final destination URL
                        final_destination_url = self.extract_final_destination_url(raw_destination_url)
                        break
                        
                except Exception:
                    continue
            
            # 7. Extract Video
            print("\\n🎬 **Extracting Video:**")
            video_url = None
            try:
                video_element = self.driver.find_element(By.TAG_NAME, "video")
                video_url = video_element.get_attribute('src')
                if video_url:
                    print(f"   ✅ **Video found:** {video_url[:60]}...")
            except:
                print(f"   ⚠️ **No video found**")
            
            return {
                'ad_id': ad_id,
                'system_id': system_id,
                'ad_url': url,
                'ad_text': ad_text,
                'headline': headline,
                'description': description,
                'button_text': button_text or "Shop now",
                'raw_destination_url': raw_destination_url,
                'final_destination_url': final_destination_url,
                'video_url': video_url,
                'brand_name': page_name,
                'logo_info': logo_info,
                'extraction_success': {
                    'page_name': bool(page_name and page_name != "Unknown Brand"),
                    'ad_text': bool(ad_text),
                    'headline': bool(headline),
                    'description': bool(description),
                    'button': bool(button_text),
                    'destination': bool(final_destination_url),
                    'video': bool(video_url),
                    'logo': bool(logo_info)
                }
            }
            
        except Exception as e:
            print(f"❌ **Critical error during scraping:** {e}")
            return None
    
    def download_and_save_complete(self, ad_data):
        """Download media and save complete data to database"""
        if not ad_data:
            return None
        
        print("\\n💾 **SAVING COMPLETE AD DATA**")
        print("-" * 50)
        
        try:
            # Create/update page with logo
            brand_name = ad_data.get('brand_name', 'Unknown Brand')
            page_defaults = {
                'page_id': f"final_{brand_name.lower().replace(' ', '_')}_{ad_data['ad_id']}",
                'page_url': ad_data.get('final_destination_url', ''),
                'is_verified': False
            }
            
            # Add logo URL if available
            logo_info = ad_data.get('logo_info')
            if logo_info and logo_info.get('src'):
                page_defaults['page_logo_url'] = logo_info['src']
            
            page, created = FacebookPage.objects.get_or_create(
                page_name=brand_name,
                defaults=page_defaults
            )
            
            if created:
                print(f"   ✅ **Created page:** {brand_name}")
            
            # Create/update ad
            ad, created = FacebookAd.objects.get_or_create(
                ad_id=ad_data['ad_id'],
                defaults={'ad_url': ad_data['ad_url'], 'page': page}
            )
            
            # Update with extracted data
            ad.ad_text = ad_data.get('ad_text', '') or ''
            ad.headline = ad_data.get('headline', '') or ''
            ad.description = ad_data.get('description', '') or ''
            ad.button_text = ad_data.get('button_text', '') or ''
            ad.destination_url = ad_data.get('final_destination_url', '') or ''
            ad.page = page
            
            # Download video if available
            if ad_data.get('video_url'):
                try:
                    print(f"   📥 **Downloading video...**")
                    response = requests.get(ad_data['video_url'], stream=True, timeout=30)
                    if response.status_code == 200:
                        video_filename = f"{ad_data['system_id']}_final_video.mp4"
                        video_path = f"videos/{video_filename}"
                        
                        full_path = f"media/{video_path}"
                        os.makedirs(os.path.dirname(full_path), exist_ok=True)
                        
                        with open(full_path, 'wb') as f:
                            for chunk in response.iter_content(chunk_size=8192):
                                f.write(chunk)
                        
                        ad.video_file_path = video_path
                        ad.has_video = True
                        file_size = os.path.getsize(full_path)
                        ad.video_file_size = file_size
                        print(f"   ✅ **Video downloaded:** {file_size/1024/1024:.1f}MB")
                except Exception as e:
                    print(f"   ❌ **Video download failed:** {e}")
            
            # Calculate quality score based on extraction success
            extraction_success = ad_data.get('extraction_success', {})
            quality_score = 30  # Base score
            if extraction_success.get('page_name'): quality_score += 15
            if extraction_success.get('ad_text'): quality_score += 25
            if extraction_success.get('headline'): quality_score += 10
            if extraction_success.get('description'): quality_score += 10
            if extraction_success.get('destination'): quality_score += 10
            if extraction_success.get('video'): quality_score += 5
            if extraction_success.get('logo'): quality_score += 5
            
            ad.quality_score = min(quality_score, 100)
            ad.save()
            
            print(f"   ✅ **Saved to database - ID: {ad.id}, Quality: {ad.quality_score}/100**")
            
            # Print summary
            print(f"\\n📊 **EXTRACTION SUMMARY:**")
            for component, success in extraction_success.items():
                status = "✅" if success else "❌"
                print(f"   {status} **{component.title()}**")
            
            print(f"\\n🎉 **PROCESSING COMPLETE!**")
            print(f"**Database ID:** {ad.id}")
            print(f"**Quality Score:** {ad.quality_score}/100")
            print(f"**Gallery:** http://192.168.1.105:8000/gallery/")
            
            return ad
            
        except Exception as e:
            print(f"   ❌ **Save failed:** {e}")
            return None
    
    def close(self):
        if hasattr(self, 'driver'):
            self.driver.quit()

def scrape_facebook_ad_final(url):
    """Main function for final enhanced scraping"""
    
    scraper = FinalEnhancedScraper()
    
    try:
        # Extract complete data
        ad_data = scraper.scrape_complete_facebook_ad(url)
        
        # Save to database
        saved_ad = scraper.download_and_save_complete(ad_data)
        
        return saved_ad
        
    except Exception as e:
        print(f"❌ **Error:** {e}")
        return None
    
    finally:
        scraper.close()

if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python final_enhanced_scraper.py <facebook_ad_url>")
        sys.exit(1)
    
    url = sys.argv[1]
    scrape_facebook_ad_final(url)