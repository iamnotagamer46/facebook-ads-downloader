#!/usr/bin/env python3
"""
Quick Start Script for Facebook Ads Scraper Complete System
"""

import os
import sys
import subprocess

def run_command(cmd, description):
    """Run a command with description"""
    print(f"🔄 {description}...")
    try:
        result = subprocess.run(cmd, shell=True, check=True, capture_output=True, text=True)
        print(f"✅ {description} completed")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ {description} failed: {e}")
        return False

def main():
    print("🎯 **Facebook Ads Scraper Complete System - Quick Start**")
    print("=" * 60)
    
    # Check if virtual environment exists
    if not os.path.exists('venv'):
        print("📦 Creating virtual environment...")
        if not run_command('python -m venv venv', 'Virtual environment creation'):
            return
    
    # Activate virtual environment and install dependencies
    if os.name == 'nt':  # Windows
        activate_cmd = 'venv\\Scripts\\activate && '
    else:  # Unix/Linux/Mac
        activate_cmd = 'source venv/bin/activate && '
    
    # Install requirements
    if not run_command(f'{activate_cmd}pip install -r requirements.txt', 'Installing dependencies'):
        return
    
    # Run database migrations
    if not run_command(f'{activate_cmd}python manage.py migrate', 'Setting up database'):
        return
    
    print("\n🎉 **Setup Complete!**")
    print("\n🚀 **To start the system:**")
    
    if os.name == 'nt':  # Windows
        print("1. Activate virtual environment:")
        print("   venv\\Scripts\\activate")
        print("\n2. Start the gallery server:")
        print("   python manage.py runserver 0.0.0.0:8000")
    else:  # Unix/Linux/Mac
        print("1. Activate virtual environment:")
        print("   source venv/bin/activate")
        print("\n2. Start the gallery server:")
        print("   python manage.py runserver 0.0.0.0:8000")
    
    print("\n3. Open browser to:")
    print("   http://localhost:8000/gallery/")
    
    print("\n📖 **To scrape a new ad:**")
    print("   python -c \"from fixed_comprehensive_scraper import FixedComprehensiveScraper; scraper = FixedComprehensiveScraper(); scraper.scrape_facebook_ad_fixed('YOUR_FACEBOOK_AD_URL'); scraper.cleanup()\"")
    
    print("\n📚 **For full documentation, see:** README_COMPLETE_SYSTEM.md")

if __name__ == "__main__":
    main()