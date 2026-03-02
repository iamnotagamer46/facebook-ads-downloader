from django.db import models
from django.utils import timezone
import json

class FacebookPage(models.Model):
    """Store Facebook page information"""
    page_id = models.CharField(max_length=100, unique=True)
    page_name = models.CharField(max_length=255)
    page_url = models.URLField()
    is_verified = models.BooleanField(default=False)
    category = models.CharField(max_length=100, blank=True)
    country = models.CharField(max_length=50, blank=True)
    
    # Page logo/profile picture
    page_logo_url = models.URLField(blank=True)  # Original Facebook URL
    page_logo_path = models.CharField(max_length=500, blank=True)  # Local downloaded file
    
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.page_name} ({'✓' if self.is_verified else ''})"
    
    @property
    def logo_url(self):
        """Get page logo URL - prefer local, fallback to Facebook"""
        if self.page_logo_path:
            return f"/media/{self.page_logo_path}"
        elif self.page_logo_url:
            return self.page_logo_url
        return None

class FacebookAd(models.Model):
    """Store comprehensive Facebook ad data for swipe file system"""
    
    # Basic ad info
    ad_id = models.CharField(max_length=100, unique=True)
    ad_url = models.URLField()
    page = models.ForeignKey(FacebookPage, on_delete=models.CASCADE, related_name='ads')
    
    # Performance metrics
    impressions_min = models.BigIntegerField(null=True, blank=True)
    impressions_max = models.BigIntegerField(null=True, blank=True)
    impressions_estimate = models.BigIntegerField(null=True, blank=True)  # Average of min/max
    reach_min = models.BigIntegerField(null=True, blank=True)
    reach_max = models.BigIntegerField(null=True, blank=True)
    
    # Ad creative content
    ad_text = models.TextField(blank=True)
    headline = models.CharField(max_length=500, blank=True)
    description = models.TextField(blank=True)
    call_to_action = models.CharField(max_length=100, blank=True)
    
    # Links and destinations
    destination_url = models.URLField(blank=True)  # Where the ad links to
    button_text = models.CharField(max_length=200, blank=True)  # CTA button text
    button_link = models.URLField(blank=True)  # CTA button URL
    
    # Additional ad intelligence
    ad_copy_variations = models.IntegerField(default=1)  # Number of ad copies running
    page_name_full = models.CharField(max_length=300, blank=True)  # Full extracted page name
    domain_advertised = models.CharField(max_length=200, blank=True)  # Domain being promoted
    
    # Media assets - URLs (original sources)
    has_video = models.BooleanField(default=False)
    video_url = models.URLField(blank=True)
    has_images = models.BooleanField(default=False)
    image_urls = models.JSONField(default=list)  # Store multiple image URLs
    
    # Media assets - Local files (HD downloads)
    video_file_path = models.CharField(max_length=500, blank=True)
    video_thumbnail_path = models.CharField(max_length=500, blank=True)
    video_file_size = models.BigIntegerField(null=True, blank=True)
    
    image_files = models.JSONField(default=list)  # Store downloaded image file info
    primary_thumbnail_path = models.CharField(max_length=500, blank=True)
    primary_thumbnail_url = models.URLField(blank=True)  # Can be local or Facebook URL
    
    # Download status
    media_download_status = models.CharField(max_length=20, default='pending')  # pending, completed, failed
    download_errors = models.JSONField(default=list)
    
    # Ad metadata
    ad_start_date = models.DateField(null=True, blank=True)
    ad_end_date = models.DateField(null=True, blank=True)
    is_active = models.BooleanField(default=True)
    languages = models.JSONField(default=list)
    regions = models.JSONField(default=list)
    
    # Quality flags and warnings
    is_low_impression = models.BooleanField(default=False)
    quality_score = models.IntegerField(default=0)  # 0-100 quality rating
    is_premium = models.BooleanField(default=False)  # High-quality ads worth studying
    
    # System fields
    collected_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    collection_notes = models.TextField(blank=True)
    
    # Tags for organization
    tags = models.JSONField(default=list)  # Custom tags for categorization
    vertical = models.CharField(max_length=100, blank=True)  # ecommerce, insurance, etc.
    
    class Meta:
        ordering = ['-collected_at']
        indexes = [
            models.Index(fields=['impressions_estimate']),
            models.Index(fields=['vertical']),
            models.Index(fields=['is_premium']),
            models.Index(fields=['collected_at']),
        ]
    
    def __str__(self):
        return f"{self.page.page_name} - {self.ad_id[:8]}..."
    
    @property
    def impression_range_text(self):
        """Human readable impression range"""
        if self.impressions_min and self.impressions_max:
            if self.impressions_min == self.impressions_max:
                return f"{self.impressions_min:,}"
            return f"{self.impressions_min:,} - {self.impressions_max:,}"
        return "Unknown"
    
    @property
    def is_high_performer(self):
        """Check if ad has high performance metrics"""
        return (self.impressions_estimate or 0) > 100000  # 100K+ impressions
    
    @property
    def needs_low_impression_warning(self):
        """Check if ad should trigger low impression warning"""
        threshold = 10000  # 10K impressions minimum
        return (self.impressions_estimate or 0) < threshold
    
    def calculate_quality_score(self):
        """Calculate quality score based on multiple factors"""
        score = 0
        
        # Impression scoring (0-40 points)
        if self.impressions_estimate:
            if self.impressions_estimate > 1000000:  # 1M+
                score += 40
            elif self.impressions_estimate > 100000:  # 100K+
                score += 30
            elif self.impressions_estimate > 50000:   # 50K+
                score += 20
            elif self.impressions_estimate > 10000:   # 10K+
                score += 10
        
        # Content completeness (0-30 points)
        if self.ad_text: score += 10
        if self.headline: score += 10
        if self.has_video or self.has_images: score += 10
        
        # Freshness (0-20 points)
        if self.is_active: score += 20
        
        # Page verification (0-10 points)
        if self.page.is_verified: score += 10
        
        self.quality_score = score
        return score
    
    def add_tag(self, tag):
        """Add a tag to the ad"""
        if tag not in self.tags:
            self.tags.append(tag)
            self.save()
    
    def set_as_premium(self, reason=""):
        """Mark ad as premium quality"""
        self.is_premium = True
        if reason:
            self.collection_notes = f"Premium: {reason}\n{self.collection_notes}"
        self.save()
    
    @property
    def video_file_url(self):
        """Get URL for locally stored video file"""
        if self.video_file_path:
            return f"/media/{self.video_file_path}"
        return None
    
    @property
    def video_thumbnail_url(self):
        """Get URL for video thumbnail"""
        if self.video_thumbnail_path:
            return f"/media/{self.video_thumbnail_path}"
        return None
    
    @property 
    def primary_thumbnail_url_display(self):
        """Get URL for primary thumbnail (video or first image) for display"""
        # 1. Check if we have a manually set primary thumbnail URL
        if hasattr(self, 'primary_thumbnail_url') and self.primary_thumbnail_url:
            return self.primary_thumbnail_url
            
        # 2. Check for local thumbnail path
        if self.primary_thumbnail_path:
            return f"/media/{self.primary_thumbnail_path}"
            
        # 3. Fallback to first image
        if self.image_files:
            first_img = self.image_files[0]
            # Return local file if downloaded successfully
            if first_img.get('image_path'):
                return f"/media/{first_img['image_path']}"
            # Fallback to original Facebook URL if download failed
            elif first_img.get('original_url'):
                return first_img['original_url']
                
        # 4. Final fallback to original image URLs
        if self.image_urls:
            return self.image_urls[0]
        return None
    
    @property
    def downloaded_image_urls(self):
        """Get URLs for all downloaded images"""
        urls = []
        for img_data in self.image_files:
            if img_data.get('image_path'):
                urls.append(f"/media/{img_data['image_path']}")
        return urls
    
    @property
    def first_image_url(self):
        """Get URL for first downloaded image or original Facebook URL"""
        if self.image_files:
            first_img = self.image_files[0]
            # Return local file if downloaded successfully
            if first_img.get('image_path'):
                return f"/media/{first_img['image_path']}"
            # Fallback to original Facebook URL if download failed
            elif first_img.get('original_url'):
                return first_img['original_url']
        # Fallback to original image URLs if available
        if self.image_urls:
            return self.image_urls[0]
        return None
    
    @property
    def media_summary(self):
        """Get summary of available media"""
        summary = []
        if self.has_video and self.video_file_path:
            size_mb = self.video_file_size / 1024 / 1024 if self.video_file_size else 0
            summary.append(f"📹 Video ({size_mb:.1f}MB)")
        
        if self.image_files:
            total_size = sum(img.get('file_size', 0) for img in self.image_files)
            size_mb = total_size / 1024 / 1024
            summary.append(f"🖼️ {len(self.image_files)} Images ({size_mb:.1f}MB)")
        
        return " | ".join(summary) if summary else "No media downloaded"
    
    def mark_download_completed(self):
        """Mark media download as completed"""
        self.media_download_status = 'completed'
        self.save()
    
    def mark_download_failed(self, errors):
        """Mark media download as failed with errors"""
        self.media_download_status = 'failed'
        self.download_errors = errors if isinstance(errors, list) else [str(errors)]
        self.save()
    
    def verify_media_files_exist(self):
        """Check if downloaded media files actually exist on disk"""
        import os
        from django.conf import settings
        
        missing_files = []
        media_root = getattr(settings, 'MEDIA_ROOT', '')
        
        # Check video file
        if self.video_file_path:
            video_full_path = os.path.join(media_root, self.video_file_path)
            if not os.path.exists(video_full_path):
                missing_files.append(f"Video: {self.video_file_path}")
        
        # Check image files
        for img_data in self.image_files:
            if img_data.get('image_path'):
                img_full_path = os.path.join(media_root, img_data['image_path'])
                if not os.path.exists(img_full_path):
                    missing_files.append(f"Image: {img_data['image_path']}")
        
        return missing_files

class AdCollection(models.Model):
    """Collections/folders for organizing ads"""
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    ads = models.ManyToManyField(FacebookAd, related_name='collections')
    created_at = models.DateTimeField(auto_now_add=True)
    is_public = models.BooleanField(default=False)
    
    def __str__(self):
        return self.name

class CollectionStats(models.Model):
    """Daily stats for tracking collection growth"""
    date = models.DateField(default=timezone.now)
    ads_collected = models.IntegerField(default=0)
    premium_ads = models.IntegerField(default=0)
    total_impressions = models.BigIntegerField(default=0)
    unique_pages = models.IntegerField(default=0)
    
    class Meta:
        unique_together = ['date']
        ordering = ['-date']