#!/usr/bin/env python3
"""
Link downloaded images to database records
"""

import os
import sys
import django
import json
from pathlib import Path

sys.path.append('/root/.openclaw/workspace/facebook-ads-downloader-main')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'youtube_ads_downloader.settings')
django.setup()

from downloader.models import FacebookAd

def link_images_to_database():
    """Link downloaded image files to their database records"""
    
    print("🔗 LINKING DOWNLOADED IMAGES TO DATABASE")
    
    # Path to downloaded images
    media_path = Path('/root/.openclaw/workspace/facebook-ads-downloader-main/media/images')
    
    # Get all fixed image files
    fixed_images = list(media_path.glob('*_fixed.*'))
    print(f"📂 Found {len(fixed_images)} downloaded images")
    
    # Group by ad_id
    ad_images = {}
    for img_path in fixed_images:
        if 'test_' in img_path.name:
            continue  # Skip test images
            
        # Extract ad_id from filename (before first underscore)
        ad_id = img_path.name.split('_')[0]
        if ad_id not in ad_images:
            ad_images[ad_id] = []
        
        ad_images[ad_id].append({
            'image_path': f"images/{img_path.name}",
            'filename': img_path.name,
            'file_size': img_path.stat().st_size,
            'full_path': str(img_path)
        })
    
    print(f"📊 Images grouped by ad_id: {len(ad_images)} ads have images")
    
    # Link to database
    updated_count = 0
    
    for ad_id, images in ad_images.items():
        try:
            ad = FacebookAd.objects.filter(ad_id=ad_id).first()
            if ad:
                # Update the ad with image information
                ad.image_files = json.dumps(images)  # Store as JSON
                ad.has_images = True
                ad.media_download_status = 'completed'
                ad.download_errors = []
                ad.save()
                
                page_name = ad.page.page_name if ad.page else 'Unknown'
                print(f"✅ Linked {len(images)} images to {page_name} ({ad_id})")
                updated_count += 1
            else:
                print(f"❌ No database record found for ad_id: {ad_id}")
                
        except Exception as e:
            print(f"❌ Error linking {ad_id}: {e}")
    
    print(f"\n📊 RESULTS:")
    print(f"✅ Updated: {updated_count} ads with image links")
    print(f"📁 Total images linked: {sum(len(imgs) for imgs in ad_images.values())}")
    
    # Verify the links work
    print(f"\n🔍 VERIFICATION:")
    ads = FacebookAd.objects.filter(has_images=True)
    for ad in ads:
        page_name = ad.page.page_name if ad.page else 'Unknown'
        image_data = json.loads(ad.image_files) if ad.image_files else []
        print(f"✅ {page_name}: {len(image_data)} images linked")

if __name__ == "__main__":
    link_images_to_database()