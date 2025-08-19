#!/usr/bin/env python3
"""
Monitor database for new detections in real-time
"""

import time
import os
import sys
from datetime import datetime
from common_database import get_db_instance

def monitor_database():
    """Monitor database for new detections"""
    print("🔍 Monitoring database for new detections...")
    print("Press Ctrl+C to stop")
    print("-" * 50)
    
    # Get initial counts
    db = get_db_instance()
    initial_counts = {}
    
    apps = ['fire_detection', 'people_counting', 'fall_detection']
    for app in apps:
        photos = db.get_telegram_photos(app, limit=1000)
        initial_counts[app] = len(photos)
        print(f"📊 {app}: {len(photos)} photos")
    
    print("-" * 50)
    print("⏰ Starting real-time monitoring...")
    
    try:
        while True:
            time.sleep(5)  # Check every 5 seconds
            
            # Get current counts
            current_counts = {}
            for app in apps:
                photos = db.get_telegram_photos(app, limit=1000)
                current_counts[app] = len(photos)
            
            # Check for changes
            timestamp = datetime.now().strftime("%H:%M:%S")
            changes_detected = False
            
            for app in apps:
                if current_counts[app] > initial_counts[app]:
                    new_count = current_counts[app] - initial_counts[app]
                    print(f"[{timestamp}] 🆕 {app}: +{new_count} new photos (Total: {current_counts[app]})")
                    changes_detected = True
                    initial_counts[app] = current_counts[app]
            
            if not changes_detected:
                print(f"[{timestamp}] 🔍 No new detections...")
                
    except KeyboardInterrupt:
        print("\n🛑 Monitoring stopped")
        db.close()

if __name__ == "__main__":
    monitor_database()
