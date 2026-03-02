#!/bin/bash

echo ""
echo "========================================================="
echo " Facebook Ads Swipe File Gallery - Enhanced Edition"
echo "========================================================="
echo ""
echo " Installing dependencies and starting the system..."
echo ""

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "ERROR: Python 3 is not installed"
    echo "Please install Python 3.8+ using your package manager"
    echo "Ubuntu/Debian: sudo apt install python3 python3-pip"
    echo "macOS: brew install python3"
    exit 1
fi

echo "[1/5] Checking Python version..."
python3 --version

echo ""
echo "[2/5] Installing Python dependencies..."
python3 -m pip install --user -r requirements.txt

# Check if Chrome/Chromium is available
echo ""
echo "[3/5] Checking for Chrome browser..."
if ! command -v google-chrome &> /dev/null && ! command -v chromium &> /dev/null && ! command -v chromium-browser &> /dev/null; then
    echo "WARNING: Chrome browser not found"
    echo "Please install Google Chrome or Chromium for web scraping"
    echo "Ubuntu/Debian: sudo apt install chromium-browser"
    echo "macOS: brew install --cask google-chrome"
    echo ""
    echo "You can continue with manual Chrome installation..."
    read -p "Press Enter to continue..."
fi

echo ""
echo "[4/5] Setting up database..."
python3 manage.py makemigrations --noinput
python3 manage.py migrate --noinput

echo ""
echo "[5/5] Creating superuser (optional, press Ctrl+C to skip)..."
python3 manage.py createsuperuser --noinput --username admin --email admin@example.com 2>/dev/null || echo "Superuser creation skipped"

echo ""
echo "========================================================="
echo " Installation Complete! Starting the gallery..."
echo "========================================================="
echo ""
echo " The gallery will be available at:"
echo " http://localhost:8000/gallery/"
echo ""
echo " To scrape a Facebook ad, use:"
echo " python3 final_enhanced_scraper.py \"FACEBOOK_AD_URL\""
echo ""
echo " Press Ctrl+C to stop the server"
echo "========================================================="
echo ""

# Start the Django development server
python3 manage.py runserver 127.0.0.1:8000