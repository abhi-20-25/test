#!/usr/bin/env python3
"""
Database Setup and Test Script
Initializes the common database and tests all functionality
"""

import os
import sys
import argparse
from datetime import datetime
import cv2
import numpy as np

# Add current directory to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from common_database import get_db_instance, CommonDatabase

def test_database_connection(db_type: str, db_config: dict = None):
    """Test database connection and basic functionality"""
    print(f"🧪 Testing {db_type.upper()} database connection...")
    
    try:
        db = get_db_instance(db_type, db_config)
        print("✅ Database connection successful")
        
        # Test basic operations
        print("🧪 Testing basic operations...")
        
        # Test storing a sample photo
        sample_photo_data = b"sample_photo_data_for_testing"
        photo_id = db.store_telegram_photo(
            app_name="test_app",
            photo_data=sample_photo_data,
            caption="Test photo from setup script",
            detection_type="test"
        )
        print(f"✅ Sample photo stored with ID: {photo_id}")
        
        # Test storing different types of events
        fire_id = db.store_fire_detection("test_camera", 0.95, photo_id)
        print(f"✅ Fire detection stored with ID: {fire_id}")
        
        fall_id = db.store_fall_detection("test_camera", 0.87, photo_id)
        print(f"✅ Fall detection stored with ID: {fall_id}")
        
        qpos_id = db.store_qpos_event("test_camera", "display_off", photo_id)
        print(f"✅ QPOS event stored with ID: {qpos_id}")
        
        heatmap_id = db.store_heatmap_data("test_camera", "/test/heatmap.jpg", photo_id, 15, 0.75)
        print(f"✅ Heatmap data stored with ID: {heatmap_id}")
        
        shoplifting_id = db.store_shoplifting_event("test_camera", 0.92, photo_id, "suspicious_activity")
        print(f"✅ Shoplifting event stored with ID: {shoplifting_id}")
        
        people_id = db.store_people_count("test_camera", 5, 3, 8)
        print(f"✅ People count stored with ID: {people_id}")
        
        # Test retrieving data
        print("🧪 Testing data retrieval...")
        photos = db.get_telegram_photos("test_app", 5)
        print(f"✅ Retrieved {len(photos)} photos")
        
        stats = db.get_app_statistics("test_app", 1)
        print(f"✅ App statistics: {stats}")
        
        db.close()
        print("✅ Database test completed successfully")
        return True
        
    except Exception as e:
        print(f"❌ Database test failed: {e}")
        return False

def create_sample_data(db_type: str, db_config: dict = None):
    """Create sample data for demonstration"""
    print("📝 Creating sample data...")
    
    try:
        db = get_db_instance(db_type, db_config)
        
        # Create sample photos for each application
        apps = [
            ("fire_detection", "Fire detected in warehouse", "fire"),
            ("fall_detection", "Person fall detected in hallway", "fall"),
            ("qpos_detection", "QPOS display turned off", "qpos"),
            ("heatmap", "Daily people heatmap", "heatmap"),
            ("shoplifting_detection", "Suspicious activity detected", "shoplifting"),
            ("people_counting", "People count update", "counting")
        ]
        
        for app_name, caption, detection_type in apps:
            # Create sample photo data
            sample_photo_data = f"sample_photo_data_for_{app_name}".encode()
            
            # Store photo
            photo_id = db.store_telegram_photo(
                app_name=app_name,
                photo_data=sample_photo_data,
                caption=caption,
                detection_type=detection_type,
                confidence_score=0.85 + (hash(app_name) % 15) / 100  # Random confidence
            )
            
            # Store corresponding event
            if app_name == "fire_detection":
                db.store_fire_detection("camera_1", 0.92, photo_id, "warehouse_camera")
            elif app_name == "fall_detection":
                db.store_fall_detection("camera_2", 0.88, photo_id, "hallway_camera")
            elif app_name == "qpos_detection":
                db.store_qpos_event("camera_3", "display_off", photo_id)
            elif app_name == "heatmap":
                db.store_heatmap_data("camera_4", "/heatmaps/daily.jpg", photo_id, 25, 0.78)
            elif app_name == "shoplifting_detection":
                db.store_shoplifting_event("camera_5", 0.91, photo_id, "suspicious_behavior")
            elif app_name == "people_counting":
                db.store_people_count("camera_6", 12, 8, 20)
        
        print("✅ Sample data created successfully")
        db.close()
        
    except Exception as e:
        print(f"❌ Failed to create sample data: {e}")

def show_database_info(db_type: str, db_config: dict = None):
    """Show database information and statistics"""
    print("📊 Database Information")
    print("-" * 40)
    
    try:
        db = get_db_instance(db_type, db_config)
        
        # Get table counts
        tables = [
            'telegram_photos', 'fire_detections', 'fall_detections',
            'qpos_events', 'heatmap_data', 'shoplifting_events', 'people_counts'
        ]
        
        cursor = db.connection.cursor()
        
        for table in tables:
            try:
                if db.db_type == "postgresql":
                    cursor.execute(f"SELECT COUNT(*) FROM {table}")
                else:
                    cursor.execute(f"SELECT COUNT(*) FROM {table}")
                
                count = cursor.fetchone()[0]
                print(f"📋 {table}: {count} records")
            except Exception as e:
                print(f"📋 {table}: Error - {e}")
        
        # Show recent activity
        print("\n🕒 Recent Activity:")
        photos = db.get_telegram_photos(limit=5)
        
        if photos:
            for i, photo in enumerate(photos, 1):
                print(f"{i}. {photo['app_name']} - {photo['sent_at']}")
        else:
            print("No recent activity")
        
        db.close()
        
    except Exception as e:
        print(f"❌ Error getting database info: {e}")

def main():
    """Main setup function"""
    parser = argparse.ArgumentParser(description="Database Setup and Test Script")
    parser.add_argument("--db-type", choices=["sqlite", "postgresql"], default="sqlite",
                       help="Database type (default: sqlite)")
    parser.add_argument("--db-host", help="Database host (for PostgreSQL)")
    parser.add_argument("--db-port", help="Database port (for PostgreSQL)")
    parser.add_argument("--db-name", help="Database name (for PostgreSQL)")
    parser.add_argument("--db-user", help="Database user (for PostgreSQL)")
    parser.add_argument("--db-password", help="Database password (for PostgreSQL)")
    parser.add_argument("--create-sample-data", action="store_true",
                       help="Create sample data for demonstration")
    parser.add_argument("--show-info", action="store_true",
                       help="Show database information")
    parser.add_argument("--test-only", action="store_true",
                       help="Only run tests, don't create sample data")
    
    args = parser.parse_args()
    
    # Prepare database config
    db_config = None
    if args.db_type == "postgresql":
        db_config = {
            'host': args.db_host or os.getenv('DB_HOST', '13.203.174.188'),
            'port': args.db_port or os.getenv('DB_PORT', '5432'),
            'database': args.db_name or os.getenv('DB_NAME', 'diy_common_db'),
            'user': args.db_user or os.getenv('DB_USER', 'postgres'),
            'password': args.db_password or os.getenv('DB_PASSWORD', 'Tneural01')
        }
    
    print("🚀 DIY Latest Database Setup")
    print("=" * 50)
    print(f"Database Type: {args.db_type.upper()}")
    if db_config:
        print(f"Database Host: {db_config['host']}:{db_config['port']}")
        print(f"Database Name: {db_config['database']}")
    
    # Test database connection
    if not test_database_connection(args.db_type, db_config):
        print("❌ Database setup failed. Please check your configuration.")
        return
    
    # Show database info
    if args.show_info:
        show_database_info(args.db_type, db_config)
    
    # Create sample data
    if args.create_sample_data and not args.test_only:
        create_sample_data(args.db_type, db_config)
        show_database_info(args.db_type, db_config)
    
    print("\n✅ Database setup completed successfully!")
    print("\n📋 Next steps:")
    print("1. Run the database viewer: python database_viewer.py")
    print("2. Integrate with your applications using the common_database module")
    print("3. Use the modified fire detection script: yolo11_seg_fire_alert_msg/yolo11seg-track-with-db.py")
    print("\n📚 For more information, check the README files in each project directory.")

if __name__ == "__main__":
    main()
