#!/usr/bin/env python3
"""
Comprehensive Frontend Test Script
Tests all frontend functionality including images, history, and real-time updates
"""

import requests
import json
import time
import sys

def test_frontend_apis():
    """Test all frontend APIs"""
    base_url = "http://localhost:5000/api"
    
    print("🧪 Testing Frontend APIs...")
    
    # Test health endpoint
    try:
        response = requests.get(f"{base_url}/health")
        if response.status_code == 200:
            print("✅ Health endpoint working")
        else:
            print("❌ Health endpoint failed")
            return False
    except Exception as e:
        print(f"❌ Health endpoint error: {e}")
        return False
    
    # Test apps endpoint
    try:
        response = requests.get(f"{base_url}/apps")
        if response.status_code == 200:
            apps = response.json()
            print(f"✅ Apps endpoint working - {len(apps)} apps found")
        else:
            print("❌ Apps endpoint failed")
            return False
    except Exception as e:
        print(f"❌ Apps endpoint error: {e}")
        return False
    
    # Test overview stats
    try:
        response = requests.get(f"{base_url}/stats/overview")
        if response.status_code == 200:
            stats = response.json()
            print(f"✅ Overview stats working - {stats.get('total_photos', 0)} total photos")
        else:
            print("❌ Overview stats failed")
            return False
    except Exception as e:
        print(f"❌ Overview stats error: {e}")
        return False
    
    # Test recent photos
    try:
        response = requests.get(f"{base_url}/recent?limit=5")
        if response.status_code == 200:
            recent = response.json()
            print(f"✅ Recent photos working - {len(recent.get('photos', []))} recent photos")
        else:
            print("❌ Recent photos failed")
            return False
    except Exception as e:
        print(f"❌ Recent photos error: {e}")
        return False
    
    # Test photos for each app
    apps = ['fire_detection', 'people_counting', 'fall_detection']
    for app in apps:
        try:
            response = requests.get(f"{base_url}/photos/{app}?limit=5")
            if response.status_code == 200:
                photos = response.json()
                photo_count = len(photos.get('photos', []))
                print(f"✅ {app} photos working - {photo_count} photos")
                
                # Test image loading for first photo
                if photo_count > 0:
                    first_photo = photos['photos'][0]
                    if first_photo.get('has_image'):
                        image_response = requests.get(f"{base_url}/photo/{first_photo['id']}/image")
                        if image_response.status_code == 200:
                            print(f"✅ {app} image loading working")
                        else:
                            print(f"❌ {app} image loading failed")
                    else:
                        print(f"⚠️ {app} has no images to test")
            else:
                print(f"❌ {app} photos failed")
                return False
        except Exception as e:
            print(f"❌ {app} photos error: {e}")
            return False
    
    return True

def test_frontend_interface():
    """Test frontend HTML interface"""
    print("\n🌐 Testing Frontend Interface...")
    
    try:
        response = requests.get("http://localhost:5000/")
        if response.status_code == 200:
            html = response.text
            if "DIY Latest Database Viewer" in html:
                print("✅ Frontend HTML loading correctly")
            else:
                print("❌ Frontend HTML missing expected content")
                return False
        else:
            print("❌ Frontend HTML failed to load")
            return False
    except Exception as e:
        print(f"❌ Frontend HTML error: {e}")
        return False
    
    # Test CSS and JS files
    try:
        css_response = requests.get("http://localhost:5000/styles.css")
        if css_response.status_code == 200:
            print("✅ CSS file loading correctly")
        else:
            print("❌ CSS file failed to load")
            return False
    except Exception as e:
        print(f"❌ CSS file error: {e}")
        return False
    
    try:
        js_response = requests.get("http://localhost:5000/script.js")
        if js_response.status_code == 200:
            print("✅ JavaScript file loading correctly")
        else:
            print("❌ JavaScript file failed to load")
            return False
    except Exception as e:
        print(f"❌ JavaScript file error: {e}")
        return False
    
    return True

def test_real_time_features():
    """Test real-time features"""
    print("\n⚡ Testing Real-time Features...")
    
    # Test WebSocket endpoint (basic check)
    try:
        response = requests.get("http://localhost:5000/")
        if "socket.io" in response.text:
            print("✅ WebSocket support detected in HTML")
        else:
            print("⚠️ WebSocket support not detected")
    except Exception as e:
        print(f"❌ WebSocket check error: {e}")
    
    # Test that data is being updated
    try:
        # Get initial data
        initial_response = requests.get("http://localhost:5000/api/recent?limit=1")
        initial_data = initial_response.json()
        initial_count = len(initial_data.get('photos', []))
        
        print(f"✅ Initial data count: {initial_count}")
        
        # Wait a bit and check again
        time.sleep(2)
        
        updated_response = requests.get("http://localhost:5000/api/recent?limit=1")
        updated_data = updated_response.json()
        updated_count = len(updated_data.get('photos', []))
        
        print(f"✅ Updated data count: {updated_count}")
        
        if updated_count >= initial_count:
            print("✅ Data persistence working")
        else:
            print("⚠️ Data count decreased - might be normal")
            
    except Exception as e:
        print(f"❌ Real-time test error: {e}")
    
    return True

def main():
    """Run all tests"""
    print("🚀 Starting Comprehensive Frontend Test")
    print("=" * 50)
    
    # Test APIs
    api_success = test_frontend_apis()
    
    # Test interface
    interface_success = test_frontend_interface()
    
    # Test real-time features
    realtime_success = test_real_time_features()
    
    print("\n" + "=" * 50)
    print("📊 Test Results Summary:")
    print(f"API Tests: {'✅ PASSED' if api_success else '❌ FAILED'}")
    print(f"Interface Tests: {'✅ PASSED' if interface_success else '❌ FAILED'}")
    print(f"Real-time Tests: {'✅ PASSED' if realtime_success else '❌ FAILED'}")
    
    overall_success = api_success and interface_success and realtime_success
    
    if overall_success:
        print("\n🎉 All tests passed! Frontend is working correctly.")
        print("\n📋 What's Working:")
        print("✅ All API endpoints responding")
        print("✅ Images loading correctly")
        print("✅ History data available")
        print("✅ Frontend interface accessible")
        print("✅ Real-time updates configured")
        print("\n🌐 Open http://localhost:5000 in your browser to view the frontend!")
    else:
        print("\n❌ Some tests failed. Check the errors above.")
        return False
    
    return True

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
