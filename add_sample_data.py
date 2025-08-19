#!/usr/bin/env python3
"""
Add sample data to database for testing frontend
"""

import os
import sys
import cv2
import numpy as np
from datetime import datetime, timedelta
from common_database import get_db_instance

def create_sample_image(width=640, height=480, text="Sample Detection"):
    """Create a sample image with text"""
    # Create a blank image
    image = np.zeros((height, width, 3), dtype=np.uint8)
    
    # Add some color
    image[:, :, 0] = 100  # Blue channel
    image[:, :, 1] = 150  # Green channel
    image[:, :, 2] = 200  # Red channel
    
    # Add text
    font = cv2.FONT_HERSHEY_SIMPLEX
    font_scale = 1
    color = (255, 255, 255)
    thickness = 2
    
    # Get text size
    (text_width, text_height), baseline = cv2.getTextSize(text, font, font_scale, thickness)
    
    # Calculate position to center text
    x = (width - text_width) // 2
    y = (height + text_height) // 2
    
    # Add text to image
    cv2.putText(image, text, (x, y), font, font_scale, color, thickness)
    
    # Add timestamp
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    cv2.putText(image, timestamp, (10, height - 20), font, 0.5, color, 1)
    
    return image

def add_sample_data():
    """Add sample data to database"""
    try:
        db = get_db_instance()
        
        # Create sample images for different apps
        apps = [
            ('fire_detection', '🔥 Fire Detection Alert'),
            ('people_counting', '👥 People Count: 5'),
            ('fall_detection', '🚨 Fall Detection Alert'),
            ('shoplifting_detection', '🛒 Shoplifting Alert'),
            ('heatmap', '🗺️ Heat Map Generated')
        ]
        
        for app_name, caption in apps:
            print(f"Adding sample data for {app_name}...")
            
            # Create sample image
            image = create_sample_image(text=app_name.replace('_', ' ').title())
            
            # Encode as JPEG
            _, buffer = cv2.imencode('.jpg', image)
            photo_data = buffer.tobytes()
            
            # Store in database
            photo_id = db.store_telegram_photo(
                app_name=app_name,
                photo_data=photo_data,
                caption=caption,
                detection_type=app_name,
                confidence_score=0.85,
                metadata={
                    'sample_data': True,
                    'created_at': datetime.now().isoformat(),
                    'test_run': True
                }
            )
            
            print(f"✅ Added sample photo for {app_name} with ID: {photo_id}")
        
        # Add some historical data (older timestamps)
        for i in range(5):
            for app_name, caption in apps:
                # Create image with different timestamp
                image = create_sample_image(text=f"{app_name.replace('_', ' ').title()} - Historical")
                
                # Encode as JPEG
                _, buffer = cv2.imencode('.jpg', image)
                photo_data = buffer.tobytes()
                
                # Store with older timestamp
                photo_id = db.store_telegram_photo(
                    app_name=app_name,
                    photo_data=photo_data,
                    caption=f"{caption} - Historical {i+1}",
                    detection_type=app_name,
                    confidence_score=0.75 + (i * 0.02),
                    metadata={
                        'sample_data': True,
                        'historical': True,
                        'created_at': (datetime.now() - timedelta(hours=i+1)).isoformat(),
                        'test_run': True
                    }
                )
        
        print("✅ Sample data added successfully!")
        
        # Show statistics
        print("\nDatabase Statistics:")
        for app_name, _ in apps:
            stats = db.get_app_statistics(app_name)
            print(f"{app_name}: {stats}")
        
        db.close()
        
    except Exception as e:
        print(f"Error adding sample data: {e}")

if __name__ == "__main__":
    add_sample_data()
