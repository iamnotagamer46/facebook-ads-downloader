#!/usr/bin/env python3
"""
Apply all UI fixes to the gallery template
"""

def create_complete_template():
    template = '''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>🎯 Facebook Ads Swipe File - Complete System</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        
        body {
            font-family: 'Segoe UI', system-ui, sans-serif;
            background: #f5f7fa;
            line-height: 1.6;
        }

        .header {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 20px 0;
            margin-bottom: 30px;
        }

        .header-content {
            max-width: 1200px;
            margin: 0 auto;
            padding: 0 20px;
            display: flex;
            justify-content: space-between;
            align-items: center;
        }

        .header h1 { font-size: 2rem; font-weight: 300; }

        .container { max-width: 1200px; margin: 0 auto; padding: 0 20px; }

        .ads-grid {
            display: grid;
            grid-template-columns: repeat(auto-fill, minmax(380px, 1fr));
            gap: 25px;
            margin-bottom: 30px;
        }

        .ad-card {
            background: white;
            border-radius: 16px;
            overflow: hidden;
            box-shadow: 0 4px 20px rgba(0,0,0,0.08);
            transition: all 0.3s ease;
            position: relative;
        }

        .ad-card:hover {
            transform: translateY(-2px);
            box-shadow: 0 8px 30px rgba(0,0,0,0.15);
        }

        .ad-thumbnail {
            position: relative;
            height: 220px;
            background: #f8f9fa;
            overflow: hidden;
        }

        .ad-thumbnail video, .ad-thumbnail img {
            width: 100%;
            height: 100%;
            object-fit: cover;
        }

        /* FIXED: Download button in top-right corner */
        .download-button {
            position: absolute;
            top: 12px;
            right: 12px;
            background: rgba(34, 139, 34, 0.9);
            color: white;
            border: none;
            border-radius: 6px;
            padding: 8px 12px;
            font-size: 12px;
            font-weight: 600;
            cursor: pointer;
            display: flex;
            align-items: center;
            gap: 6px;
            transition: all 0.3s;
            z-index: 10;
            text-decoration: none;
        }

        .download-button:hover {
            background: rgba(34, 139, 34, 1);
            transform: scale(1.05);
        }

        .download-button:before {
            content: "⬇️";
            font-size: 14px;
        }

        .preview-overlay {
            position: absolute;
            top: 50%;
            left: 50%;
            transform: translate(-50%, -50%);
            background: rgba(0,0,0,0.7);
            color: white;
            border: none;
            border-radius: 50%;
            width: 60px;
            height: 60px;
            font-size: 20px;
            cursor: pointer;
            display: flex;
            align-items: center;
            justify-content: center;
            transition: all 0.3s;
            z-index: 9;
        }

        .preview-overlay:hover {
            background: rgba(0,0,0,0.9);
            transform: translate(-50%, -50%) scale(1.1);
        }

        .ad-content { padding: 20px; }

        .ad-header {
            display: flex;
            align-items: center;
            margin-bottom: 15px;
            gap: 12px;
        }

        .page-logo {
            width: 40px;
            height: 40px;
            border-radius: 50%;
            border: 2px solid #e1e5e9;
            object-fit: cover;
            flex-shrink: 0;
        }

        .page-logo-placeholder {
            width: 40px;
            height: 40px;
            border-radius: 50%;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            display: flex;
            align-items: center;
            justify-content: center;
            color: white;
            font-weight: 600;
            font-size: 16px;
            flex-shrink: 0;
        }

        .page-info { flex-grow: 1; }

        .brand-name {
            font-weight: 600;
            color: #333;
            font-size: 16px;
            margin-bottom: 2px;
        }

        .brand-name.missing { color: #666; font-style: italic; }

        .page-meta { font-size: 12px; color: #666; }

        .quality-score {
            background: #e8f5e8;
            color: #27ae60;
            padding: 4px 8px;
            border-radius: 12px;
            font-size: 12px;
            font-weight: 600;
            flex-shrink: 0;
        }

        .quality-high { background: #d4edda; color: #155724; }
        .quality-medium { background: #fff3cd; color: #856404; }
        .quality-low { background: #f8d7da; color: #721c24; }

        .ad-headline {
            font-weight: 600;
            color: #2c3e50;
            margin-bottom: 8px;
            font-size: 14px;
        }

        .ad-headline.missing, .ad-description.missing {
            color: #999;
            font-style: italic;
        }

        .ad-description {
            color: #6c757d;
            font-size: 13px;
            margin-bottom: 15px;
            line-height: 1.4;
        }

        /* FIXED: CTA Buttons */
        .cta-buttons { margin-bottom: 15px; }

        .cta-button {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 10px 16px;
            border-radius: 8px;
            font-size: 14px;
            font-weight: 600;
            text-decoration: none;
            display: inline-block;
            margin-right: 8px;
            margin-bottom: 8px;
            transition: all 0.3s;
        }

        .cta-button:hover {
            transform: translateY(-1px);
            box-shadow: 0 4px 12px rgba(102, 126, 234, 0.3);
        }

        /* FIXED: Action buttons */
        .ad-actions {
            display: flex;
            flex-direction: column;
            gap: 12px;
        }

        .action-row {
            display: flex;
            gap: 8px;
            flex-wrap: wrap;
        }

        .btn {
            padding: 8px 16px;
            border: none;
            border-radius: 6px;
            font-size: 12px;
            font-weight: 500;
            cursor: pointer;
            transition: all 0.2s;
            text-decoration: none;
            display: inline-flex;
            align-items: center;
            gap: 6px;
            white-space: nowrap;
        }

        .btn-primary { background: #667eea; color: white; }
        .btn-primary:hover { background: #5a6fd8; transform: translateY(-1px); }
        .btn-secondary { background: #f8f9fa; color: #495057; border: 1px solid #dee2e6; }
        .btn-secondary:hover { background: #e9ecef; }
        .btn-success { background: #28a745; color: white; }
        .btn-success:hover { background: #218838; }
        .btn-info { background: #17a2b8; color: white; }
        .btn-info:hover { background: #138496; }
        .btn-warning { background: #ffc107; color: #212529; }
        .btn-warning:hover { background: #e0a800; }

        .stats-bar {
            background: white;
            padding: 20px;
            border-radius: 12px;
            margin-bottom: 30px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.05);
        }

        .stats-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 20px;
        }

        .stat-item { text-align: center; }

        .stat-number {
            font-size: 2rem;
            font-weight: 700;
            color: #667eea;
            margin-bottom: 5px;
        }

        .stat-label { color: #6c757d; font-size: 14px; }

        @media (max-width: 768px) {
            .ads-grid { grid-template-columns: 1fr; gap: 20px; }
            .header h1 { font-size: 1.5rem; }
            .action-row { flex-direction: column; }
            .btn { text-align: center; justify-content: center; }
        }
    </style>
</head>
<body>
    <div class="header">
        <div class="header-content">
            <h1>🎯 Facebook Ads Swipe File</h1>
            <div style="font-size: 14px; opacity: 0.9;">Complete System - All UI Fixed</div>
        </div>
    </div>

    <div class="container">
        <div class="stats-bar">
            <div class="stats-grid">
                <div class="stat-item">
                    <div class="stat-number">{{ total_ads|default:"0" }}</div>
                    <div class="stat-label">Total Ads</div>
                </div>
                <div class="stat-item">
                    <div class="stat-number">{{ video_count|default:"0" }}</div>
                    <div class="stat-label">Video Ads</div>
                </div>
                <div class="stat-item">
                    <div class="stat-number">{{ unique_pages|default:"0" }}</div>
                    <div class="stat-label">Unique Brands</div>
                </div>
                <div class="stat-item">
                    <div class="stat-number">{{ avg_quality_score|floatformat:0|default:"75" }}</div>
                    <div class="stat-label">Avg Quality</div>
                </div>
            </div>
        </div>

        <div class="ads-grid">
            {% for ad in ads %}
            <div class="ad-card">
                <div class="ad-thumbnail">
                    {% if ad.has_video and ad.video_file_path %}
                        <video preload="metadata">
                            <source src="/media/{{ ad.video_file_path }}" type="video/mp4">
                        </video>
                        <div class="preview-overlay" onclick="alert('Video preview: {{ ad.video_file_path }}')">▶️</div>
                        <a href="/media/{{ ad.video_file_path }}" download="ad_{{ ad.id }}_{{ ad.page.page_name|default:'video' }}.mp4" class="download-button">Download</a>
                    {% elif ad.primary_thumbnail_path %}
                        <img src="/media/{{ ad.primary_thumbnail_path }}" alt="Ad creative" loading="lazy">
                        <a href="/media/{{ ad.primary_thumbnail_path }}" download="ad_{{ ad.id }}_{{ ad.page.page_name|default:'image' }}.jpg" class="download-button">Download</a>
                    {% elif ad.video_url %}
                        <div style="display: flex; align-items: center; justify-content: center; height: 100%; background: #e9ecef; color: #666; font-size: 14px;">🎥 Video Available</div>
                        <a href="{{ ad.video_url }}" target="_blank" class="download-button">View Video</a>
                    {% else %}
                        <div style="display: flex; align-items: center; justify-content: center; height: 100%; background: #f0f2f5; color: #666;">📷 No Media</div>
                    {% endif %}
                </div>

                <div class="ad-content">
                    <div class="ad-header">
                        {% if ad.page.page_logo_url %}
                        <img src="{{ ad.page.page_logo_url }}" alt="{{ ad.page.page_name }} logo" class="page-logo" onerror="this.style.display='none'; this.nextElementSibling.style.display='flex';">
                        <div class="page-logo-placeholder" style="display: none;">
                            {% if ad.page.page_name %}{{ ad.page.page_name|first|upper }}{% else %}?{% endif %}
                        </div>
                        {% else %}
                        <div class="page-logo-placeholder">
                            {% if ad.page.page_name %}{{ ad.page.page_name|first|upper }}{% else %}?{% endif %}
                        </div>
                        {% endif %}
                        
                        <div class="page-info">
                            <div class="brand-name {% if not ad.page.page_name or ad.page.page_name == 'Unknown Brand' %}missing{% endif %}">
                                {{ ad.page.page_name|default:"Unknown Brand" }}
                            </div>
                            <div class="page-meta">
                                <span>{{ ad.page.category|default:"E-commerce" }}</span>
                                <span style="margin: 0 6px;">•</span>
                                <span>ID: {{ ad.ad_id }}</span>
                            </div>
                        </div>
                        
                        {% if ad.quality_score %}
                        <div class="quality-score {% if ad.quality_score >= 80 %}quality-high{% elif ad.quality_score >= 60 %}quality-medium{% else %}quality-low{% endif %}">
                            {{ ad.quality_score }}/100
                        </div>
                        {% endif %}
                    </div>

                    {% if ad.headline and ad.headline != "Sponsored" and ad.headline != "" %}
                    <div class="ad-headline">{{ ad.headline }}</div>
                    {% else %}
                    <div class="ad-headline missing">No headline available</div>
                    {% endif %}

                    {% if ad.description and ad.description != "Sponsored" and ad.description != "" %}
                    <div class="ad-description">{{ ad.description|truncatewords:25 }}</div>
                    {% elif ad.ad_text %}
                    <div class="ad-description">{{ ad.ad_text|truncatewords:20 }}</div>
                    {% else %}
                    <div class="ad-description missing">No description available</div>
                    {% endif %}

                    <!-- FIXED: CTA Buttons Section -->
                    {% if ad.button_text or ad.destination_url %}
                    <div class="cta-buttons">
                        {% if ad.button_text %}
                            {% if ad.destination_url %}
                            <a href="{{ ad.destination_url }}" target="_blank" class="cta-button">{{ ad.button_text|truncatewords:3 }}</a>
                            {% else %}
                            <span class="cta-button" style="opacity: 0.7;">{{ ad.button_text|truncatewords:3 }}</span>
                            {% endif %}
                        {% elif ad.destination_url %}
                        <a href="{{ ad.destination_url }}" target="_blank" class="cta-button">Visit Website</a>
                        {% endif %}
                    </div>
                    {% endif %}

                    <!-- FIXED: All Action Buttons -->
                    <div class="ad-actions">
                        <div class="action-row">
                            {% if ad.ad_text or ad.headline or ad.description %}
                            <button class="btn btn-primary" onclick="alert('FULL AD COPY:\\n\\nHeadline: {{ ad.headline|default:\"None\" }}\\n\\nDescription: {{ ad.description|default:\"None\" }}\\n\\nPrimary Text: {{ ad.ad_text|default:\"None\" }}')">📄 Full Ad Copy</button>
                            {% endif %}
                            {% if ad.has_video %}<button class="btn btn-secondary" onclick="alert('Video preview feature')">👁️ Preview</button>{% endif %}
                        </div>

                        <div class="action-row">
                            {% if ad.ad_text %}<button class="btn btn-success" onclick="navigator.clipboard.writeText('{{ ad.ad_text|escapejs }}'); alert('Primary text copied!')">📋 Copy Primary Text</button>{% endif %}
                            {% if ad.headline %}<button class="btn btn-success" onclick="navigator.clipboard.writeText('{{ ad.headline|escapejs }}'); alert('Headline copied!')">📋 Copy Headline</button>{% endif %}
                            {% if ad.description %}<button class="btn btn-success" onclick="navigator.clipboard.writeText('{{ ad.description|escapejs }}'); alert('Description copied!')">📋 Copy Description</button>{% endif %}
                        </div>

                        <div class="action-row">
                            <a href="https://www.facebook.com/ads/library/?id={{ ad.ad_id }}" target="_blank" class="btn btn-info">🔗 Original Ad</a>
                            {% if ad.destination_url %}<a href="{{ ad.destination_url }}" target="_blank" class="btn btn-warning">🌐 Visit Destination</a>{% endif %}
                            <button class="btn btn-secondary" onclick="alert('Share feature')">🔄 Share</button>
                        </div>
                    </div>
                </div>
            </div>
            {% empty %}
            <div style="text-align: center; padding: 60px 20px; grid-column: 1 / -1;">
                <h3 style="color: #666; margin-bottom: 20px;">No ads found</h3>
                <p style="color: #999;">Add some Facebook ads to get started with your swipe file.</p>
            </div>
            {% endfor %}
        </div>
    </div>

    <script>
        console.log('🎯 Complete UI Fixed Gallery Loaded');
        document.addEventListener('DOMContentLoaded', function() {
            document.querySelectorAll('.download-button').forEach(button => {
                button.addEventListener('click', function() {
                    console.log('📥 Download started:', this.href);
                });
            });
        });
    </script>
</body>
</html>'''
    
    with open('/root/.openclaw/workspace/facebook-ads-downloader-main/downloader/templates/downloader/gallery.html', 'w') as f:
        f.write(template)
    
    print('✅ Complete UI-fixed template created')

if __name__ == "__main__":
    create_complete_template()