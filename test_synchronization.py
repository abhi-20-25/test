#!/usr/bin/env python3
"""
Comprehensive Synchronization Test for DIY Latest System
Tests database, Telegram, and frontend synchronization across all applications
"""

import os
import sys
import time
import json
import requests
import cv2
import numpy as np
from datetime import datetime
from pathlib import Path

# Add parent directory to path for imports
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from common_database import get_db_instance

class SynchronizationTester:
    """Test synchronization across all components"""
    
    def __init__(self):
        self.db = get_db_instance()
        self.frontend_url = "http://localhost:5000"
        self.test_results = {}
        
        # Test data
        self.test_photo_data = self.generate_test_image()
        
    def generate_test_image(self):
        """Generate a test image for testing"""
        # Create a simple test image
        img = np.zeros((480, 640, 3), dtype=np.uint8)
        img[:] = (100, 150, 200)  # Blue-gray background
        
        # Add some text
        cv2.putText(img, "TEST IMAGE", (200, 240), cv2.FONT_HERSHEY_SIMPLEX, 2, (255, 255, 255), 3)
        cv2.putText(img, datetime.now().strftime("%Y-%m-%d %H:%M:%S"), (150, 300), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)
        
        # Encode as JPEG
        _, buffer = cv2.imencode('.jpg', img)
        return buffer.tobytes()
    
    def test_database_connection(self):
        """Test database connection and basic operations"""
        print("🔍 Testing Database Connection...")
        
        try:
            # Test connection
            cursor = self.db.connection.cursor()
            cursor.execute("SELECT 1")
            result = cursor.fetchone()
            
            if result and result[0] == 1:
                print("✅ Database connection successful")
                self.test_results['database_connection'] = True
            else:
                print("❌ Database connection failed")
                self.test_results['database_connection'] = False
                return False
                
        except Exception as e:
            print(f"❌ Database connection error: {e}")
            self.test_results['database_connection'] = False
            return False
        
        return True
    
    def test_database_tables(self):
        """Test if all required tables exist"""
        print("🔍 Testing Database Tables...")
        
        required_tables = [
            'telegram_photos',
            'fire_detections', 
            'fall_detections',
            'qpos_events',
            'heatmap_data',
            'shoplifting_events',
            'people_counts'
        ]
        
        try:
            cursor = self.db.connection.cursor()
            
            for table in required_tables:
                if self.db.db_type == "postgresql":
                    cursor.execute("""
                        SELECT EXISTS (
                            SELECT FROM information_schema.tables 
                            WHERE table_name = %s
                        )
                    """, (table,))
                else:
                    cursor.execute("""
                        SELECT name FROM sqlite_master 
                        WHERE type='table' AND name=?
                    """, (table,))
                
                result = cursor.fetchone()
                
                if result and (result[0] if isinstance(result[0], str) else result[0]):
                    print(f"✅ Table {table} exists")
                    self.test_results[f'table_{table}'] = True
                else:
                    print(f"❌ Table {table} missing")
                    self.test_results[f'table_{table}'] = False
                    
        except Exception as e:
            print(f"❌ Database tables test error: {e}")
            self.test_results['database_tables'] = False
            return False
        
        return True
    
    def test_application_integrations(self):
        """Test each application's database integration"""
        print("🔍 Testing Application Integrations...")
        
        applications = [
            ('fire_detection', 'Fire Detection'),
            ('fall_detection', 'Person Fall Detection'),
            ('qpos_detection', 'QPOS Display Control'),
            ('heatmap', 'Heat Map'),
            ('shoplifting_detection', 'Shoplifting Detection'),
            ('people_counting', 'People Counting')
        ]
        
        for app_id, app_name in applications:
            print(f"  Testing {app_name}...")
            
            try:
                # Test storing a photo
                photo_id = self.db.store_telegram_photo(
                    app_name=app_id,
                    photo_data=self.test_photo_data,
                    caption=f"Test {app_name} photo",
                    detection_type="test",
                    confidence_score=0.95,
                    metadata={'camera_id': f"test_camera_{app_id}"}
                )
                
                if photo_id:
                    print(f"    ✅ {app_name} photo storage working")
                    self.test_results[f'{app_id}_photo_storage'] = True
                    
                    # Test retrieving photos
                    photos = self.db.get_telegram_photos(app_id, 10)
                    if photos:
                        print(f"    ✅ {app_name} photo retrieval working")
                        self.test_results[f'{app_id}_photo_retrieval'] = True
                    else:
                        print(f"    ❌ {app_name} photo retrieval failed")
                        self.test_results[f'{app_id}_photo_retrieval'] = False
                else:
                    print(f"    ❌ {app_name} photo storage failed")
                    self.test_results[f'{app_id}_photo_storage'] = False
                    
            except Exception as e:
                print(f"    ❌ {app_name} integration error: {e}")
                self.test_results[f'{app_id}_integration'] = False
    
    def test_frontend_api(self):
        """Test frontend API endpoints"""
        print("🔍 Testing Frontend API...")
        
        try:
            # Test health endpoint
            response = requests.get(f"{self.frontend_url}/api/health", timeout=5)
            if response.status_code == 200:
                print("✅ Frontend API health check successful")
                self.test_results['frontend_health'] = True
            else:
                print(f"❌ Frontend API health check failed: {response.status_code}")
                self.test_results['frontend_health'] = False
                return False
            
            # Test apps endpoint
            response = requests.get(f"{self.frontend_url}/api/apps", timeout=5)
            if response.status_code == 200:
                apps = response.json()
                if len(apps) >= 6:  # Should have 6 applications
                    print("✅ Frontend API apps endpoint working")
                    self.test_results['frontend_apps'] = True
                else:
                    print(f"❌ Frontend API apps endpoint returned {len(apps)} apps, expected 6")
                    self.test_results['frontend_apps'] = False
            else:
                print(f"❌ Frontend API apps endpoint failed: {response.status_code}")
                self.test_results['frontend_apps'] = False
            
            # Test photos endpoint for each app
            for app_id in ['fire_detection', 'fall_detection', 'qpos_detection', 'heatmap', 'shoplifting_detection', 'people_counting']:
                response = requests.get(f"{self.frontend_url}/api/photos/{app_id}?limit=5", timeout=5)
                if response.status_code == 200:
                    data = response.json()
                    print(f"    ✅ {app_id} photos endpoint working")
                    self.test_results[f'frontend_{app_id}_photos'] = True
                else:
                    print(f"    ❌ {app_id} photos endpoint failed: {response.status_code}")
                    self.test_results[f'frontend_{app_id}_photos'] = False
            
            # Test stats endpoint
            response = requests.get(f"{self.frontend_url}/api/stats/overview", timeout=5)
            if response.status_code == 200:
                print("✅ Frontend API stats endpoint working")
                self.test_results['frontend_stats'] = True
            else:
                print(f"❌ Frontend API stats endpoint failed: {response.status_code}")
                self.test_results['frontend_stats'] = False
                
        except requests.exceptions.ConnectionError:
            print("❌ Frontend API not accessible (connection refused)")
            self.test_results['frontend_connection'] = False
            return False
        except Exception as e:
            print(f"❌ Frontend API test error: {e}")
            self.test_results['frontend_error'] = False
            return False
        
        return True
    
    def test_telegram_integration(self):
        """Test Telegram integration (if configured)"""
        print("🔍 Testing Telegram Integration...")
        
        # Check if Telegram is configured
        telegram_bot_token = os.getenv('TELEGRAM_BOT_TOKEN')
        telegram_chat_id = os.getenv('TELEGRAM_CHAT_ID')
        
        if not telegram_bot_token or not telegram_chat_id:
            print("⚠️ Telegram not configured, skipping test")
            self.test_results['telegram_configured'] = False
            return True
        
        try:
            # Test Telegram bot API
            response = requests.get(
                f"https://api.telegram.org/bot{telegram_bot_token}/getMe",
                timeout=10
            )
            
            if response.status_code == 200:
                bot_info = response.json()
                if bot_info.get('ok'):
                    print("✅ Telegram bot API accessible")
                    self.test_results['telegram_api'] = True
                else:
                    print("❌ Telegram bot API error")
                    self.test_results['telegram_api'] = False
            else:
                print(f"❌ Telegram bot API failed: {response.status_code}")
                self.test_results['telegram_api'] = False
                
        except Exception as e:
            print(f"❌ Telegram integration test error: {e}")
            self.test_results['telegram_error'] = False
        
        return True
    
    def test_data_synchronization(self):
        """Test data synchronization between components"""
        print("🔍 Testing Data Synchronization...")
        
        try:
            # Store test data
            test_app = 'fire_detection'
            test_camera = 'sync_test_camera'
            
            # Store photo in database
            photo_id = self.db.store_telegram_photo(
                app_name=test_app,
                photo_data=self.test_photo_data,
                caption="Synchronization test photo",
                detection_type="sync_test",
                confidence_score=0.98,
                metadata={'camera_id': test_camera}
            )
            
            if not photo_id:
                print("❌ Failed to store test photo")
                self.test_results['sync_storage'] = False
                return False
            
            print("✅ Test photo stored in database")
            
            # Wait a moment for any async processing
            time.sleep(1)
            
            # Check if photo is accessible via frontend API
            response = requests.get(f"{self.frontend_url}/api/photos/{test_app}?limit=10", timeout=5)
            if response.status_code == 200:
                photos = response.json()['photos']
                test_photo = next((p for p in photos if p['camera_id'] == test_camera), None)
                
                if test_photo:
                    print("✅ Test photo accessible via frontend API")
                    self.test_results['sync_frontend'] = True
                else:
                    print("❌ Test photo not found in frontend API")
                    self.test_results['sync_frontend'] = False
            else:
                print("❌ Frontend API not accessible for sync test")
                self.test_results['sync_frontend'] = False
            
            # Test image retrieval
            response = requests.get(f"{self.frontend_url}/api/photo/{photo_id}/image", timeout=5)
            if response.status_code == 200:
                print("✅ Test photo image retrieval working")
                self.test_results['sync_image_retrieval'] = True
            else:
                print("❌ Test photo image retrieval failed")
                self.test_results['sync_image_retrieval'] = False
                
        except Exception as e:
            print(f"❌ Data synchronization test error: {e}")
            self.test_results['sync_error'] = False
        
        return True
    
    def generate_report(self):
        """Generate comprehensive test report"""
        print("\n" + "="*60)
        print("📊 SYNCHRONIZATION TEST REPORT")
        print("="*60)
        
        total_tests = len(self.test_results)
        passed_tests = sum(1 for result in self.test_results.values() if result)
        failed_tests = total_tests - passed_tests
        
        print(f"Total Tests: {total_tests}")
        print(f"Passed: {passed_tests} ✅")
        print(f"Failed: {failed_tests} ❌")
        print(f"Success Rate: {(passed_tests/total_tests)*100:.1f}%")
        
        print("\n📋 Detailed Results:")
        print("-" * 40)
        
        for test_name, result in self.test_results.items():
            status = "✅ PASS" if result else "❌ FAIL"
            print(f"{test_name:30} {status}")
        
        print("\n🔧 Recommendations:")
        print("-" * 40)
        
        if not self.test_results.get('database_connection', False):
            print("• Fix database connection issues")
        
        if not self.test_results.get('frontend_connection', True):
            print("• Start the frontend server: python frontend/app.py")
        
        if not self.test_results.get('telegram_configured', True):
            print("• Configure Telegram bot token and chat ID")
        
        # Check application integrations
        apps = ['fire_detection', 'fall_detection', 'qpos_detection', 'heatmap', 'shoplifting_detection', 'people_counting']
        for app in apps:
            if not self.test_results.get(f'{app}_photo_storage', False):
                print(f"• Fix {app} database integration")
        
        if passed_tests == total_tests:
            print("🎉 All systems are properly synchronized!")
        else:
            print("⚠️ Some synchronization issues detected. Please fix the failed tests above.")
        
        # Save detailed report
        report_file = f"sync_test_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        with open(report_file, 'w') as f:
            json.dump({
                'timestamp': datetime.now().isoformat(),
                'results': self.test_results,
                'summary': {
                    'total_tests': total_tests,
                    'passed_tests': passed_tests,
                    'failed_tests': failed_tests,
                    'success_rate': (passed_tests/total_tests)*100
                }
            }, f, indent=2)
        
        print(f"\n📄 Detailed report saved to: {report_file}")
    
    def run_all_tests(self):
        """Run all synchronization tests"""
        print("🚀 Starting Comprehensive Synchronization Tests...")
        print("="*60)
        
        # Run tests
        self.test_database_connection()
        self.test_database_tables()
        self.test_application_integrations()
        self.test_frontend_api()
        self.test_telegram_integration()
        self.test_data_synchronization()
        
        # Generate report
        self.generate_report()

def main():
    """Main test runner"""
    tester = SynchronizationTester()
    tester.run_all_tests()

if __name__ == "__main__":
    main()
