from django.http import HttpResponse
from .models import FacebookAd

def simple_links_test(request):
    """Simple view to show links without complex template"""
    
    html = """
    <html>
    <head><title>Simple Links Test</title></head>
    <body>
    <h1>🔗 Links Test - Raw Data</h1>
    <p><strong>This bypasses templates completely to show raw data</strong></p>
    """
    
    ads = FacebookAd.objects.filter(ad_id__in=['1367051991218877', '2217109615428864', '766376522816153'])
    
    for ad in ads:
        html += f"""
        <div style="border: 2px solid #333; margin: 20px; padding: 20px;">
            <h2>📄 {ad.page.page_name}</h2>
            <p><strong>Button Text:</strong> '{ad.button_text}'</p>
            <p><strong>Destination URL:</strong> {ad.destination_url}</p>
            <p><strong>Has Data:</strong> {bool(ad.button_text or ad.destination_url)}</p>
            
            <!-- Actual buttons that should work -->
            <div style="margin: 15px 0; padding: 10px; background: #f0f0f0;">
                <h3>Buttons (should work):</h3>
        """
        
        if ad.button_text:
            html += f'<a href="{ad.destination_url}" target="_blank" style="background: #4267B2; color: white; padding: 10px 15px; text-decoration: none; margin: 5px;">{ad.button_text}</a>'
        
        if ad.destination_url:
            html += f'<br><a href="{ad.destination_url}" target="_blank" style="color: #4267B2; margin: 5px;">🔗 {ad.destination_url}</a>'
        
        html += """
            </div>
        </div>
        """
    
    html += """
    <p><a href="/gallery/">← Back to Gallery</a></p>
    </body>
    </html>
    """
    
    return HttpResponse(html)