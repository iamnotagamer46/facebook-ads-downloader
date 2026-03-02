#!/usr/bin/env python
"""
Test scraper on Sam's correct URL mappings
"""

import os
import sys
import django

# Setup Django
sys.path.append('/root/.openclaw/workspace/facebook-ads-downloader-main')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'youtube_ads_downloader.settings')
django.setup()

from downloader.views_enhanced import FacebookAdScraper, save_ad_to_database

def test_correct_urls():
    # Sam's correct URL mappings
    test_data = [
        {
            'url': 'https://www.facebook.com/ads/library/?id=1367051991218877',
            'expected_page': 'Spacegoods',
            'landing_page': 'spacegoods.com'
        },
        {
            'url': 'https://www.facebook.com/ads/library/?id=2217109615428864', 
            'expected_page': 'Nutrition Goods',
            'landing_page': 'nutritiongeeks.co'
        },
        {
            'url': 'https://www.facebook.com/ads/library/?id=766376522816153',
            'expected_page': 'Hoodies For Heroes', 
            'landing_page': 'hoodiesforheroes.shop'
        }
    ]
    
    print("🎯 TESTING SAM'S CORRECT URL MAPPINGS")
    print("=" * 60)
    
    scraper = FacebookAdScraper()
    results = []
    
    for i, test_case in enumerate(test_data, 1):
        print(f"\n{i}️⃣ TESTING: {test_case['expected_page']}")
        print(f"URL: {test_case['url']}")
        print(f"Expected: {test_case['expected_page']}")
        print('-' * 40)
        
        try:
            success, ad_data, warnings = scraper.scrape_facebook_ad(test_case['url'])
            
            if success:
                extracted_page = ad_data.get('page_name', '')
                
                # Check if page name matches
                page_match = test_case['expected_page'].lower() in extracted_page.lower() or \
                           extracted_page.lower() in test_case['expected_page'].lower()
                
                print(f"✅ Scraping successful!")
                print(f"📄 Extracted Page: '{extracted_page}'")
                print(f"🎯 Match: {'✅ YES' if page_match else '❌ NO'}")
                print(f"📝 Ad Text: '{ad_data.get('ad_text', 'Not found')[:60]}...'")
                print(f"📊 Impressions: {ad_data.get('impressions_estimate', 0):,}")
                print(f"📹 Video: {ad_data.get('has_video')}")
                print(f"🖼️ Images: {ad_data.get('has_images')} ({len(ad_data.get('image_urls', []))} URLs)")
                
                # Save to database
                try:
                    ad_obj, created = save_ad_to_database(ad_data)
                    status = "NEW" if created else "UPDATED"
                    print(f"💾 Database: {status} (ID: {ad_obj.id})")
                except Exception as e:
                    print(f"❌ Database save failed: {e}")
                
                results.append({
                    'success': True,
                    'expected': test_case['expected_page'],
                    'extracted': extracted_page,
                    'match': page_match,
                    'has_images': ad_data.get('has_images'),
                    'impressions': ad_data.get('impressions_estimate', 0)
                })
                
                if warnings:
                    print(f"⚠️ Warnings: {len(warnings)}")
                    for warning in warnings[:2]:
                        print(f"   • {warning}")
                        
            else:
                print(f"❌ Scraping failed!")
                print(f"Errors: {warnings}")
                results.append({
                    'success': False,
                    'expected': test_case['expected_page'],
                    'extracted': None,
                    'match': False
                })
                
        except Exception as e:
            print(f"💥 Error: {e}")
            results.append({
                'success': False,
                'expected': test_case['expected_page'],
                'extracted': None,
                'match': False
            })
    
    scraper.close()
    
    # Summary
    print(f"\n{'='*60}")
    print("📊 RESULTS SUMMARY")
    print(f"{'='*60}")
    
    successful = len([r for r in results if r['success']])
    matching_names = len([r for r in results if r['match']])
    
    print(f"✅ Successful scrapes: {successful}/{len(test_data)}")
    print(f"🎯 Correct page names: {matching_names}/{len(test_data)}")
    
    print(f"\n📋 DETAILED RESULTS:")
    for i, result in enumerate(results, 1):
        status = "✅" if result['success'] and result['match'] else "❌"
        print(f"   {i}. {status} {result['expected']} → {result.get('extracted', 'FAILED')}")
    
    print(f"\n🌐 View results: http://192.168.1.105:8000/gallery/")
    print(f"🔧 Test collector: http://192.168.1.105:8000/")

if __name__ == '__main__':
    test_correct_urls()