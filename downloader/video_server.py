"""
Fixed Video Server - Proper HTTP range support for video streaming
"""

import os
import re
from django.http import HttpResponse, HttpResponseNotFound, Http404, FileResponse
from django.views.decorators.csrf import csrf_exempt
from pathlib import Path

class VideoStreamingResponse(HttpResponse):
    def __init__(self, file_path, request, content_type='video/mp4'):
        self.file_path = file_path
        self.request = request
        self.file_size = os.path.getsize(file_path)
        
        # Parse Range header
        range_header = request.META.get('HTTP_RANGE', None)
        if range_header:
            range_match = re.search(r'bytes=(\d+)-(\d*)', range_header)
            if range_match:
                start = int(range_match.group(1))
                end = range_match.group(2)
                end = int(end) if end else self.file_size - 1
                end = min(end, self.file_size - 1)
                
                # Initialize response for partial content
                super().__init__(
                    self._generate_streaming_content(start, end),
                    status=206,  # Partial Content
                    content_type=content_type
                )
                
                # Set headers for range response
                self['Content-Range'] = f'bytes {start}-{end}/{self.file_size}'
                self['Content-Length'] = str(end - start + 1)
                self['Accept-Ranges'] = 'bytes'
            else:
                # Full file response
                super().__init__(
                    self._generate_streaming_content(0, self.file_size - 1),
                    content_type=content_type
                )
                self['Content-Length'] = str(self.file_size)
        else:
            # Full file response
            super().__init__(
                self._generate_streaming_content(0, self.file_size - 1),
                content_type=content_type
            )
            self['Content-Length'] = str(self.file_size)
        
        # Set additional headers
        self['Accept-Ranges'] = 'bytes'
        self['Cache-Control'] = 'public, max-age=3600'
    
    def _generate_streaming_content(self, start, end):
        """Generate streaming content for the specified range"""
        chunk_size = 8192  # 8KB chunks
        
        with open(self.file_path, 'rb') as f:
            f.seek(start)
            remaining = end - start + 1
            
            while remaining > 0:
                chunk = f.read(min(chunk_size, remaining))
                if not chunk:
                    break
                remaining -= len(chunk)
                yield chunk

@csrf_exempt
def serve_video_streaming(request, file_path):
    """Serve video files with proper streaming support"""
    
    try:
        # Build full path
        media_root = Path("/root/.openclaw/workspace/facebook-ads-downloader-main/media")
        file_full_path = media_root / file_path
        
        # Security check: ensure file is within media directory
        if not str(file_full_path.resolve()).startswith(str(media_root.resolve())):
            raise Http404("File not found")
        
        if not file_full_path.exists():
            raise Http404("File not found")
        
        # Check if it's a video file
        if file_path.lower().endswith(('.mp4', '.mov', '.avi', '.webm')):
            return VideoStreamingResponse(str(file_full_path), request, 'video/mp4')
        else:
            # For non-video files, use simple serving
            with open(file_full_path, 'rb') as f:
                response = FileResponse(
                    f, 
                    content_type='application/octet-stream',
                    as_attachment=False
                )
                return response
                
    except Exception as e:
        raise Http404(f"File not found: {e}")

def serve_media_fixed(request, file_path):
    """Enhanced media serving with proper video support"""
    from pathlib import Path
    import mimetypes
    
    try:
        media_root = Path("/root/.openclaw/workspace/facebook-ads-downloader-main/media")
        file_full_path = media_root / file_path
        
        # Security check
        if not str(file_full_path.resolve()).startswith(str(media_root.resolve())):
            raise Http404("File not found")
        
        if not file_full_path.exists():
            raise Http404("File not found")
        
        # For video files, use streaming response
        if file_path.lower().endswith(('.mp4', '.mov', '.avi', '.webm')):
            return VideoStreamingResponse(str(file_full_path), request, 'video/mp4')
        
        # For other files, determine content type and serve normally
        content_type, _ = mimetypes.guess_type(str(file_full_path))
        if not content_type:
            if file_path.lower().endswith(('.jpg', '.jpeg')):
                content_type = 'image/jpeg'
            elif file_path.lower().endswith('.png'):
                content_type = 'image/png'
            elif file_path.lower().endswith('.webp'):
                content_type = 'image/webp'
            else:
                content_type = 'application/octet-stream'
        
        # Serve non-video files
        return FileResponse(
            open(file_full_path, 'rb'),
            content_type=content_type,
            as_attachment=False
        )
        
    except Exception as e:
        raise Http404("File not found")