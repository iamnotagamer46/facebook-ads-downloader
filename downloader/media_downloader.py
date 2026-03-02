import os
import requests
from urllib.parse import urlparse, parse_qs
import hashlib
import uuid
from PIL import Image
import subprocess
import tempfile
from pathlib import Path

class MediaDownloader:
    """Enhanced media downloader for HD images and videos"""
    
    def __init__(self, base_path="/root/.openclaw/workspace/facebook-ads-downloader-main/media"):
        self.base_path = Path(base_path)
        self.base_path.mkdir(parents=True, exist_ok=True)
        
        # Create subdirectories
        (self.base_path / "videos").mkdir(exist_ok=True)
        (self.base_path / "images").mkdir(exist_ok=True)
        (self.base_path / "thumbnails").mkdir(exist_ok=True)
        
    def download_video_hd(self, video_url, ad_id):
        """Download video in highest available quality with enhanced HD URL manipulation"""
        try:
            if not video_url:
                return None, "No video URL provided"
            
            # Try to enhance video URL for higher quality
            enhanced_url = self.enhance_video_quality_url(video_url)
            
            # Generate unique filename
            file_hash = hashlib.md5(enhanced_url.encode()).hexdigest()[:8]
            filename = f"{ad_id}_{file_hash}.mp4"
            video_path = self.base_path / "videos" / filename
            
            # Download the video with enhanced Facebook-compatible headers
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
                'Referer': 'https://www.facebook.com/',
                'Accept': '*/*',
                'Accept-Language': 'en-US,en;q=0.9',
                'Accept-Encoding': 'gzip, deflate, br',
                'Connection': 'keep-alive'
            }
            
            session = requests.Session()
            session.headers.update(headers)
            
            response = session.get(enhanced_url, stream=True, timeout=30)
            response.raise_for_status()
            
            with open(video_path, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    f.write(chunk)
            
            # Verify the video file
            if video_path.stat().st_size < 1000:  # Less than 1KB probably means failed download
                video_path.unlink(missing_ok=True)
                return None, "Downloaded video file is too small"
            
            # Generate thumbnail
            thumbnail_path = self.generate_video_thumbnail(video_path, ad_id)
            
            return {
                'video_path': str(video_path.relative_to(self.base_path)),
                'thumbnail_path': str(thumbnail_path.relative_to(self.base_path)) if thumbnail_path else None,
                'file_size': video_path.stat().st_size,
                'filename': filename
            }, None
            
        except Exception as e:
            return None, f"Video download failed: {e}"
    
    def enhance_video_quality_url(self, video_url):
        """Try to enhance video URL for better quality"""
        try:
            # Facebook video URL patterns for higher quality
            enhanced_url = video_url
            
            # Replace SD quality indicators with HD ones
            quality_replacements = [
                ('_low', '_hd'),
                ('_sd', '_hd'), 
                ('240p', '720p'),
                ('360p', '720p'),
                ('480p', '720p'),
                ('bytestart=0', ''),  # Remove byte limiting
            ]
            
            for old_quality, new_quality in quality_replacements:
                if old_quality in enhanced_url:
                    enhanced_url = enhanced_url.replace(old_quality, new_quality)
            
            # Try to request HD version by modifying Facebook URL parameters
            if 'scontent' in enhanced_url and 'fbcdn.net' in enhanced_url:
                # Remove quality limiting parameters
                import re
                enhanced_url = re.sub(r'&bytestart=\d+', '', enhanced_url)
                enhanced_url = re.sub(r'&byteend=\d+', '', enhanced_url)
                
                # Try to add HD quality parameters
                if '?' in enhanced_url:
                    enhanced_url += '&quality=hd'
                else:
                    enhanced_url += '?quality=hd'
            
            print(f"   🎬 Enhanced video URL for HD quality")
            return enhanced_url
            
        except Exception as e:
            print(f"   ⚠️ URL enhancement failed: {e}")
            return video_url
    
    def download_images_hd(self, image_urls, ad_id):
        """Download multiple images in HD quality"""
        downloaded_images = []
        errors = []
        
        for i, image_url in enumerate(image_urls[:5]):  # Limit to 5 images max
            try:
                result, error = self.download_single_image(image_url, ad_id, i)
                if result:
                    downloaded_images.append(result)
                else:
                    errors.append(f"Image {i+1}: {error}")
            except Exception as e:
                errors.append(f"Image {i+1}: {e}")
        
        return downloaded_images, errors
    
    def download_single_image(self, image_url, ad_id, index=0):
        """Download single image in HD quality"""
        try:
            if not image_url:
                return None, "No image URL provided"
            
            # Enhance URL for HD quality
            hd_url = self.enhance_image_url_quality(image_url)
            
            # Generate unique filename
            file_hash = hashlib.md5(hd_url.encode()).hexdigest()[:8]
            
            # Determine file extension
            parsed_url = urlparse(hd_url)
            path_parts = parsed_url.path.split('.')
            ext = path_parts[-1] if len(path_parts) > 1 else 'jpg'
            if ext not in ['jpg', 'jpeg', 'png', 'webp']:
                ext = 'jpg'
            
            filename = f"{ad_id}_{index}_{file_hash}.{ext}"
            image_path = self.base_path / "images" / filename
            
            # Download the image with enhanced Facebook-compatible headers
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
                'Referer': 'https://www.facebook.com/',
                'Accept': 'image/webp,image/apng,image/svg+xml,image/*,*/*;q=0.8',
                'Accept-Language': 'en-US,en;q=0.9',
                'Accept-Encoding': 'gzip, deflate, br',
                'Connection': 'keep-alive',
                'Upgrade-Insecure-Requests': '1',
                'Sec-Fetch-Dest': 'image',
                'Sec-Fetch-Mode': 'no-cors',
                'Sec-Fetch-Site': 'cross-site'
            }
            
            # Add session for cookie support
            session = requests.Session()
            session.headers.update(headers)
            
            response = session.get(hd_url, timeout=30)
            response.raise_for_status()
            
            with open(image_path, 'wb') as f:
                f.write(response.content)
            
            # Verify and process the image
            if image_path.stat().st_size < 500:  # Less than 500 bytes probably means failed
                image_path.unlink(missing_ok=True)
                return None, "Downloaded image file is too small"
            
            # Process with PIL to ensure it's a valid image and get metadata
            try:
                with Image.open(image_path) as img:
                    width, height = img.size
                    format_name = img.format
                    
                    # Generate thumbnail
                    thumbnail_path = self.generate_image_thumbnail(image_path, ad_id, index)
                    
                    return {
                        'image_path': str(image_path.relative_to(self.base_path)),
                        'thumbnail_path': str(thumbnail_path.relative_to(self.base_path)) if thumbnail_path else None,
                        'width': width,
                        'height': height,
                        'format': format_name,
                        'file_size': image_path.stat().st_size,
                        'filename': filename
                    }, None
                    
            except Exception as e:
                image_path.unlink(missing_ok=True)
                return None, f"Invalid image file: {e}"
            
        except Exception as e:
            return None, f"Image download failed: {e}"
    
    def enhance_image_url_quality(self, image_url):
        """Enhance Facebook image URL to get highest quality"""
        try:
            if 'scontent' not in image_url and 'fbcdn' not in image_url:
                return image_url
            
            # Remove size restrictions from Facebook image URLs
            enhanced_url = image_url
            
            # Remove common size parameters
            size_params = ['_nc_ht', '_nc_cat', '_nc_ohc', 's', 'w', 'h']
            for param in size_params:
                if f'&{param}=' in enhanced_url:
                    parts = enhanced_url.split(f'&{param}=')
                    if len(parts) > 1:
                        next_part = parts[1].split('&')[0]
                        enhanced_url = enhanced_url.replace(f'&{param}={next_part}', '')
            
            # Try to get original size by modifying URL patterns
            if '_n.jpg' in enhanced_url:
                enhanced_url = enhanced_url.replace('_n.jpg', '_o.jpg')  # Original size
            elif '_s.jpg' in enhanced_url:
                enhanced_url = enhanced_url.replace('_s.jpg', '_o.jpg')
            elif '_a.jpg' in enhanced_url:
                enhanced_url = enhanced_url.replace('_a.jpg', '_o.jpg')
            
            # Add parameters for high quality
            if '?' in enhanced_url:
                enhanced_url += '&_nc_eui2=original'
            else:
                enhanced_url += '?_nc_eui2=original'
            
            return enhanced_url
            
        except:
            return image_url  # Return original if enhancement fails
    
    def generate_video_thumbnail(self, video_path, ad_id):
        """Generate thumbnail for video using ffmpeg"""
        try:
            thumbnail_filename = f"{ad_id}_video_thumb.jpg"
            thumbnail_path = self.base_path / "thumbnails" / thumbnail_filename
            
            # Use ffmpeg to extract thumbnail from middle of video
            cmd = [
                'ffmpeg', '-i', str(video_path), 
                '-ss', '00:00:02',  # 2 seconds in
                '-vframes', '1',
                '-q:v', '2',  # High quality
                '-y',  # Overwrite existing
                str(thumbnail_path)
            ]
            
            result = subprocess.run(cmd, capture_output=True, timeout=30)
            
            if result.returncode == 0 and thumbnail_path.exists():
                return thumbnail_path
            else:
                return None
                
        except:
            return None
    
    def generate_image_thumbnail(self, image_path, ad_id, index):
        """Generate thumbnail for image"""
        try:
            thumbnail_filename = f"{ad_id}_img_{index}_thumb.jpg"
            thumbnail_path = self.base_path / "thumbnails" / thumbnail_filename
            
            with Image.open(image_path) as img:
                # Create thumbnail maintaining aspect ratio
                img.thumbnail((300, 300), Image.Resampling.LANCZOS)
                
                # Convert to RGB if necessary (for PNG with transparency)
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
    
    def get_file_url(self, relative_path):
        """Convert relative path to URL for serving"""
        if not relative_path:
            return None
        return f"/media/{relative_path}"
    
    def cleanup_orphaned_files(self, used_files):
        """Remove files that are no longer referenced in database"""
        try:
            used_files = set(used_files)
            
            # Check videos directory
            for video_file in (self.base_path / "videos").glob("*"):
                rel_path = str(video_file.relative_to(self.base_path))
                if rel_path not in used_files:
                    video_file.unlink(missing_ok=True)
            
            # Check images directory
            for image_file in (self.base_path / "images").glob("*"):
                rel_path = str(image_file.relative_to(self.base_path))
                if rel_path not in used_files:
                    image_file.unlink(missing_ok=True)
            
            # Check thumbnails directory
            for thumb_file in (self.base_path / "thumbnails").glob("*"):
                rel_path = str(thumb_file.relative_to(self.base_path))
                if rel_path not in used_files:
                    thumb_file.unlink(missing_ok=True)
                    
        except Exception as e:
            print(f"Cleanup error: {e}")