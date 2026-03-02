#!/usr/bin/env python3
"""
Final comprehensive Facebook ad test
"""

import requests
import time
from bs4 import BeautifulSoup

def final_facebook_test():
    """Complete test with proper headers and decompression"""
    
    print("🎯 FINAL FACEBOOK AD TEST")
    print("=" * 40)
    
    # Use working proxy
    proxies = {
        'http': 'http://14a6882b108ed:8e9da00e05@146.19.28.161:12323',
        'https': 'http://14a6882b108ed:8e9da00e05@146.19.28.161:12323'
    }
    
    # Complete browser-like headers
    headers = {
        'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7',
        'Accept-Language': 'en-US,en;q=0.9',
        'Accept-Encoding': 'gzip, deflate, br',
        'Cache-Control': 'no-cache',
        'Pragma': 'no-cache',
        'Sec-Ch-Ua': '"Not_A Brand";v="8", "Chromium";v="120", "Google Chrome";v="120"',
        'Sec-Ch-Ua-Mobile': '?0',
        'Sec-Ch-Ua-Platform': '"Linux"',
        'Sec-Fetch-Dest': 'document',
        'Sec-Fetch-Mode': 'navigate',
        'Sec-Fetch-Site': 'none',
        'Sec-Fetch-User': '?1',
        'Upgrade-Insecure-Requests': '1',
        'Connection': 'keep-alive'
    }
    
    session = requests.Session()
    session.proxies = proxies
    session.headers.update(headers)
    
    try:
        ad_url = "https://www.facebook.com/ads/library/?id=1877813482640272"
        print(f"🌐 Testing: {ad_url}")
        
        # Make request with proper decompression
        response = session.get(ad_url, timeout=20, allow_redirects=True)
        
        print(f"📊 Status: {response.status_code}")
        print(f"📊 Content-Type: {response.headers.get('content-type', 'Unknown')}")
        print(f"📊 Content-Length: {len(response.content)} bytes")
        print(f"📊 Text Length: {len(response.text)} characters")
        
        # Check for redirects
        if response.history:
            print(f"🔄 Redirects: {[r.url for r in response.history]}")
        print(f"🔗 Final URL: {response.url}")
        
        # Save raw content for inspection
        with open('/tmp/facebook_raw.html', 'wb') as f:
            f.write(response.content)
        
        with open('/tmp/facebook_text.html', 'w', encoding='utf-8') as f:
            f.write(response.text)
        
        print("💾 Saved raw to /tmp/facebook_raw.html and text to /tmp/facebook_text.html")
        
        if response.status_code == 200 and len(response.text) > 5000:
            soup = BeautifulSoup(response.text, 'html.parser')
            title = soup.title.string if soup.title else "No title"
            print(f"📄 Title: {title}")
            
            # Look for ad-specific content
            text_content = soup.get_text().lower()
            success_indicators = [
                ('ads library', '🎯'),
                ('impression', '📊'), 
                ('advertiser', '🏢'),
                ('see ad details', '📋'),
                ('shop now', '🛒'),
                ('learn more', '📚'),
                ('sign up', '✍️')
            ]
            
            print("\n🔍 Success indicators:")
            found_any = False
            for indicator, emoji in success_indicators:
                if indicator in text_content:
                    print(f"   ✅ {emoji} {indicator}")
                    found_any = True
                else:
                    print(f"   ❌ {emoji} {indicator}")
            
            # Look for media
            images = soup.find_all('img')
            videos = soup.find_all('video')
            fb_images = [img for img in images if img.get('src') and ('scontent' in img.get('src') or 'fbcdn' in img.get('src'))]
            
            print(f"\n📸 Media found:")
            print(f"   🖼️  Images: {len(images)} total, {len(fb_images)} from FB CDN")
            print(f"   📹 Videos: {len(videos)}")
            
            if found_any:
                print("\n🎉 SUCCESS! Found actual ad content")
                
                # Extract first bit of meaningful text
                paragraphs = soup.find_all('p')
                if paragraphs:
                    print(f"\n📝 Sample content:")
                    for p in paragraphs[:3]:
                        text = p.get_text(strip=True)
                        if len(text) > 20:
                            print(f"   {text[:100]}...")
                            break
                
                return True
            else:
                print("\n❌ No ad-specific content found")
                return False
        
        elif response.status_code == 403:
            print("🚫 403 Forbidden - Facebook is blocking this request")
        elif response.status_code == 400:
            print("❌ 400 Bad Request - Invalid request format")
        else:
            print(f"❌ Unexpected status: {response.status_code}")
        
        return False
            
    except Exception as e:
        print(f"💥 Error: {e}")
        return False

if __name__ == "__main__":
    success = final_facebook_test()
    print(f"\n🏁 Final Result: {'🎉 SUCCESS!' if success else '❌ Still blocked'}")
    
    if not success:
        print("\n💡 Next steps to try:")
        print("   1. Different proxy server")
        print("   2. Browser automation with cookies")
        print("   3. Different user agent rotation")
        print("   4. Rate limiting with delays")