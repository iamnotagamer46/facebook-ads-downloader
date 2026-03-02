@echo off
title Facebook Ads Swipe File Gallery - Installation and Setup

echo.
echo =========================================================
echo  Facebook Ads Swipe File Gallery - Enhanced Edition
echo =========================================================
echo.
echo  Installing dependencies and starting the system...
echo.

REM Check if Python is installed
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.8+ from https://python.org
    echo Make sure to check "Add Python to PATH" during installation
    pause
    exit /b 1
)

echo [1/5] Checking Python version...
python --version

echo.
echo [2/5] Installing Python dependencies...
pip install django selenium requests beautifulsoup4 pillow

REM Check if Chrome/Chromium is available
echo.
echo [3/5] Checking for Chrome browser...
where chrome >nul 2>&1
if %errorlevel% neq 0 (
    where chromium >nul 2>&1
    if %errorlevel% neq 0 (
        echo WARNING: Chrome browser not found in PATH
        echo Please install Google Chrome for web scraping functionality
        echo Download from: https://www.google.com/chrome/
        echo.
        echo You can continue with manual Chrome installation...
        pause
    )
)

echo.
echo [4/5] Setting up database...
python manage.py makemigrations --noinput
python manage.py migrate --noinput

echo.
echo [5/5] Creating superuser (optional, press Ctrl+C to skip)...
python manage.py createsuperuser --noinput --username admin --email admin@example.com 2>nul || echo Superuser creation skipped

echo.
echo =========================================================
echo  Installation Complete! Starting the gallery...
echo =========================================================
echo.
echo  The gallery will be available at:
echo  http://localhost:8000/gallery/
echo.
echo  To scrape a Facebook ad, use:
echo  python final_enhanced_scraper.py "FACEBOOK_AD_URL"
echo.
echo  Press Ctrl+C to stop the server
echo =========================================================
echo.

REM Start the Django development server
python manage.py runserver 127.0.0.1:8000

pause