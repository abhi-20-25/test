#!/usr/bin/env python3
"""
Check database for stored photos and data
"""

import os
import sys
from common_database import get_db_instance

def check_database():
    """Check database for stored data"""
    try:
        db = get_db_instance()
        
        # Check fire detection photos
        fire_photos = db.get_telegram_photos('fire_detection', limit=5)
        print(f"Fire detection photos: {len(fire_photos)}")
        if fire_photos:
            print(f"Latest fire photo: {fire_photos[0].get('caption', 'No caption')}")
        
        # Check people counting photos
        people_photos = db.get_telegram_photos('people_counting', limit=5)
        print(f"People counting photos: {len(people_photos)}")
        if people_photos:
            print(f"Latest people photo: {people_photos[0].get('caption', 'No caption')}")
        
        # Check fall detection photos
        fall_photos = db.get_telegram_photos('fall_detection', limit=5)
        print(f"Fall detection photos: {len(fall_photos)}")
        if fall_photos:
            print(f"Latest fall photo: {fall_photos[0].get('caption', 'No caption')}")
        
        # Get app statistics
        print("\nApp Statistics:")
        for app in ['fire_detection', 'people_counting', 'fall_detection']:
            stats = db.get_app_statistics(app)
            print(f"{app}: {stats}")
        
        db.close()
        
    except Exception as e:
        print(f"Error checking database: {e}")

if __name__ == "__main__":
    check_database()
