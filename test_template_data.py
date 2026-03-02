#!/usr/bin/env python
"""
Test what data the template is actually receiving
"""

import os
import sys
import django

# Setup Django
sys.path.append('/root/.openclaw/workspace/facebook-ads-downloader-main')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'youtube_ads_downloader.settings')
django.setup()

from downloader.models import FacebookAd
from django.template import Template, Context

def test_template_data():
    """Test template rendering with actual ad data"""
    
    print("🧪 TESTING TEMPLATE RENDERING")
    print("=" * 50)
    
    # Get one ad to test
    try:
        ad = FacebookAd.objects.get(ad_id='766376522816153')  # Hoodies For Heroes
        
        print(f"📄 Testing with: {ad.page.page_name}")
        print(f"   🔗 destination_url: '{ad.destination_url}'")
        print(f"   🎯 button_text: '{ad.button_text}'")
        
        # Test template condition
        template_condition = bool(ad.button_text or ad.destination_url)
        print(f"   📊 Template condition result: {template_condition}")
        
        # Create a simple template to test
        template_content = """
        {%% if ad.button_text or ad.destination_url %%}
        <div class="ad-buttons">
            {%% if ad.button_text %%}
            <a href="{{ ad.destination_url }}" target="_blank" class="cta-button">
                {{ ad.button_text }}
            </a>
            {%% endif %%}
            
            {%% if ad.destination_url %%}
            <a href="{{ ad.destination_url }}" target="_blank" class="destination-link">
                🔗 {{ ad.destination_url|truncatechars:30 }}
            </a>
            {%% endif %%}
        </div>
        {%% else %%}
        <div>NO BUTTONS OR LINKS DETECTED</div>
        {%% endif %%}
        """
        
        template = Template(template_content)
        context = Context({'ad': ad})
        rendered = template.render(context)
        
        print(f"\n📋 RENDERED TEMPLATE:")
        print(rendered)
        
        # Check if we can access ad properties
        print(f"\n🔍 DIRECT PROPERTY ACCESS:")
        print(f"   ad.button_text = '{ad.button_text}'")
        print(f"   ad.destination_url = '{ad.destination_url}'")
        print(f"   len(ad.button_text) = {len(ad.button_text or '')}")
        print(f"   len(ad.destination_url) = {len(ad.destination_url or '')}")
        
    except FacebookAd.DoesNotExist:
        print("❌ Test ad not found")
    except Exception as e:
        print(f"❌ Template error: {e}")
    
    print(f"\n🌐 If template is correct, the issue might be:")
    print(f"   1. Django template cache")
    print(f"   2. Server needs restart") 
    print(f"   3. Browser cache")
    print(f"   4. CSS hiding the elements")

if __name__ == '__main__':
    test_template_data()