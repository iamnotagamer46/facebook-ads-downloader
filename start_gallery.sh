#!/bin/bash
"""
Facebook Ads Gallery - Auto-Start Script
Ensures database is ready and Django never goes down
"""

set -e

PROJECT_DIR="/root/.openclaw/workspace/facebook-ads-downloader-main"
VENV_DIR="$PROJECT_DIR/venv"

echo "🚀 Starting Facebook Ads Gallery..."

# Change to project directory
cd "$PROJECT_DIR"

# Check if virtual environment exists
if [ ! -d "$VENV_DIR" ]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
source venv/bin/activate

# Install requirements
if [ -f "requirements.txt" ]; then
    echo "📦 Installing requirements..."
    pip install -r requirements.txt
fi

# Setup database
echo "🗄️ Setting up database..."
python manage.py makemigrations downloader --noinput || true
python manage.py migrate --noinput

# Create superuser if it doesn't exist
echo "👤 Setting up admin user..."
python manage.py shell -c "
from django.contrib.auth.models import User
if not User.objects.filter(username='admin').exists():
    User.objects.create_superuser('admin', 'admin@example.com', 'admin123')
    print('✅ Admin user created: admin / admin123')
else:
    print('✅ Admin user already exists')
"

# Make monitor script executable
chmod +x django_monitor.py

# Start the monitor
echo "🔄 Starting Django auto-restart monitor..."
echo "📱 Gallery will be available at: http://localhost:8000/gallery/"
echo "🔧 Admin panel at: http://localhost:8000/admin/ (admin/admin123)"
echo ""
echo "🛡️ Django will automatically restart if it crashes"
echo "📊 Monitor logs in: /tmp/django_monitor.log"
echo ""

# Start monitoring in foreground
python3 django_monitor.py