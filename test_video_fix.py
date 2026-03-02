#!/usr/bin/env python3
"""
Test video serving fix
"""

import requests

def test_video_serving():
    print("🎬 **Testing Fixed Video Serving**")
    print("=" * 50)
    
    video_url = "http://127.0.0.1:8000/media/videos/09bedc7552d7_video.mp4"
    
    # Test 1: Full file request
    print("1. **Full File Request:**")
    response = requests.head(video_url)
    print(f"   Status Code: {response.status_code}")
    print(f"   Content-Type: {response.headers.get('Content-Type')}")
    print(f"   Content-Length: {response.headers.get('Content-Length')}")
    print(f"   Accept-Ranges: {response.headers.get('Accept-Ranges')}")
    
    if response.status_code == 200 and response.headers.get('Accept-Ranges') == 'bytes':
        print("   ✅ Full request works with range support")
    else:
        print("   ❌ Issue with full request")
    
    # Test 2: Range request (first 1KB)
    print("\\n2. **Range Request Test:**")
    headers = {'Range': 'bytes=0-1023'}
    response = requests.head(video_url, headers=headers)
    print(f"   Status Code: {response.status_code}")
    print(f"   Content-Range: {response.headers.get('Content-Range')}")
    print(f"   Content-Length: {response.headers.get('Content-Length')}")
    
    if response.status_code == 206 and 'bytes 0-1023/' in response.headers.get('Content-Range', ''):
        print("   ✅ Range requests work correctly")
    else:
        print("   ❌ Issue with range requests")
    
    # Test 3: Gallery page has correct video URLs
    print("\\n3. **Gallery Video URLs Test:**")
    gallery_response = requests.get("http://127.0.0.1:8000/gallery/")
    if gallery_response.status_code == 200:
        gallery_content = gallery_response.text
        if 'videos/09bedc7552d7_video.mp4' in gallery_content:
            print("   ✅ Gallery contains correct video paths")
        else:
            print("   ❌ Gallery missing video paths")
            
        if 'media/media/' not in gallery_content:
            print("   ✅ No double media/ paths found")
        else:
            print("   ❌ Still has double media/ paths")
    else:
        print(f"   ❌ Gallery failed to load: {gallery_response.status_code}")
    
    print("\\n🎯 **Video Fix Test Complete!**")
    print("\\nℹ️ **Browser Instructions:**")
    print("   1. Go to: http://192.168.1.105:8000/gallery/")
    print("   2. Find the Nutrition Geeks ad")
    print("   3. Click the ▶ play button or video thumbnail")
    print("   4. Video should now play without errors!")

if __name__ == "__main__":
    test_video_serving()