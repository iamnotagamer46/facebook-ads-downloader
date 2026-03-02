#!/usr/bin/env python3
"""
Test proxy with simple requests first
"""

import requests
import time

# Proxy configuration
proxy_host = "146.19.28.161"
proxy_port = "12323"
proxy_user = "14a6882b108ed"
proxy_pass = "8e9da00e05"

# Test with requests first
print("🧪 Testing proxy with Python requests...")

proxies = {
    'http': f'http://{proxy_user}:{proxy_pass}@{proxy_host}:{proxy_port}',
    'https': f'http://{proxy_user}:{proxy_pass}@{proxy_host}:{proxy_port}'
}

try:
    print("1️⃣ Testing IP check...")
    response = requests.get('http://httpbin.org/ip', proxies=proxies, timeout=10)
    print(f"✅ Status: {response.status_code}")
    print(f"📍 Response: {response.text}")
    
    print("\n2️⃣ Testing Facebook access...")
    headers = {
        'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
    }
    
    fb_url = "https://www.facebook.com/ads/library/?id=1877813482640272"
    response = requests.get(fb_url, proxies=proxies, headers=headers, timeout=15)
    
    print(f"✅ Status: {response.status_code}")
    print(f"📊 Content length: {len(response.text)}")
    print(f"🔗 Final URL: {response.url}")
    
    # Check for common indicators
    content_lower = response.text.lower()
    if 'temporarily down' in content_lower:
        print("❌ Found 'temporarily down' in response")
    elif 'blocked' in content_lower:
        print("❌ Found 'blocked' in response") 
    elif 'error' in content_lower:
        print("❌ Found 'error' in response")
    elif 'ads library' in content_lower:
        print("✅ Found 'ads library' - looks good!")
    
    # Save response for inspection
    with open('/tmp/facebook_response.html', 'w', encoding='utf-8') as f:
        f.write(response.text)
    print("💾 Saved response to /tmp/facebook_response.html")

except requests.exceptions.ProxyError as e:
    print(f"❌ Proxy error: {e}")
except requests.exceptions.Timeout as e:
    print(f"❌ Timeout error: {e}")
except requests.exceptions.RequestException as e:
    print(f"❌ Request error: {e}")
except Exception as e:
    print(f"❌ Unexpected error: {e}")