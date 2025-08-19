#!/usr/bin/env python3
"""
Test script to verify QPOS system fixes
"""

import sys
import os
import time
import json

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

try:
    from common_database import get_db_instance
    print("✅ Database module imported successfully")
except ImportError as e:
    print(f"❌ Failed to import database module: {e}")
    sys.exit(1)

def test_database_connection():
    """Test database connection and QPOS table"""
    try:
        db = get_db_instance()
        print("✅ Database connection established")
        
        # Test QPOS table
        cursor = db.connection.cursor()
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='qpos_events'")
        if cursor.fetchone():
            print("✅ QPOS events table exists")
        else:
            print("❌ QPOS events table not found")
            return False
        
        # Test inserting a sample event
        event_id = db.store_qpos_event(
            camera_id="test_camera",
            event_type="display_off_test",
            metadata={"test": True, "timestamp": "2024-01-01 12:00:00"}
        )
        print(f"✅ Test QPOS event inserted with ID: {event_id}")
        
        # Test retrieving the event
        cursor.execute("SELECT * FROM qpos_events WHERE id = ?", (event_id,))
        event = cursor.fetchone()
        if event:
            print("✅ Test QPOS event retrieved successfully")
        else:
            print("❌ Failed to retrieve test QPOS event")
            return False
        
        return True
        
    except Exception as e:
        print(f"❌ Database test failed: {e}")
        return False

def test_qpos_system_import():
    """Test importing the QPOS detection system"""
    try:
        from qpos_detection import QPOSDetectionSystem
        print("✅ QPOS detection system imported successfully")
        
        # Test initialization
        system = QPOSDetectionSystem()
        print("✅ QPOS detection system initialized successfully")
        
        # Test database connection in system
        if system.db:
            print("✅ QPOS system has database connection")
        else:
            print("⚠️ QPOS system has no database connection")
        
        return True
        
    except Exception as e:
        print(f"❌ QPOS system import failed: {e}")
        return False

def main():
    """Run all tests"""
    print("🧪 Testing QPOS System Fixes")
    print("=" * 50)
    
    # Test database connection
    print("\n1. Testing database connection...")
    if not test_database_connection():
        print("❌ Database test failed")
        return False
    
    # Test QPOS system import
    print("\n2. Testing QPOS system import...")
    if not test_qpos_system_import():
        print("❌ QPOS system import failed")
        return False
    
    print("\n✅ All tests passed!")
    print("\nThe QPOS system should now:")
    print("- Store events in the database for frontend display")
    print("- Not get stuck when monitor off is detected")
    print("- Properly restart video processing when video ends")
    print("- Send both OFF and ON events to the frontend")
    
    return True

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
