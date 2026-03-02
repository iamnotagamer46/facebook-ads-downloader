#!/usr/bin/env python3
"""
Test different proxy authentication formats
"""

from selenium import webdriver
from selenium.webdriver.chrome.options import Options
import time

def test_proxy_format(proxy_format, description):
    """Test a specific proxy configuration"""
    print(f"\n🧪 Testing: {description}")
    print(f"Format: {proxy_format}")
    
    options = Options()
    options.add_argument("--headless")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--disable-gpu")
    
    if proxy_format:
        options.add_argument(proxy_format)
    
    try:
        driver = webdriver.Chrome(options=options)
        driver.set_page_load_timeout(15)
        
        # Test with a simple page first
        test_url = "http://httpbin.org/ip"
        print(f"Testing with: {test_url}")
        
        driver.get(test_url)
        time.sleep(2)
        
        page_text = driver.page_source
        print(f"✅ Success! Page length: {len(page_text)}")
        
        if "origin" in page_text:
            # Extract IP from response
            import json
            try:
                response_text = driver.find_element("tag name", "pre").text
                ip_data = json.loads(response_text)
                print(f"📍 IP: {ip_data.get('origin', 'Unknown')}")
            except:
                print("📍 IP: Could not parse")
        
        driver.quit()
        return True
        
    except Exception as e:
        print(f"❌ Failed: {e}")
        try:
            driver.quit()
        except:
            pass
        return False

# Test different proxy formats
proxy_configs = [
    (None, "No proxy (direct connection)"),
    ("--proxy-server=146.19.28.161:12323", "Basic proxy without auth"),
    ("--proxy-server=http://146.19.28.161:12323", "HTTP proxy without auth"),
    ("--proxy-server=http://14a6882b108ed:8e9da00e05@146.19.28.161:12323", "HTTP proxy with inline auth"),
]

print("🌐 TESTING DIFFERENT PROXY CONFIGURATIONS")
print("=" * 50)

for proxy_format, description in proxy_configs:
    success = test_proxy_format(proxy_format, description)
    if success:
        print(f"✅ {description} - WORKS!")
    else:
        print(f"❌ {description} - FAILED")

print("\n🏁 Proxy testing complete!")