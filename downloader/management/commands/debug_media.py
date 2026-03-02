from django.core.management.base import BaseCommand
from django.conf import settings
from downloader.models import FacebookAd, FacebookPage
import os

class Command(BaseCommand):
    help = 'Debug media file issues and display detailed info'

    def handle(self, *args, **options):
        self.stdout.write(self.style.SUCCESS('🔍 SWIPEFILE MEDIA DEBUG REPORT'))
        self.stdout.write('=' * 50)
        
        # Check Django settings
        media_root = getattr(settings, 'MEDIA_ROOT', 'NOT SET')
        media_url = getattr(settings, 'MEDIA_URL', 'NOT SET')
        
        self.stdout.write(f'📁 MEDIA_ROOT: {media_root}')
        self.stdout.write(f'🌐 MEDIA_URL: {media_url}')
        
        # Check if media directory exists
        if media_root != 'NOT SET':
            if os.path.exists(media_root):
                self.stdout.write(self.style.SUCCESS(f'✅ Media directory exists'))
                
                # List subdirectories
                subdirs = ['videos', 'images', 'thumbnails']
                for subdir in subdirs:
                    subdir_path = os.path.join(media_root, subdir)
                    if os.path.exists(subdir_path):
                        files_count = len(os.listdir(subdir_path))
                        self.stdout.write(f'📂 {subdir}: {files_count} files')
                    else:
                        self.stdout.write(self.style.WARNING(f'❌ {subdir}: Directory missing'))
            else:
                self.stdout.write(self.style.ERROR(f'❌ Media directory does NOT exist'))
        
        self.stdout.write('\n' + '=' * 50)
        
        # Check database records
        total_ads = FacebookAd.objects.count()
        ads_with_video = FacebookAd.objects.filter(has_video=True).count()
        ads_with_images = FacebookAd.objects.filter(has_images=True).count()
        
        self.stdout.write(f'📊 DATABASE STATS:')
        self.stdout.write(f'   Total Ads: {total_ads}')
        self.stdout.write(f'   With Video: {ads_with_video}')
        self.stdout.write(f'   With Images: {ads_with_images}')
        
        # Check recent ads for specific issues
        recent_ads = FacebookAd.objects.all()[:5]
        
        self.stdout.write(f'\n🔍 RECENT ADS ANALYSIS:')
        for i, ad in enumerate(recent_ads, 1):
            self.stdout.write(f'\n--- Ad {i}: {ad.ad_id} ---')
            self.stdout.write(f'Page: {ad.page.page_name}')
            self.stdout.write(f'Has Video: {ad.has_video}')
            self.stdout.write(f'Has Images: {ad.has_images}')
            self.stdout.write(f'Video File Path: {ad.video_file_path or "None"}')
            self.stdout.write(f'Image Files Count: {len(ad.image_files)}')
            self.stdout.write(f'Download Status: {ad.media_download_status}')
            
            # Check URLs
            self.stdout.write(f'Video URL: {ad.video_file_url or "None"}')
            self.stdout.write(f'Primary Thumbnail URL: {ad.primary_thumbnail_url or "None"}')
            self.stdout.write(f'First Image URL: {ad.first_image_url or "None"}')
            
            # Check if files exist
            missing_files = ad.verify_media_files_exist()
            if missing_files:
                self.stdout.write(self.style.WARNING(f'❌ Missing Files: {missing_files}'))
            else:
                self.stdout.write(self.style.SUCCESS(f'✅ All files exist'))
            
            if ad.download_errors:
                self.stdout.write(self.style.ERROR(f'Errors: {ad.download_errors}'))
        
        self.stdout.write('\n' + '=' * 50)
        self.stdout.write(self.style.SUCCESS('🎯 DEBUG COMPLETE'))
        
        # Recommendations
        self.stdout.write('\n📋 RECOMMENDATIONS:')
        if media_root == 'NOT SET':
            self.stdout.write('• Add MEDIA_ROOT and MEDIA_URL to settings.py')
        
        if media_root != 'NOT SET' and not os.path.exists(media_root):
            self.stdout.write(f'• Create media directory: mkdir -p {media_root}')
        
        ads_with_missing_files = 0
        for ad in FacebookAd.objects.all():
            if ad.verify_media_files_exist():
                ads_with_missing_files += 1
        
        if ads_with_missing_files > 0:
            self.stdout.write(f'• {ads_with_missing_files} ads have missing media files')
            self.stdout.write('• Consider re-downloading media for these ads')