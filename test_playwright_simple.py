#!/usr/bin/env python3
"""
Simple Playwright Facebook Scraper Test (no Django dependencies)
Tests core functionality with proxy authentication
"""

import time
import re
import json
import asyncio
from urllib.parse import urlparse, parse_qs, unquote

class SimplePlaywrightTest:
    """Simple test of Playwright with Facebook proxy"""
    
    def __init__(self, proxy_host="146.19.28.161", proxy_port="12323", 
                 proxy_username="14a6882b108ed", proxy_password="8e9da00e05"):
        
        self.proxy_config = {
            'server': f'http://{proxy_host}:{proxy_port}',
            'username': proxy_username,
            'password': proxy_password
        }
        
        print(f"🚀 SimplePlaywrightTest initialized with proxy {proxy_host}:{proxy_port}")
    
    def extract_ad_id_from_url(self, url):
        """Extract Facebook ad ID from URL"""
        match = re.search(r'id=(\d+)', url)
        return match.group(1) if match else str(hash(url))[-10:]
    
    async def test_scrape(self, ad_url):
        """Test scraping with Playwright"""
        try:
            from playwright.async_api import async_playwright
        except ImportError:
            return None, "Playwright not installed. Run: pip install playwright && playwright install chromium"
        
        print(f"\n🔍 TESTING SCRAPE: {ad_url}")
        
        start_time = time.time()
        ad_id = self.extract_ad_id_from_url(ad_url)
        
        try:
            async with async_playwright() as p:
                # Launch browser with proxy
                browser = await p.chromium.launch(
                    proxy=self.proxy_config,
                    headless=True,
                    args=[
                        '--no-sandbox',
                        '--disable-dev-shm-usage',
                        '--disable-gpu',
                        '--disable-features=VizDisplayCompositor'
                    ]
                )
                
                context = await browser.new_context(
                    viewport={'width': 1920, 'height': 1080},
                    user_agent='Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
                )
                
                page = await context.new_page()
                
                # Navigate to the ad
                print("📱 Loading page...")
                response = await page.goto(ad_url, wait_until='networkidle', timeout=30000)
                print(f"📊 Response: {response.status} | URL: {page.url}")
                
                # Get page title
                title = await page.title()
                print(f"📄 Title: {title}")
                
                # Wait for content to load
                print("⏱️ Waiting for content...")
                await page.wait_for_timeout(5000)
                
                # Check if we got actual Facebook content
                content = await page.content()
                content_size = len(content)
                print(f"📊 Content size: {content_size} bytes")
                
                # Look for key Facebook elements
                fb_indicators = {
                    'Ad Library': 'Ad Library' in content,
                    'Facebook': 'facebook' in content.lower(),
                    'Advertiser': 'advertiser' in content.lower(),
                    'Ad ID': ad_id in content
                }
                
                print("🔍 Content analysis:")
                for indicator, found in fb_indicators.items():
                    status = "✅" if found else "❌"
                    print(f"   {status} {indicator}")
                
                # Try to find any text content that might be the ad
                all_text = await page.evaluate('''() => {
                    return document.body.innerText;
                }''')
                
                print(f"📝 Total text content: {len(all_text)} characters")
                
                # Look for specific elements
                elements_found = {}
                
                # Try to find page name elements
                page_name_selectors = [
                    '[data-testid="page_name"]',
                    '[data-testid="advertiser_name"]',
                    'h1', 'h2', 'h3'
                ]
                
                for selector in page_name_selectors:
                    elements = await page.query_selector_all(selector)
                    if elements:
                        for i, elem in enumerate(elements[:3]):  # Check first 3
                            text = await elem.text_content()
                            if text and text.strip():
                                print(f"   📱 {selector}[{i}]: {text.strip()[:50]}...")
                
                # Look for images
                images = await page.evaluate('''() => {
                    const imgs = Array.from(document.querySelectorAll('img[src]'));
                    return imgs
                        .map(img => ({ src: img.src, alt: img.alt || '' }))
                        .filter(img => img.src && !img.src.includes('data:'))
                        .slice(0, 10);  // First 10 images
                }''')
                
                print(f"🖼️ Found {len(images)} images:")
                for i, img in enumerate(images[:5]):  # Show first 5
                    print(f"   {i+1}. {img['src'][:60]}...")
                
                await browser.close()
                
                elapsed = time.time() - start_time
                print(f"⚡ Test completed in {elapsed:.1f}s")
                
                # Determine success
                success = (
                    response.status == 200 and 
                    content_size > 50000 and  # At least 50KB of content
                    any(fb_indicators.values())  # At least one Facebook indicator
                )
                
                result = {
                    'success': success,
                    'status_code': response.status,
                    'content_size': content_size,
                    'title': title,
                    'indicators': fb_indicators,
                    'images_found': len(images),
                    'elapsed_time': elapsed
                }
                
                return result, None
                
        except Exception as e:
            elapsed = time.time() - start_time
            print(f"❌ Error after {elapsed:.1f}s: {e}")
            return None, str(e)

async def run_test():
    """Run the test"""
    tester = SimplePlaywrightTest()
    
    # Test URL
    test_url = "https://www.facebook.com/ads/library/?id=1877813482640272"
    
    result, error = await tester.test_scrape(test_url)
    
    if error:
        print(f"\n❌ TEST FAILED: {error}")
        return False
    
    print(f"\n📊 TEST RESULTS:")
    print(f"   Success: {'✅' if result['success'] else '❌'}")
    print(f"   Status: {result['status_code']}")
    print(f"   Content: {result['content_size']} bytes")
    print(f"   Title: {result['title']}")
    print(f"   Images: {result['images_found']}")
    print(f"   Time: {result['elapsed_time']:.1f}s")
    
    if result['success']:
        print(f"\n🎉 PROXY + JAVASCRIPT SCRAPING WORKING!")
        print(f"   This proves we can bypass Facebook's JS rendering")
        print(f"   Ready to extract actual ad data")
    else:
        print(f"\n⚠️ Issues detected, but basic connectivity works")
        print(f"   May need fine-tuning of selectors")
    
    return result['success']

if __name__ == "__main__":
    print("🚀 Testing Playwright Facebook Scraper (Simple)...")
    success = asyncio.run(run_test())
    print(f"\n{'✅ SUCCESS' if success else '❌ NEEDS WORK'}")