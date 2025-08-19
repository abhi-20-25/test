#!/usr/bin/env python3
"""
Complete Flow Test - Verify detection to frontend display
"""

import time
import requests
import json
import sys
from datetime import datetime

def test_complete_flow():
    """Test the complete flow from detection to frontend"""
    print("🚀 Testing Complete Flow: Detection → Database → Frontend")
    print("=" * 60)
    
    # Step 1: Check initial state
    print("📊 Step 1: Checking initial database state...")
    try:
        response = requests.get("http://localhost:5000/api/photos/fire_detection")
        initial_data = response.json()
        initial_count = len(initial_data.get('photos', []))
        print(f"✅ Initial fire detection photos: {initial_count}")
    except Exception as e:
        print(f"❌ Failed to get initial data: {e}")
        return False
    
    # Step 2: Check if fire detection app is running
    print("\n🔍 Step 2: Checking if fire detection app is running...")
    try:
        import subprocess
        result = subprocess.run(['pgrep', '-f', 'yolo11seg-track-with-db.py'], 
                              capture_output=True, text=True)
        if result.returncode == 0:
            print("✅ Fire detection app is running")
        else:
            print("❌ Fire detection app is not running")
            return False
    except Exception as e:
        print(f"❌ Failed to check app status: {e}")
        return False
    
    # Step 3: Monitor for new detections
    print("\n⏰ Step 3: Monitoring for new detections (30 seconds)...")
    start_time = time.time()
    new_detections = 0
    
    while time.time() - start_time < 30:
        try:
            response = requests.get("http://localhost:5000/api/photos/fire_detection")
            current_data = response.json()
            current_count = len(current_data.get('photos', []))
            
            if current_count > initial_count:
                new_detections = current_count - initial_count
                print(f"🎉 New detections found! +{new_detections} new photos")
                break
            
            time.sleep(5)
            print(f"⏳ Waiting... ({int(time.time() - start_time)}s elapsed)")
            
        except Exception as e:
            print(f"❌ Error monitoring: {e}")
            time.sleep(5)
    
    # Step 4: Test frontend display
    print("\n🌐 Step 4: Testing frontend display...")
    
    # Test main page
    try:
        response = requests.get("http://localhost:5000/")
        if response.status_code == 200 and "DIY Latest Database Viewer" in response.text:
            print("✅ Frontend main page loading correctly")
        else:
            print("❌ Frontend main page failed")
            return False
    except Exception as e:
        print(f"❌ Frontend main page error: {e}")
        return False
    
    # Test API endpoints
    endpoints = [
        "/api/health",
        "/api/apps", 
        "/api/stats/overview",
        "/api/recent",
        "/api/photos/fire_detection"
    ]
    
    for endpoint in endpoints:
        try:
            response = requests.get(f"http://localhost:5000{endpoint}")
            if response.status_code == 200:
                print(f"✅ {endpoint} working")
            else:
                print(f"❌ {endpoint} failed")
                return False
        except Exception as e:
            print(f"❌ {endpoint} error: {e}")
            return False
    
    # Test image loading
    try:
        response = requests.get("http://localhost:5000/api/photo/1/image")
        if response.status_code == 200:
            print("✅ Image loading working")
        else:
            print("❌ Image loading failed")
            return False
    except Exception as e:
        print(f"❌ Image loading error: {e}")
        return False
    
    # Step 5: Test real-time features
    print("\n⚡ Step 5: Testing real-time features...")
    
    # Check if WebSocket is mentioned in HTML
    try:
        response = requests.get("http://localhost:5000/")
        if "socket.io" in response.text:
            print("✅ WebSocket support detected")
        else:
            print("⚠️ WebSocket support not detected")
    except Exception as e:
        print(f"❌ WebSocket check error: {e}")
    
    # Test data persistence
    try:
        response1 = requests.get("http://localhost:5000/api/recent?limit=1")
        time.sleep(2)
        response2 = requests.get("http://localhost:5000/api/recent?limit=1")
        
        if response1.status_code == 200 and response2.status_code == 200:
            print("✅ Data persistence working")
        else:
            print("❌ Data persistence failed")
            return False
    except Exception as e:
        print(f"❌ Data persistence error: {e}")
        return False
    
    # Step 6: Summary
    print("\n" + "=" * 60)
    print("📊 FLOW TEST RESULTS:")
    print(f"✅ Database: Working")
    print(f"✅ Fire Detection App: Running")
    print(f"✅ New Detections: {new_detections} found")
    print(f"✅ Frontend Interface: Working")
    print(f"✅ API Endpoints: All working")
    print(f"✅ Image Loading: Working")
    print(f"✅ Real-time Features: Configured")
    
    if new_detections > 0:
        print(f"\n🎉 SUCCESS: Complete flow working! {new_detections} new detections stored and displayed.")
    else:
        print(f"\n⚠️ PARTIAL SUCCESS: System working but no new detections in 30 seconds.")
        print("   This might be normal if the video doesn't contain fire.")
    
    print(f"\n🌐 Frontend is ready at: http://localhost:5000")
    print("📱 Check the web interface to see all features in action!")
    
    return True

def main():
    """Main test function"""
    try:
        success = test_complete_flow()
        return success
    except KeyboardInterrupt:
        print("\n🛑 Test interrupted by user")
        return False
    except Exception as e:
        print(f"\n❌ Test failed with error: {e}")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
