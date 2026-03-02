#!/usr/bin/env python3
"""
Database Cleanup Script - Fix bad data in existing ads
"""

import os
import sys
import django

# Setup Django environment
sys.path.append('/root/.openclaw/workspace/facebook-ads-downloader-main')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'youtube_ads_downloader.settings')
django.setup()

from downloader.models import FacebookAd, FacebookPage

def fix_database_data():
    """Fix bad data in the database"""
    
    print("🔧 **DATABASE CLEANUP AND FIX**")
    print("=" * 50)
    
    # Get all ads
    ads = FacebookAd.objects.all()
    total_ads = ads.count()
    
    print(f"📊 **Found {total_ads} ads to check**\n")
    
    # Track fixes
    fixes_applied = {
        'bad_page_names': 0,
        'sponsored_headlines': 0,
        'sponsored_descriptions': 0,
        'empty_page_logos': 0,
        'generic_page_names': 0
    }
    
    for ad in ads:
        print(f"🔍 **Checking Ad #{ad.id}**")
        updated = False
        
        # Fix bad page names
        if ad.page and ad.page.page_name in ['View search tips.', 'View search tips', 'Sponsored', '']:
            print(f"   ❌ Bad page name: '{ad.page.page_name}'")
            
            # Try to extract a better name from ad content
            if ad.ad_text and len(ad.ad_text) > 10:
                # Look for brand indicators in ad text
                import re
                
                # Look for quoted brand names or company names
                brand_patterns = [
                    r'"([^"]+)"',  # Quoted text
                    r'([A-Z][a-zA-Z]+(?:\s+[A-Z][a-zA-Z]+)*)',  # Title case words
                ]
                
                for pattern in brand_patterns:
                    matches = re.findall(pattern, ad.ad_text)
                    if matches:
                        potential_brand = matches[0].strip()
                        if len(potential_brand) < 30 and not any(skip in potential_brand.lower() for skip in ['fantastic', 'product', 'calms', 'overwhelmed']):
                            ad.page.page_name = potential_brand
                            ad.page.save()
                            print(f"   ✅ Updated page name to: '{potential_brand}'")
                            fixes_applied['bad_page_names'] += 1
                            updated = True
                            break
            
            if not updated:
                ad.page.page_name = "Unknown Brand"
                ad.page.save()
                print(f"   ✅ Set page name to 'Unknown Brand'")
                fixes_applied['generic_page_names'] += 1
                updated = True
        
        # Fix "Sponsored" headlines
        if ad.headline == "Sponsored":
            print(f"   ❌ Generic headline: '{ad.headline}'")
            
            # Try to extract headline from ad text
            if ad.ad_text:
                lines = ad.ad_text.split('\n')
                for line in lines:
                    line = line.strip()
                    if line and len(line) < 100 and not line.startswith('⭐') and '"' in line:
                        ad.headline = line
                        ad.save()
                        print(f"   ✅ Updated headline to: '{line[:50]}...'")
                        fixes_applied['sponsored_headlines'] += 1
                        updated = True
                        break
            
            if not updated and ad.headline == "Sponsored":
                ad.headline = ""
                ad.save()
                print(f"   ✅ Cleared generic headline")
                fixes_applied['sponsored_headlines'] += 1
                updated = True
        
        # Fix "Sponsored" descriptions
        if ad.description == "Sponsored":
            print(f"   ❌ Generic description: '{ad.description}'")
            
            # Try to extract description from ad text
            if ad.ad_text:
                lines = ad.ad_text.split('\n')
                for line in lines:
                    line = line.strip()
                    if line and 20 < len(line) < 200 and any(keyword in line.lower() for keyword in ['free', 'shipping', 'delivery', 'product', 'energy']):
                        ad.description = line
                        ad.save()
                        print(f"   ✅ Updated description to: '{line[:50]}...'")
                        fixes_applied['sponsored_descriptions'] += 1
                        updated = True
                        break
            
            if not updated and ad.description == "Sponsored":
                ad.description = ""
                ad.save()
                print(f"   ✅ Cleared generic description")
                fixes_applied['sponsored_descriptions'] += 1
                updated = True
        
        # Check for missing page logos
        if ad.page and not ad.page.page_logo_url:
            print(f"   ⚠️  Missing page logo for '{ad.page.page_name}'")
            fixes_applied['empty_page_logos'] += 1
        
        if updated:
            print(f"   ✅ **Ad #{ad.id} updated**")
        else:
            print(f"   ✅ **Ad #{ad.id} looks good**")
        
        print()  # Empty line for readability
    
    # Summary
    print("🎉 **CLEANUP COMPLETED**")
    print("=" * 50)
    print(f"📊 **Summary of fixes:**")
    print(f"   • Bad page names fixed: {fixes_applied['bad_page_names']}")
    print(f"   • Generic page names set: {fixes_applied['generic_page_names']}")
    print(f"   • Sponsored headlines fixed: {fixes_applied['sponsored_headlines']}")
    print(f"   • Sponsored descriptions fixed: {fixes_applied['sponsored_descriptions']}")
    print(f"   • Missing page logos found: {fixes_applied['empty_page_logos']}")
    
    total_fixes = sum(fixes_applied.values()) - fixes_applied['empty_page_logos']
    print(f"\\n🔧 **Total fixes applied: {total_fixes}**")
    
    # Show sample of cleaned data
    print("\\n📋 **Sample of cleaned data:**")
    cleaned_ads = FacebookAd.objects.all()[:3]
    for ad in cleaned_ads:
        print(f"\\nAd #{ad.id}:")
        print(f"  • Page Name: {ad.page.page_name if ad.page else 'No page'}")
        print(f"  • Logo: {'✅ Yes' if ad.page and ad.page.page_logo_url else '❌ No'}")
        print(f"  • Headline: {ad.headline[:50] if ad.headline else 'No headline'}...")
        print(f"  • Description: {ad.description[:50] if ad.description else 'No description'}...")
        print(f"  • Ad Text: {ad.ad_text[:50] if ad.ad_text else 'No ad text'}...")

if __name__ == "__main__":
    fix_database_data()