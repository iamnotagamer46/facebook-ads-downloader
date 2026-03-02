#!/usr/bin/env python3
"""
Fixed Media Downloader - Uses original URLs without modification
"""

import os
import sys
import requests
import hashlib
from pathlib import Path
from PIL import Image
import subprocess

class FixedMediaDownloader:
    """Media downloader that doesn't break URLs"""
    
    def __init__(self, base_path="/root/.openclaw/workspace/facebook-ads-downloader-main/media"):
        self.base_path = Path(base_path)
        self.base_path.mkdir(parents=True, exist_ok=True)
        
        (self.base_path / "videos").mkdir(exist_ok=True)
        (self.base_path / "images").mkdir(exist_ok=True)
        (self.base_path / "thumbnails").mkdir(exist_ok=True)
    
    def download_images_fixed(self, image_urls, ad_id):
        """Download images using original URLs (no modifications)"""
        downloaded_images = []
        errors = []
        
        print(f"🎯 Fixed downloader: Processing {len(image_urls)} images")
        
        for i, image_url in enumerate(image_urls[:5]):  # Limit to 5 images
            try:
                print(f"   📷 Downloading image {i+1}: {image_url[:60]}...")
                
                # Simple, reliable headers
                headers = {
                    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
                    'Accept': 'image/webp,image/apng,image/*,*/*;q=0.8',
                    'Accept-Language': 'en-US,en;q=0.9',
                }
                
                # Download with NO URL modifications
                response = requests.get(image_url, headers=headers, timeout=30)
                response.raise_for_status()
                
                if len(response.content) < 500:
                    errors.append(f"Image {i+1}: File too small ({len(response.content)} bytes)")
                    continue
                
                # Generate filename
                file_hash = hashlib.md5(image_url.encode()).hexdigest()[:8]
                ext = 'jpg' if 'jpg' in image_url or 'jpeg' in image_url else 'png'
                filename = f"{ad_id}_{i}_{file_hash}.{ext}"
                image_path = self.base_path / "images" / filename
                
                # Save the image
                with open(image_path, 'wb') as f:
                    f.write(response.content)
                
                # Verify it's a valid image
                try:
                    with Image.open(image_path) as img:
                        width, height = img.size
                        format_name = img.format
                        
                        # Generate thumbnail
                        thumbnail_path = self.generate_thumbnail(image_path, ad_id, i)
                        
                        downloaded_images.append({
                            'image_path': str(image_path.relative_to(self.base_path)),
                            'thumbnail_path': str(thumbnail_path.relative_to(self.base_path)) if thumbnail_path else None,
                            'width': width,
                            'height': height,
                            'format': format_name,
                            'file_size': image_path.stat().st_size,
                            'filename': filename,
                            'original_url': image_url
                        })
                        
                        print(f"   ✅ Success: {width}x{height} {format_name}, {len(response.content):,} bytes")
                        
                except Exception as img_error:
                    image_path.unlink(missing_ok=True)
                    errors.append(f"Image {i+1}: Invalid image file: {img_error}")
                    print(f"   ❌ Invalid image: {img_error}")
                    
            except Exception as e:
                errors.append(f"Image {i+1}: Download failed: {e}")
                print(f"   ❌ Download failed: {e}")
        
        return downloaded_images, errors
    
    def generate_thumbnail(self, image_path, ad_id, index):
        """Generate thumbnail for image"""
        try:
            thumbnail_filename = f"{ad_id}_img_{index}_thumb.jpg"
            thumbnail_path = self.base_path / "thumbnails" / thumbnail_filename
            
            with Image.open(image_path) as img:
                # Create thumbnail maintaining aspect ratio
                img.thumbnail((300, 300), Image.Resampling.LANCZOS)
                
                # Convert to RGB if necessary
                if img.mode in ('RGBA', 'LA', 'P'):
                    background = Image.new('RGB', img.size, (255, 255, 255))
                    if img.mode == 'P':
                        img = img.convert('RGBA')
                    background.paste(img, mask=img.split()[-1] if img.mode == 'RGBA' else None)
                    img = background
                
                img.save(thumbnail_path, 'JPEG', quality=85)
            
            return thumbnail_path
        except:
            return None

def test_fixed_downloader():
    """Test the fixed downloader with real URLs"""
    downloader = FixedMediaDownloader()
    
    # Test URLs from Forever Family Insurance
    test_urls = [
        "https://scontent-ams2-1.xx.fbcdn.net/v/t39.30808-1/451512624_122112722426371431_6236590938390272981_n.jpg?stp=dst-jpg_s148x148_tt6&_nc_cat=107&ccb=1-7&_nc_sid=418b77&_nc_ohc=aKl8ancXUv4Q7kNvwHkqJ2_&_nc_oc=Adk-JrwcRS5GpbE8JI8QEFR14swL2aKtq5NMTAPM3VVv5yQ7XDUNhy-pYThpIfk3xwo&_nc_zt=24&_nc_ht=scontent-ams2-1.xx&_nc_gid=e_pznXvzm02xVfyFGRnDmA&oh=00_AfuEArAXUjH9-lTxMP0oZDqrafq_wWlpLQjGubkWWEebQw&oe=698E3F29",
        "https://scontent-ams2-1.xx.fbcdn.net/v/t39.35426-6/549601709_1319594896532038_6298525041764639708_n.jpg?stp=dst-jpg_s600x600_tt6&_nc_cat=108&ccb=1-7&_nc_sid=c53f8f&_nc_ohc=vhRpm-7mLQsQ7kNvwEof0jv&_nc_oc=AdkE93t0n319QYCX9yIe0n2-W71-_XDI4D3P1qtXSvc03myBOlS5wF29TfVu-OP3vPA&_nc_zt=14&_nc_ht=scontent-ams2-1.xx&_nc_gid=e_pznXvzm02xVfyFGRnDmA&oh=00_AfuW-Sznal9SLHkE-t6QU-44wPw1HEWupJfzZSi3LSN-XQ&oe=698E5235"
    ]
    
    print("🧪 Testing Fixed Media Downloader")
    result_images, result_errors = downloader.download_images_fixed(test_urls, "test_forever_fixed")
    
    print(f"\n📊 RESULTS:")
    print(f"✅ Downloaded: {len(result_images)} images")
    print(f"❌ Errors: {len(result_errors)}")
    
    for img in result_images:
        print(f"✅ {img['filename']}: {img['width']}x{img['height']} ({img['file_size']:,} bytes)")
    
    for error in result_errors:
        print(f"❌ {error}")

if __name__ == "__main__":
    test_fixed_downloader()