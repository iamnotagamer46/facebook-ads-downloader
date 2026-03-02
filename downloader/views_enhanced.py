from django.shortcuts import render, HttpResponse, get_object_or_404
from django.http import JsonResponse, HttpResponse, Http404
from django.views.decorators.csrf import csrf_exempt
import json
import os
import re
import time
from datetime import datetime, timedelta
from urllib.parse import urlparse, parse_qs
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from bs4 import BeautifulSoup
import requests
from .models import FacebookAd, FacebookPage, AdCollection, CollectionStats
from .media_downloader import MediaDownloader

class FacebookAdScraper:
    """Enhanced Facebook Ad scraper for comprehensive metadata collection"""
    
    def __init__(self):
        self.setup_driver()
        self.low_impression_threshold = 10000  # 10K minimum for quality ads
        self.debug_info = []
    
    def setup_driver(self):
        """Setup headless Chrome driver"""
        options = Options()
        options.add_argument("--headless")
        options.add_argument("--disable-gpu")
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")
        options.add_argument("--window-size=1920x1080")
        options.add_argument("--log-level=3")
        options.add_argument("--disable-extensions")
        options.add_argument("--disable-plugins")
        
        try:
            self.driver = webdriver.Chrome(options=options)
            self.driver.set_page_load_timeout(30)
        except Exception as e:
            raise Exception(f"Failed to setup Chrome driver: {e}")
    
    def extract_ad_id_from_url(self, url):
        """Extract Facebook ad ID from various URL formats"""
        patterns = [
            r'ad_id=(\d+)',
            r'fbclid=(\w+)',
            r'ads/(\d+)',
            r'id=(\d+)'
        ]
        
        for pattern in patterns:
            match = re.search(pattern, url)
            if match:
                return match.group(1)
        
        # Fallback: use URL hash
        return str(hash(url))[-10:]
    
    def scrape_facebook_ad(self, ad_url):
        """
        Comprehensive Facebook ad scraping with rich metadata collection
        Returns: tuple (success, ad_data_dict, warnings)
        """
        warnings = []
        ad_data = {}
        
        try:
            self.debug_info.append(f"Scraping Facebook Ad URL: {ad_url}")
            
            # Extract ad ID
            ad_id = self.extract_ad_id_from_url(ad_url)
            ad_data['ad_id'] = ad_id
            ad_data['ad_url'] = ad_url
            
            # Load the ad page
            self.driver.get(ad_url)
            time.sleep(3)  # Let page load
            
            # Wait for content to load
            try:
                WebDriverWait(self.driver, 15).until(
                    EC.presence_of_element_located((By.TAG_NAME, "body"))
                )
            except TimeoutException:
                return False, {}, ["Page load timeout"]
            
            # Extract page source for parsing
            page_source = self.driver.page_source
            soup = BeautifulSoup(page_source, 'html.parser')
            
            # Extract comprehensive ad data
            self._extract_page_info(soup, ad_data)
            self._extract_ad_content(soup, ad_data)
            self._extract_performance_metrics(soup, ad_data)
            self._extract_media_assets(soup, ad_data)
            self._extract_ad_details(soup, ad_data)
            
            # Quality assessments
            warnings.extend(self._assess_ad_quality(ad_data))
            
            # Download HD media assets
            media_warnings = self._download_media_assets(ad_data)
            warnings.extend(media_warnings)
            
            self.debug_info.append(f"Successfully scraped ad data: {len(ad_data)} fields")
            return True, ad_data, warnings
            
        except Exception as e:
            self.debug_info.append(f"Error scraping ad: {e}")
            return False, {}, [f"Scraping error: {e}"]
    
    def _extract_page_info(self, soup, ad_data):
        """Extract Facebook page information"""
        try:
            # Enhanced page name extraction for Facebook Ads Library
            page_name = ""
            page_url = ""
            
            # Strategy 1: Look for page name in ad preview areas
            page_selectors = [
                # Ads Library specific selectors
                'div[data-pagelet="AdDetails"] a[href*="facebook.com"]',
                'div[aria-label*="Page"] a[href*="facebook.com"]',
                'span[dir="auto"] a[role="link"][href*="facebook.com"]',
                # Generic Facebook page link selectors  
                'a[href*="facebook.com"][aria-label]',
                'h1 a[href*="facebook.com"]',
                'h2 a[href*="facebook.com"]',
                # Fallback selectors
                'a[data-hover-card-id][href*="facebook.com"]',
                'a[role="link"][href*="facebook.com"]'
            ]
            
            for selector in page_selectors:
                elements = soup.select(selector)
                self.debug_info.append(f"Selector '{selector}' found {len(elements)} elements")
                
                if elements:
                    for elem in elements:
                        href = elem.get('href', '')
                        text = elem.get_text(strip=True)
                        aria_label = elem.get('aria-label', '')
                        
                        # Skip generic/unwanted links
                        skip_terms = ['ads library', 'ad library', 'facebook.com', 'help', 'about', 'privacy']
                        if any(term in text.lower() for term in skip_terms):
                            continue
                            
                        if 'facebook.com' in href and len(text) > 2:
                            page_name = aria_label if aria_label and len(aria_label) > len(text) else text
                            page_url = href
                            self.debug_info.append(f"Found page: '{page_name}' from selector '{selector}'")
                            break
                    
                    if page_name:
                        break
            
            # Strategy 2: Extract from page title or meta tags if Strategy 1 fails
            if not page_name:
                title_patterns = [
                    r'(.+?)\s*-\s*Posts\s*\|\s*Facebook',
                    r'(.+?)\s*\|\s*Facebook',
                    r'(.+?)\s*-\s*Facebook'
                ]
                
                page_title = soup.find('title')
                if page_title:
                    title_text = page_title.get_text()
                    for pattern in title_patterns:
                        match = re.search(pattern, title_text)
                        if match:
                            page_name = match.group(1).strip()
                            self.debug_info.append(f"Extracted page name from title: '{page_name}'")
                            break
            
            # Strategy 3: Extract from image alt attributes AND save page logo
            page_logo_url = ""
            if not page_name:
                self.debug_info.append("Trying image alt attributes...")
                images = soup.find_all('img')
                for img in images:
                    alt = img.get('alt', '').strip()
                    src = img.get('src', '')
                    
                    # Look for page profile pictures
                    if alt and 'scontent' in src:
                        if 'page profile picture' in alt.lower():
                            # This is the page logo!
                            page_logo_url = src
                            self.debug_info.append(f"Found page logo: {src[:50]}...")
                            continue
                        
                        # Skip other generic alt text
                        skip_terms = ['image', 'photo', 'ad library']
                        if not any(term in alt.lower() for term in skip_terms) and len(alt) > 2:
                            page_name = alt
                            self.debug_info.append(f"Found page name in image alt: '{page_name}'")
                            # Don't break here, continue looking for logo
            
            # Store page logo URL
            ad_data['page_logo_url'] = page_logo_url
            
            # Strategy 4: Look in meta tags
            if not page_name:
                meta_selectors = [
                    'meta[property="og:title"]',
                    'meta[name="description"]',
                    'meta[property="og:site_name"]'
                ]
                
                for selector in meta_selectors:
                    meta = soup.select_one(selector)
                    if meta:
                        content = meta.get('content', '')
                        if content and 'facebook' not in content.lower():
                            page_name = content.split('|')[0].split('-')[0].strip()
                            self.debug_info.append(f"Extracted page name from meta: '{page_name}'")
                            break
            
            # Strategy 5: Extract from direct Facebook page links
            if not page_name:
                facebook_links = soup.find_all('a', href=lambda x: x and 'facebook.com/' in x and not 'ads/library' in x)
                for link in facebook_links:
                    text = link.get_text(strip=True)
                    href = link.get('href', '')
                    
                    # Look for direct page links like facebook.com/pagename
                    if re.search(r'facebook\.com/[^/?]+/?$', href) and text and len(text) > 2:
                        skip_terms = ['facebook', 'help', 'about', 'privacy', 'terms']
                        if not any(term in text.lower() for term in skip_terms):
                            page_name = text
                            self.debug_info.append(f"Found page name in direct FB link: '{page_name}'")
                            break
            
            ad_data['page_name'] = page_name
            ad_data['page_url'] = page_url
            
            # Extract page ID from URL
            if page_url:
                page_id_patterns = [
                    r'facebook\.com/pages/[^/]+/(\d+)',
                    r'facebook\.com/(\w+)/?$',
                    r'id=(\d+)'
                ]
                
                page_id = ""
                for pattern in page_id_patterns:
                    match = re.search(pattern, page_url)
                    if match:
                        page_id = match.group(1)
                        break
                
                ad_data['page_id'] = page_id if page_id else page_url.split('/')[-1]
            else:
                ad_data['page_id'] = 'unknown'
            
            # Check for verification badge
            ad_data['is_verified'] = bool(soup.select('svg[aria-label*="Verified"]'))
            
        except Exception as e:
            self.debug_info.append(f"Error extracting page info: {e}")
    
    def _extract_ad_content(self, soup, ad_data):
        """Extract ad creative content"""
        try:
            # Enhanced ad text/copy extraction for Facebook Ads Library
            ad_text = ""
            text_selectors = [
                # Ads Library specific selectors
                'div[data-ad-preview="message"]',
                'div[data-ad-preview="text"]', 
                'div[aria-label*="message"] span',
                # General text content selectors
                'div[role="article"] div[dir="auto"]',
                'span[dir="auto"]:not([data-ad-preview]):not([aria-label])',
                'div[data-pagelet*="Ad"] span[dir="auto"]',
                # Fallback selectors
                'p[dir="auto"]',
                'div.text-content'
            ]
            
            for selector in text_selectors:
                elements = soup.select(selector)
                self.debug_info.append(f"Text selector '{selector}' found {len(elements)} elements")
                
                for elem in elements:
                    text = elem.get_text(strip=True)
                    # Filter out navigational/UI text
                    skip_terms = ['see more', 'see less', 'ad library', 'facebook', 'skip', 'close']
                    if len(text) > 20 and not any(term in text.lower() for term in skip_terms):
                        ad_text = text
                        self.debug_info.append(f"Found ad text: '{text[:50]}...'")
                        break
                
                if ad_text:
                    break
            
            ad_data['ad_text'] = ad_text
            
            # Headline
            headline_selectors = [
                'div[data-ad-preview="title"]',
                'h1, h2, h3',
                'a[role="link"][aria-label]'
            ]
            
            headline = ""
            for selector in headline_selectors:
                elements = soup.select(selector)
                if elements:
                    headline = elements[0].get_text(strip=True)
                    if headline and headline != ad_text[:50]:
                        break
            
            ad_data['headline'] = headline
            
            # Enhanced Call to action and links extraction
            cta_selectors = [
                'div[data-ad-preview="cta_text"]',
                'button[data-testid="cta"]',
                'a[data-lynx-mode="hover"]',
                'span[dir="auto"]:has-text("Shop now")',
                'span[dir="auto"]:has-text("Learn More")',
                'span[dir="auto"]:has-text("Sign up")',
                'div[role="button"]'
            ]
            
            cta = ""
            destination_url = ""
            button_text = ""
            
            # Look for CTA buttons and links
            for selector in cta_selectors:
                elements = soup.select(selector)
                if elements:
                    cta_text = elements[0].get_text(strip=True)
                    # Look for common CTA words
                    cta_words = ['shop', 'buy', 'learn', 'sign', 'get', 'download', 'subscribe', 'join', 'start']
                    if any(word in cta_text.lower() for word in cta_words):
                        cta = cta_text
                        button_text = cta_text
                        self.debug_info.append(f"Found CTA: '{cta}'")
                        break
            
            # Look for destination links
            link_selectors = [
                'a[href*="l.facebook.com"]',  # Facebook redirect links
                'a[href^="https://"][href*=".com"]',  # Direct external links
                'a[data-lynx-mode]'
            ]
            
            for selector in link_selectors:
                links = soup.select(selector)
                for link in links:
                    href = link.get('href', '')
                    link_text = link.get_text(strip=True)
                    
                    # Skip Facebook internal links
                    if any(fb_term in href for fb_term in ['facebook.com', 'instagram.com', 'ads/library']):
                        continue
                    
                    if 'l.facebook.com' in href:
                        # Extract the actual URL from Facebook redirect
                        try:
                            import urllib.parse
                            parsed = urllib.parse.parse_qs(urllib.parse.urlparse(href).query)
                            if 'u' in parsed:
                                actual_url = urllib.parse.unquote(parsed['u'][0])
                                # Clean up the URL - remove fbclid and other tracking params
                                if '?fbclid=' in actual_url:
                                    actual_url = actual_url.split('?fbclid=')[0]
                                elif '&fbclid=' in actual_url:
                                    actual_url = actual_url.split('&fbclid=')[0]
                                destination_url = actual_url
                                self.debug_info.append(f"Found destination URL: {actual_url}")
                                break
                        except:
                            continue
                    elif href.startswith('http'):
                        destination_url = href
                        self.debug_info.append(f"Found direct link: {href}")
                        break
            
            ad_data['call_to_action'] = cta
            ad_data['destination_url'] = destination_url
            ad_data['button_text'] = button_text
            
        except Exception as e:
            self.debug_info.append(f"Error extracting ad content: {e}")
    
    def _extract_performance_metrics(self, soup, ad_data):
        """Extract performance metrics and impressions"""
        try:
            # Enhanced impression data extraction for Facebook Ads Library
            text_content = soup.get_text()
            
            # More comprehensive impression patterns
            impression_patterns = [
                # Standard formats
                r'(\d{1,3}(?:,\d{3})*(?:\.\d+)?)\s*(?:K|M|B)?\s*(?:impression|view|reach)',
                r'(\d{1,3}(?:,\d{3})*)\s*-\s*(\d{1,3}(?:,\d{3})*)\s*impression',
                r'impression[s]?[:\s]*(\d{1,3}(?:,\d{3})*)',
                # Facebook Ads Library specific formats  
                r'Results:\s*(\d{1,3}(?:,\d{3})*(?:\.\d+)?[KMB]?)',
                r'Reach:\s*(\d{1,3}(?:,\d{3})*(?:\.\d+)?[KMB]?)',
                r'(\d{1,3}(?:,\d{3})*(?:\.\d+)?[KMB]?)\s*people reached',
                r'Served to:\s*(\d{1,3}(?:,\d{3})*(?:\.\d+)?[KMB]?)',
                # Range patterns
                r'(\d{1,3}(?:,\d{3})*[KMB]?)\s*(?:-|to)\s*(\d{1,3}(?:,\d{3})*[KMB]?)\s*(?:impression|reach|people)',
            ]
            
            self.debug_info.append(f"Searching for impressions in: {text_content[:200]}...")
            
            for pattern in impression_patterns:
                matches = re.finditer(pattern, text_content, re.IGNORECASE)
                for match in matches:
                    try:
                        match_text = match.group()
                        self.debug_info.append(f"Found impression match: '{match_text}'")
                        
                        if '-' in match_text or 'to' in match_text.lower():
                            # Range format: "100K - 200K impressions"
                            numbers = re.findall(r'(\d{1,3}(?:,\d{3})*(?:\.\d+)?[KMB]?)', match_text)
                            if len(numbers) >= 2:
                                min_imp = self._parse_number(numbers[0])
                                max_imp = self._parse_number(numbers[1])
                                ad_data['impressions_min'] = min_imp
                                ad_data['impressions_max'] = max_imp
                                ad_data['impressions_estimate'] = (min_imp + max_imp) // 2
                        else:
                            # Single number
                            numbers = re.findall(r'(\d{1,3}(?:,\d{3})*(?:\.\d+)?[KMB]?)', match_text)
                            if numbers:
                                impressions = self._parse_number(numbers[0])
                                ad_data['impressions_estimate'] = impressions
                                ad_data['impressions_min'] = impressions
                                ad_data['impressions_max'] = impressions
                        
                        if ad_data.get('impressions_estimate', 0) > 0:
                            self.debug_info.append(f"Extracted impressions: {ad_data['impressions_estimate']}")
                            break
                    except Exception as e:
                        self.debug_info.append(f"Error parsing impression match: {e}")
                        continue
                
                if ad_data.get('impressions_estimate', 0) > 0:
                    break
            
            # Set defaults if not found
            if 'impressions_estimate' not in ad_data:
                ad_data['impressions_estimate'] = 0
                ad_data['impressions_min'] = 0
                ad_data['impressions_max'] = 0
                self.debug_info.append("No impression data found")
            
        except Exception as e:
            self.debug_info.append(f"Error extracting performance metrics: {e}")
    
    def _extract_media_assets(self, soup, ad_data):
        """Extract video and image URLs"""
        try:
            # Check for video
            video_elements = soup.select('video, video source')
            if video_elements:
                ad_data['has_video'] = True
                for video in video_elements:
                    src = video.get('src') or video.get('data-src')
                    if src and src.startswith('http'):
                        ad_data['video_url'] = src
                        break
            else:
                ad_data['has_video'] = False
                ad_data['video_url'] = ""
            
            # Check for images
            image_elements = soup.select('img[src*="scontent"], img[src*="fbcdn"]')
            image_urls = []
            
            for img in image_elements:
                src = img.get('src') or img.get('data-src')
                if src and 'scontent' in src and src not in image_urls:
                    image_urls.append(src)
            
            ad_data['has_images'] = len(image_urls) > 0
            ad_data['image_urls'] = image_urls
            ad_data['thumbnail_url'] = image_urls[0] if image_urls else ""
            
        except Exception as e:
            self.debug_info.append(f"Error extracting media assets: {e}")
    
    def _extract_ad_details(self, soup, ad_data):
        """Extract additional ad details"""
        try:
            # Extract date information
            date_patterns = [
                r'(\w+ \d{1,2}, \d{4})',
                r'(\d{1,2}/\d{1,2}/\d{4})',
                r'(\d{4}-\d{2}-\d{2})'
            ]
            
            text_content = soup.get_text()
            for pattern in date_patterns:
                matches = re.findall(pattern, text_content)
                if matches:
                    try:
                        ad_data['ad_start_date'] = matches[0]
                        break
                    except:
                        continue
            
            # Check if ad is active
            ad_data['is_active'] = 'inactive' not in text_content.lower()
            
            # Extract targeting info
            if 'all ages' in text_content.lower():
                ad_data['target_ages'] = 'All Ages'
            elif re.search(r'age[s]? \d+-\d+', text_content.lower()):
                age_match = re.search(r'age[s]? (\d+-\d+)', text_content.lower())
                ad_data['target_ages'] = age_match.group(1) if age_match else ""
            
        except Exception as e:
            self.debug_info.append(f"Error extracting ad details: {e}")
    
    def _parse_number(self, text):
        """Parse number strings like '1.2M', '50K', '10,000' to integers"""
        if not text:
            return 0
            
        text = text.strip().replace(',', '').replace(' ', '')
        
        # Handle decimal numbers with suffixes
        multipliers = {
            'k': 1000, 
            'm': 1000000, 
            'b': 1000000000,
            'thousand': 1000,
            'million': 1000000,
            'billion': 1000000000
        }
        
        text_lower = text.lower()
        
        # Check for multiplier suffixes
        for suffix, multiplier in multipliers.items():
            if text_lower.endswith(suffix):
                number_part = text[:-len(suffix)]
                try:
                    number = float(number_part)
                    return int(number * multiplier)
                except:
                    continue
        
        # Handle numbers with + suffix (50K+)
        if text.endswith('+'):
            return self._parse_number(text[:-1])
        
        # Try to parse as regular number
        try:
            # Handle decimal numbers
            if '.' in text:
                return int(float(text))
            else:
                return int(text)
        except:
            return 0
    
    def _assess_ad_quality(self, ad_data):
        """Assess ad quality and return warnings"""
        warnings = []
        
        # Low impression warning
        impressions = ad_data.get('impressions_estimate', 0)
        if impressions < self.low_impression_threshold:
            warnings.append(f"⚠️ LOW IMPRESSIONS: {impressions:,} (minimum recommended: {self.low_impression_threshold:,})")
            ad_data['is_low_impression'] = True
        else:
            ad_data['is_low_impression'] = False
        
        # Missing content warnings
        if not ad_data.get('ad_text'):
            warnings.append("⚠️ No ad text found")
        
        if not ad_data.get('has_video') and not ad_data.get('has_images'):
            warnings.append("⚠️ No media assets found")
        
        if not ad_data.get('page_name'):
            warnings.append("⚠️ Page name not detected")
        
        return warnings
    
    def _download_media_assets(self, ad_data):
        """Download HD media assets (videos and images)"""
        warnings = []
        downloader = MediaDownloader()
        
        try:
            # Download video if available
            if ad_data.get('has_video') and ad_data.get('video_url'):
                self.debug_info.append("Downloading HD video...")
                video_result, video_error = downloader.download_video_hd(
                    ad_data['video_url'], 
                    ad_data['ad_id']
                )
                
                if video_result:
                    ad_data['video_file_path'] = video_result['video_path']
                    ad_data['video_thumbnail_path'] = video_result.get('thumbnail_path')
                    ad_data['video_file_size'] = video_result.get('file_size')
                    ad_data['primary_thumbnail_path'] = video_result.get('thumbnail_path')
                    self.debug_info.append(f"✅ Video downloaded: {video_result['filename']}")
                else:
                    warnings.append(f"⚠️ Video download failed: {video_error}")
                    ad_data['video_file_path'] = ""
            
            # Download images if available
            if ad_data.get('has_images') and ad_data.get('image_urls'):
                self.debug_info.append(f"Downloading {len(ad_data['image_urls'])} HD images...")
                
                # Try downloading with fallback strategy for Facebook 403 errors
                images_result = []
                image_errors = []
                
                for i, image_url in enumerate(ad_data['image_urls'][:3]):  # Limit to 3 images
                    # First try: Standard download
                    result, error = downloader.download_single_image(image_url, ad_data['ad_id'], i)
                    
                    if result:
                        images_result.append(result)
                        self.debug_info.append(f"✅ Image {i+1} downloaded successfully")
                    else:
                        # Fallback: Create placeholder with URL reference for later manual download
                        self.debug_info.append(f"⚠️ Image {i+1} download failed, saving URL reference")
                        placeholder_result = {
                            'image_path': None,
                            'thumbnail_path': None,
                            'original_url': image_url,
                            'width': None,
                            'height': None,
                            'format': 'jpg',
                            'file_size': 0,
                            'filename': f"{ad_data['ad_id']}_img_{i}_placeholder.jpg",
                            'download_failed': True,
                            'error': error
                        }
                        images_result.append(placeholder_result)
                        image_errors.append(f"Image {i+1}: {error}")
                
                ad_data['image_files'] = images_result
                
                # Set primary thumbnail to first successfully downloaded image
                if not ad_data.get('primary_thumbnail_path'):
                    for img_data in images_result:
                        if img_data.get('thumbnail_path'):
                            ad_data['primary_thumbnail_path'] = img_data['thumbnail_path']
                            break
                
                self.debug_info.append(f"📊 Images: {len(images_result)} total, {len(image_errors)} failed")
                
                # Add image errors as warnings but don't fail completely
                for error in image_errors:
                    warnings.append(f"⚠️ {error}")
            
            # More lenient download status - don't fail if images don't download due to Facebook restrictions
            if ad_data.get('video_file_path') or (ad_data.get('image_files') and any(img.get('image_path') for img in ad_data.get('image_files', []))):
                ad_data['media_download_status'] = 'completed'
            elif ad_data.get('image_files') or ad_data.get('video_file_path'):
                ad_data['media_download_status'] = 'partial'
                ad_data['download_errors'] = warnings[:3]  # Store first 3 errors
            else:
                ad_data['media_download_status'] = 'metadata_only'  # New status for when we have URLs but can't download
                ad_data['download_errors'] = ['Facebook images require special access - URLs saved for reference']
                
        except Exception as e:
            error_msg = f"Media download error: {e}"
            self.debug_info.append(error_msg)
            warnings.append(f"⚠️ {error_msg}")
            ad_data['media_download_status'] = 'failed'
            ad_data['download_errors'] = [error_msg]
        
        return warnings
    
    def close(self):
        """Close the webdriver"""
        if hasattr(self, 'driver'):
            self.driver.quit()

def save_ad_to_database(ad_data):
    """Save scraped ad data to database"""
    try:
        # Get or create Facebook page
        page, created = FacebookPage.objects.get_or_create(
            page_id=ad_data.get('page_id', 'unknown'),
            defaults={
                'page_name': ad_data.get('page_name', 'Unknown Page'),
                'page_url': ad_data.get('page_url', ''),
                'is_verified': ad_data.get('is_verified', False),
                'page_logo_url': ad_data.get('page_logo_url', '')
            }
        )
        
        # Update page logo if we found a new one
        if not created and ad_data.get('page_logo_url') and not page.page_logo_url:
            page.page_logo_url = ad_data.get('page_logo_url')
            page.save()
        
        # Create or update Facebook ad
        ad, created = FacebookAd.objects.update_or_create(
            ad_id=ad_data['ad_id'],
            defaults={
                'ad_url': ad_data['ad_url'],
                'page': page,
                'impressions_min': ad_data.get('impressions_min'),
                'impressions_max': ad_data.get('impressions_max'),
                'impressions_estimate': ad_data.get('impressions_estimate'),
                'ad_text': ad_data.get('ad_text', ''),
                'headline': ad_data.get('headline', ''),
                'call_to_action': ad_data.get('call_to_action', ''),
                'has_video': ad_data.get('has_video', False),
                'video_url': ad_data.get('video_url', ''),
                'has_images': ad_data.get('has_images', False),
                'image_urls': ad_data.get('image_urls', []),
                
                # Local HD media files
                'video_file_path': ad_data.get('video_file_path', ''),
                'video_thumbnail_path': ad_data.get('video_thumbnail_path', ''),
                'video_file_size': ad_data.get('video_file_size'),
                'image_files': ad_data.get('image_files', []),
                'primary_thumbnail_path': ad_data.get('primary_thumbnail_path', ''),
                
                # Download status
                'media_download_status': ad_data.get('media_download_status', 'pending'),
                'download_errors': ad_data.get('download_errors', []),
                'is_active': ad_data.get('is_active', True),
                'is_low_impression': ad_data.get('is_low_impression', False)
            }
        )
        
        # Calculate quality score
        ad.calculate_quality_score()
        ad.save()
        
        return ad, created
        
    except Exception as e:
        raise Exception(f"Database save error: {e}")

@csrf_exempt
def enhanced_download_view(request):
    """Enhanced view for comprehensive ad data collection"""
    if request.method == 'POST':
        try:
            video_url = request.POST.get('video_url', '').strip()
            
            if not video_url:
                return JsonResponse({
                    'success': False, 
                    'error': 'No URL provided'
                })
            
            # Check if it's a Facebook ad URL
            if 'facebook.com' not in video_url or 'ads' not in video_url.lower():
                return JsonResponse({
                    'success': False,
                    'error': 'Please provide a Facebook Ads Library URL'
                })
            
            # Initialize scraper
            scraper = FacebookAdScraper()
            
            try:
                # Scrape the ad
                success, ad_data, warnings = scraper.scrape_facebook_ad(video_url)
                
                if not success:
                    return JsonResponse({
                        'success': False,
                        'error': 'Failed to scrape ad data',
                        'warnings': warnings
                    })
                
                # Save to database
                ad, created = save_ad_to_database(ad_data)
                
                response_data = {
                    'success': True,
                    'ad_id': ad.ad_id,
                    'created': created,
                    'data': {
                        'page_name': ad.page.page_name,
                        'ad_text': ad.ad_text[:200] + '...' if len(ad.ad_text) > 200 else ad.ad_text,
                        'impressions': ad.impression_range_text,
                        'quality_score': ad.quality_score,
                        'has_video': ad.has_video,
                        'has_images': ad.has_images,
                        'is_premium': ad.is_premium
                    },
                    'warnings': warnings,
                    'debug': scraper.debug_info
                }
                
                return JsonResponse(response_data)
                
            finally:
                scraper.close()
                
        except Exception as e:
            return JsonResponse({
                'success': False,
                'error': f'Server error: {e}'
            })
    
    else:
        return render(request, 'downloader/enhanced_index.html')

def modern_gallery_view(request):
    """Professional swipefile gallery view"""
    from django.utils import timezone
    from django.db.models import Count
    
    # Get filters from request
    vertical = request.GET.get('vertical', '')
    quality_min = request.GET.get('quality_min', '')
    premium_only = request.GET.get('premium', '') == '1'
    
    # Base queryset
    ads = FacebookAd.objects.select_related('page').order_by('-collected_at')
    
    # Apply filters
    if vertical:
        ads = ads.filter(vertical__icontains=vertical)
    
    if quality_min:
        try:
            ads = ads.filter(quality_score__gte=int(quality_min))
        except ValueError:
            pass
    
    if premium_only:
        ads = ads.filter(is_premium=True)
    
    # Limit results for performance
    ads = ads[:50]
    
    # Calculate stats
    total_pages = FacebookPage.objects.count()
    last_update = ads.first().collected_at if ads.exists() else timezone.now()
    
    context = {
        'ads': ads,
        'total_pages': total_pages,
        'last_update': last_update,
    }
    
    return render(request, 'downloader/gallery.html', context)

def gallery_view(request):
    """View for browsing collected ads (swipe file gallery)"""
    ads = FacebookAd.objects.select_related('page').order_by('-collected_at')
    
    # Apply filters
    vertical = request.GET.get('vertical')
    if vertical:
        ads = ads.filter(vertical=vertical)
    
    quality_min = request.GET.get('quality_min')
    if quality_min:
        ads = ads.filter(quality_score__gte=quality_min)
    
    premium_only = request.GET.get('premium')
    if premium_only:
        ads = ads.filter(is_premium=True)
    
    context = {
        'ads': ads[:50],  # Pagination TODO
        'verticals': FacebookAd.objects.values_list('vertical', flat=True).distinct(),
        'total_ads': FacebookAd.objects.count(),
        'premium_ads': FacebookAd.objects.filter(is_premium=True).count()
    }
    
    return render(request, 'downloader/gallery.html', context)

def serve_media(request, file_path):
    """Serve downloaded media files"""
    from pathlib import Path
    import mimetypes
    
    try:
        media_root = Path("/root/.openclaw/workspace/facebook-ads-downloader-main/media")
        file_full_path = media_root / file_path
        
        # Security check: ensure file is within media directory
        if not str(file_full_path.resolve()).startswith(str(media_root.resolve())):
            raise Http404("File not found")
        
        if not file_full_path.exists():
            raise Http404("File not found")
        
        # Determine content type
        content_type, _ = mimetypes.guess_type(str(file_full_path))
        if not content_type:
            if file_path.endswith(('.mp4', '.mov', '.avi')):
                content_type = 'video/mp4'
            elif file_path.endswith(('.jpg', '.jpeg')):
                content_type = 'image/jpeg'
            elif file_path.endswith('.png'):
                content_type = 'image/png'
            elif file_path.endswith('.webp'):
                content_type = 'image/webp'
            else:
                content_type = 'application/octet-stream'
        
        # Read and serve the file
        with open(file_full_path, 'rb') as f:
            response = HttpResponse(f.read(), content_type=content_type)
            response['Content-Length'] = file_full_path.stat().st_size
            
            # Add cache headers for better performance
            response['Cache-Control'] = 'public, max-age=3600'
            
            return response
            
    except Exception as e:
        raise Http404("File not found")