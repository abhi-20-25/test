import os
import threading
import time
import signal
import sys
from datetime import datetime
from dotenv import load_dotenv

# Import our modules
from database import DatabaseManager
from telegram_utils import TelegramReporter
from people_counter import PeopleCounter

# Load environment variables
load_dotenv()

# Configuration
RTSP_URLS = os.getenv('RTSP_URLS', '').split(',')
VIDEO_FILES = os.getenv('VIDEO_FILES', '').split(',')  # New: support video files
DB_HOST = os.getenv('DB_HOST')
DB_PORT = os.getenv('DB_PORT')
DB_NAME = os.getenv('DB_NAME')
DB_USER = os.getenv('DB_USER')
DB_PASSWORD = os.getenv('DB_PASSWORD')
TELEGRAM_BOT_TOKEN = os.getenv('TELEGRAM_BOT_TOKEN')
TELEGRAM_CHAT_ID = os.getenv('TELEGRAM_CHAT_ID')
REPORT_HOUR = int(os.getenv('REPORT_HOUR', '20'))

# Global variables
counters = []
db_manager = None
telegram_reporter = None
running = True

def signal_handler(signum, frame):
    """Handle shutdown signals"""
    global running
    print("\nShutdown signal received. Stopping all cameras...")
    running = False
    for counter in counters:
        counter.stop()
    if db_manager:
        db_manager.close()
    sys.exit(0)

def rush_hour_scheduler():
    """Scheduler for rush hour reports"""
    global db_manager, telegram_reporter
    
    while running:
        now = datetime.now()
        
        # Check if it's time for rush hour report (8 PM by default)
        if now.hour == REPORT_HOUR and now.minute == 0:
            print(f"Generating rush hour report for {now.date()}")
            
            try:
                # Get hourly summary data
                hourly_data = db_manager.get_hourly_summary()
                
                # Send rush hour report
                telegram_reporter.send_rush_hour_report(hourly_data)
                
                print("Rush hour report sent successfully")
                
                # Wait until next day to avoid multiple reports
                time.sleep(3600)  # Wait 1 hour
                
            except Exception as e:
                print(f"Error in rush hour report: {e}")
        
        time.sleep(60)  # Check every minute

def main():
    global counters, db_manager, telegram_reporter, running
    
    # Validate configuration
    if not RTSP_URLS and not VIDEO_FILES:
        print("Error: No sources provided. Please set RTSP_URLS or VIDEO_FILES environment variable.")
        return
    
    if not all([TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID]):
        print("Error: Telegram configuration incomplete. Please check environment variables.")
        return
    
    # Initialize database and telegram
    try:
        db_manager = DatabaseManager()
        telegram_reporter = TelegramReporter()
        print("Database and Telegram initialized successfully")
    except Exception as e:
        print(f"Error initializing services: {e}")
        return
    
    # Set up signal handlers
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    
    # Start rush hour scheduler
    scheduler_thread = threading.Thread(target=rush_hour_scheduler, daemon=True)
    scheduler_thread.start()
    
    # Create and start people counters for each source
    print(f"Starting people counters...")
    
    # Process RTSP URLs
    for idx, rtsp_url in enumerate(RTSP_URLS):
        if rtsp_url.strip():  # Skip empty URLs
            camera_id = f"rtsp_camera_{idx+1}"
            counter = PeopleCounter(camera_id, rtsp_url.strip(), source_type='rtsp')
            counters.append(counter)
            
            # Start counter in a separate thread
            counter_thread = threading.Thread(
                target=counter.run, 
                args=(db_manager, telegram_reporter),
                daemon=True
            )
            counter_thread.start()
            print(f"Started counter for {camera_id}")
    
    # Process video files
    for idx, video_file in enumerate(VIDEO_FILES):
        if video_file.strip():  # Skip empty paths
            camera_id = f"video_file_{idx+1}"
            counter = PeopleCounter(camera_id, video_file.strip(), source_type='video')
            counters.append(counter)
            
            # Start counter in a separate thread
            counter_thread = threading.Thread(
                target=counter.run, 
                args=(db_manager, telegram_reporter),
                daemon=True
            )
            counter_thread.start()
            print(f"Started counter for {camera_id}")
    
    # Send startup notification
    try:
        startup_message = (
            f"🚀 <b>People Counter System Started</b>\n"
            f"<em>Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</em>\n\n"
            f"📹 <b>Active Sources:</b> {len(counters)}\n"
            f"🔗 <b>RTSP Cameras:</b> {len([c for c in counters if c.source_type == 'rtsp'])}\n"
            f"🎬 <b>Video Files:</b> {len([c for c in counters if c.source_type == 'video'])}\n"
            f"⏰ <b>Rush Hour Report:</b> {REPORT_HOUR}:00 daily\n"
            f"📊 <b>Hourly Reports:</b> Enabled"
        )
        telegram_reporter.send_message(startup_message)
    except Exception as e:
        print(f"Error sending startup notification: {e}")
    
    print(f"\n--- SYSTEM RUNNING ---")
    print(f"Monitoring {len(counters)} sources")
    print(f"RTSP cameras: {len([c for c in counters if c.source_type == 'rtsp'])}")
    print(f"Video files: {len([c for c in counters if c.source_type == 'video'])}")
    print(f"Rush hour report scheduled for {REPORT_HOUR}:00 daily")
    print("Press Ctrl+C to stop")
    
    # Keep main thread alive
    try:
        while running:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\nShutdown requested by user")
    finally:
        # Cleanup
        print("Stopping all sources...")
        for counter in counters:
            counter.stop()
        
        if db_manager:
            db_manager.close()
        
        print("System shutdown complete")

if __name__ == "__main__":
    main() 