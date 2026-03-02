#!/usr/bin/env python3
"""
Simple demonstration of the HD Media Download System
"""

import os
import sys
import django
from pathlib import Path

# Setup Django environment
sys.path.append('/root/.openclaw/workspace/facebook-ads-downloader-main')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'youtube_ads_downloader.settings')
django.setup()

from downloader.models import FacebookAd, FacebookPage
from downloader.media_downloader import MediaDownloader

def demo_hd_download_system():
    """Demonstrate the HD media download system with sample data"""
    
    print("🎯 HD Media Download System Demo")
    print("=" * 60)
    
    # Initialize the media downloader
    downloader = MediaDownloader()
    
    print("✅ HD Media Downloader initialized")
    print(f"   📁 Media directory: {downloader.base_path}")
    print(f"   📹 Videos: {downloader.base_path}/videos")
    print(f"   🖼️  Images: {downloader.base_path}/images")
    print(f"   🎨 Thumbnails: {downloader.base_path}/thumbnails")
    
    # Create sample ad data
    ad_id = "demo_ad_001"
    
    print(f"\n📋 Creating demo ad entry (ID: {ad_id})")
    
    # Create Facebook page
    page, created = FacebookPage.objects.get_or_create(
        page_id="demo_page",
        defaults={
            'page_name': 'Demo Marketing Company',
            'page_url': 'https://facebook.com/demo',
            'is_verified': True
        }
    )
    
    # Create Facebook ad
    ad, created = FacebookAd.objects.update_or_create(
        ad_id=ad_id,
        defaults={
            'ad_url': 'https://www.facebook.com/ads/library/?id=781985377490859',
            'page': page,
            'impressions_estimate': 125000,
            'ad_text': 'Amazing product that transforms your life! Get 50% off today.',
            'headline': 'Life-Changing Product - Limited Time Offer',
            'call_to_action': 'Shop Now',
            'has_video': True,
            'video_url': 'https://video.fbcdn.net/sample_video.mp4',  # Sample URL
            'has_images': True,
            'image_urls': [
                'https://scontent.example.com/sample1.jpg',
                'https://scontent.example.com/sample2.jpg'
            ],
            'is_active': True,
            'media_download_status': 'pending'
        }
    )
    
    # Calculate quality score
    ad.calculate_quality_score()
    ad.save()
    
    print(f"✅ Demo ad created/updated")
    print(f"   📊 Impressions: {ad.impressions_estimate:,}")
    print(f"   🏆 Quality Score: {ad.quality_score}/100")
    print(f"   📱 Page: {ad.page.page_name}")
    print(f"   ✅ Verified: {'Yes' if ad.page.is_verified else 'No'}")
    print(f"   📹 Has Video: {'Yes' if ad.has_video else 'No'}")
    print(f"   🖼️  Has Images: {'Yes' if ad.has_images else 'No'}")
    
    # Demonstrate the URL enhancement feature
    print(f"\n🔧 URL Enhancement Demo")
    print("-" * 40)
    
    sample_facebook_urls = [
        "https://scontent-fra5-2.xx.fbcdn.net/v/t39.30808-6/s720x720/123456789_123456789_n.jpg",
        "https://scontent.fxyz1-1.fna.fbcdn.net/v/t45.1600-4/s1080x1080/example_image.jpg",
        "https://video.xx.fbcdn.net/v/t42.1790-2/example_video.mp4"
    ]
    
    for url in sample_facebook_urls:
        enhanced = downloader.enhance_image_url_quality(url)
        print(f"   Original: {url[:60]}...")
        print(f"   Enhanced: {enhanced[:60]}...")
        print()
    
    # Show database capabilities
    print(f"📊 Database Statistics")
    print("-" * 30)
    print(f"   📄 Total Ads: {FacebookAd.objects.count()}")
    print(f"   📃 Total Pages: {FacebookPage.objects.count()}")
    print(f"   ⭐ Premium Ads: {FacebookAd.objects.filter(is_premium=True).count()}")
    print(f"   ⚠️ Low Impression Ads: {FacebookAd.objects.filter(is_low_impression=True).count()}")
    
    # Show ad properties
    print(f"\n🎯 Ad Model Features Demo")
    print("-" * 35)
    print(f"   📊 Impression Range: {ad.impression_range_text}")
    print(f"   🏆 Is High Performer: {'Yes' if ad.is_high_performer else 'No'}")
    print(f"   ⚠️ Needs Warning: {'Yes' if ad.needs_low_impression_warning else 'No'}")
    print(f"   💾 Media Summary: {ad.media_summary}")
    print(f"   📁 Video File URL: {ad.video_file_url or 'Not downloaded'}")
    print(f"   🖼️  First Image URL: {ad.first_image_url or 'Not downloaded'}")
    
    return ad

def show_gallery_instructions():
    """Show how to access the gallery"""
    print(f"\n🖼️  Gallery System Ready!")
    print("=" * 40)
    print(f"🌐 Web Interface: http://localhost:8000/")
    print(f"🖼️  Gallery View: http://localhost:8000/gallery/")
    print(f"📊 Features Available:")
    print(f"   • Professional card layout")
    print(f"   • HD thumbnail previews")
    print(f"   • Quality score filtering")
    print(f"   • Performance metrics")
    print(f"   • Download status indicators")
    print(f"   • Responsive design")

if __name__ == "__main__":
    print("🚀 Facebook Ad HD Collection System")
    print("🎯 Professional Swipe File Builder")
    print("=" * 80)
    
    try:
        # Run the demo
        demo_ad = demo_hd_download_system()
        
        # Show gallery instructions
        show_gallery_instructions()
        
        print(f"\n✅ SYSTEM READY FOR TESTING!")
        print("=" * 50)
        print(f"The enhanced collector system is built and ready.")
        print(f"Key improvements over the original:")
        print(f"  🎯 Rich metadata extraction")
        print(f"  📹 HD video download capability")
        print(f"  🖼️  HD image collection system")
        print(f"  ⚠️ Performance warnings")
        print(f"  💾 Professional database storage")
        print(f"  🖼️  Gallery browsing interface")
        print(f"  📊 Quality scoring system")
        
        print(f"\n🧪 To test with real Facebook ads:")
        print(f"   1. Visit: http://localhost:8000/")
        print(f"   2. Paste a Facebook Ads Library URL")
        print(f"   3. Watch HD media collection in action")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()