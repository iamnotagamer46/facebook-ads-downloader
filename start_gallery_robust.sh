#!/bin/bash

# Robust Facebook Ads Gallery Startup Script
# Handles automatic restart if process is killed

cd /root/.openclaw/workspace/facebook-ads-downloader-main
source venv/bin/activate

# Function to start server
start_server() {
    echo "Starting Facebook Ads Gallery server..."
    python manage.py runserver 0.0.0.0:8000 --nothreading &
    SERVER_PID=$!
    echo "Server started with PID: $SERVER_PID"
    
    # Wait for process and restart if it dies
    while kill -0 $SERVER_PID 2>/dev/null; do
        sleep 30
    done
    
    echo "Server process died, restarting in 5 seconds..."
    sleep 5
    start_server
}

# Create PID file for management
echo $$ > /tmp/ads_gallery.pid

# Start server with auto-restart
start_server