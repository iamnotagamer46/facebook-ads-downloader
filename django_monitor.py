#!/usr/bin/env python3
"""
Django Auto-Restart Monitor
Ensures Django never goes down - automatically restarts on failure
"""

import os
import sys
import time
import subprocess
import signal
import requests
from pathlib import Path
import logging
from datetime import datetime

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('/tmp/django_monitor.log'),
        logging.StreamHandler()
    ]
)

class DjangoMonitor:
    def __init__(self, project_path, port=8000):
        self.project_path = Path(project_path)
        self.port = port
        self.url = f"http://localhost:{port}/"
        self.process = None
        self.restart_count = 0
        self.max_restarts = 50  # Max restarts per hour
        self.restart_times = []
        
    def start_django(self):
        """Start Django development server"""
        try:
            # Activate virtual environment
            venv_python = self.project_path / "venv" / "bin" / "python"
            if not venv_python.exists():
                venv_python = "python3"  # Fallback to system python
            
            cmd = [
                str(venv_python),
                "manage.py",
                "runserver",
                f"0.0.0.0:{self.port}"
            ]
            
            logging.info(f"Starting Django server with command: {' '.join(cmd)}")
            
            self.process = subprocess.Popen(
                cmd,
                cwd=self.project_path,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                preexec_fn=os.setsid  # Create new process group
            )
            
            # Wait a moment for server to start
            time.sleep(3)
            
            if self.process.poll() is None:
                logging.info(f"✅ Django server started successfully on port {self.port}")
                return True
            else:
                stdout, stderr = self.process.communicate()
                logging.error(f"❌ Django server failed to start:")
                logging.error(f"STDOUT: {stdout.decode()}")
                logging.error(f"STDERR: {stderr.decode()}")
                return False
                
        except Exception as e:
            logging.error(f"❌ Exception starting Django: {e}")
            return False
    
    def check_health(self):
        """Check if Django server is responding"""
        try:
            response = requests.get(self.url, timeout=5)
            if response.status_code == 200:
                return True
            else:
                logging.warning(f"⚠️ Django server returned status {response.status_code}")
                return False
                
        except requests.exceptions.RequestException as e:
            logging.warning(f"⚠️ Django health check failed: {e}")
            return False
    
    def stop_django(self):
        """Stop Django server"""
        if self.process:
            try:
                # Kill the entire process group
                os.killpg(os.getpgid(self.process.pid), signal.SIGTERM)
                
                # Wait for graceful shutdown
                try:
                    self.process.wait(timeout=10)
                except subprocess.TimeoutExpired:
                    # Force kill if it doesn't stop gracefully
                    os.killpg(os.getpgid(self.process.pid), signal.SIGKILL)
                
                logging.info("🔴 Django server stopped")
                
            except Exception as e:
                logging.error(f"❌ Error stopping Django: {e}")
            
            self.process = None
    
    def can_restart(self):
        """Check if we can restart (prevent restart loops)"""
        now = datetime.now()
        # Remove restart times older than 1 hour
        self.restart_times = [t for t in self.restart_times if (now - t).seconds < 3600]
        
        if len(self.restart_times) >= self.max_restarts:
            logging.error(f"❌ Too many restarts ({len(self.restart_times)}) in the last hour")
            return False
        
        return True
    
    def restart_django(self):
        """Restart Django server"""
        if not self.can_restart():
            return False
            
        logging.info("🔄 Restarting Django server...")
        
        # Record restart time
        self.restart_times.append(datetime.now())
        self.restart_count += 1
        
        # Stop current server
        self.stop_django()
        
        # Wait a moment
        time.sleep(2)
        
        # Start new server
        return self.start_django()
    
    def monitor_loop(self):
        """Main monitoring loop"""
        logging.info("🚀 Starting Django monitor...")
        
        # Initial start
        if not self.start_django():
            logging.error("❌ Failed to start Django server initially")
            return
        
        while True:
            try:
                # Check health every 30 seconds
                time.sleep(30)
                
                if not self.check_health():
                    logging.warning("⚠️ Django server is not responding - attempting restart")
                    
                    if self.restart_django():
                        logging.info(f"✅ Django server restarted successfully (restart #{self.restart_count})")
                    else:
                        logging.error("❌ Failed to restart Django server")
                        # Wait longer before next attempt
                        time.sleep(60)
                else:
                    # Server is healthy
                    pass
                    
            except KeyboardInterrupt:
                logging.info("📝 Received shutdown signal")
                self.stop_django()
                break
            except Exception as e:
                logging.error(f"❌ Monitor loop exception: {e}")
                time.sleep(10)
    
    def setup_systemd_service(self):
        """Create systemd service file for auto-start on boot"""
        service_content = f"""[Unit]
Description=Facebook Ads Gallery Django Server
After=network.target

[Service]
Type=simple
User=root
WorkingDirectory={self.project_path}
ExecStart=/usr/bin/python3 {self.project_path}/django_monitor.py
Restart=always
RestartSec=5
StandardOutput=journal
StandardError=journal

[Install]
WantedBy=multi-user.target
"""
        
        service_path = "/etc/systemd/system/facebook-ads-gallery.service"
        
        try:
            with open(service_path, 'w') as f:
                f.write(service_content)
            
            # Reload systemd and enable service
            subprocess.run(["systemctl", "daemon-reload"], check=True)
            subprocess.run(["systemctl", "enable", "facebook-ads-gallery"], check=True)
            
            logging.info(f"✅ Systemd service created at {service_path}")
            logging.info("🔄 To start: sudo systemctl start facebook-ads-gallery")
            logging.info("📊 To check status: sudo systemctl status facebook-ads-gallery")
            
        except Exception as e:
            logging.error(f"❌ Failed to create systemd service: {e}")

def main():
    project_path = "/root/.openclaw/workspace/facebook-ads-downloader-main"
    
    if len(sys.argv) > 1 and sys.argv[1] == "setup-service":
        # Setup systemd service
        monitor = DjangoMonitor(project_path)
        monitor.setup_systemd_service()
        return
    
    # Start monitoring
    monitor = DjangoMonitor(project_path)
    monitor.monitor_loop()

if __name__ == "__main__":
    main()