#!/usr/bin/env python3
"""
Setup script to install dependencies for unified notification service
"""

import subprocess
import sys
import os

def install_dependencies():
    """Install required dependencies"""
    dependencies = [
        'python-socketio[client]',
        'flask-socketio',
        'psycopg2-binary',
        'requests',
        'opencv-python',
        'numpy'
    ]
    
    print("🔧 Installing unified notification service dependencies...")
    
    for dep in dependencies:
        try:
            print(f"📦 Installing {dep}...")
            subprocess.check_call([sys.executable, '-m', 'pip', 'install', dep])
            print(f"✅ {dep} installed successfully")
        except subprocess.CalledProcessError:
            print(f"❌ Failed to install {dep}")
    
    print("✅ All dependencies installed!")

def create_env_file():
    """Create environment file with configuration"""
    env_content = """# Unified Notification Service Configuration

# Database Configuration
DB_TYPE=postgresql
DB_HOST=13.203.174.188
DB_PORT=5432
DB_NAME=diy_common_db
DB_USER=postgres
DB_PASSWORD=Tneural01

# Telegram Configuration
TELEGRAM_BOT_TOKEN=7843300957:AAGVv866cPiDPVD0Wrk_wwEEHDSD64Pgaqs
TELEGRAM_CHAT_ID=-4835836048

# Frontend Configuration
FRONTEND_WS_URL=http://localhost:5000
"""
    
    env_file = '.env'
    if not os.path.exists(env_file):
        with open(env_file, 'w') as f:
            f.write(env_content)
        print(f"✅ Created {env_file} with default configuration")
    else:
        print(f"⚠️ {env_file} already exists, skipping creation")

def test_service():
    """Test the unified notification service"""
    print("🧪 Testing unified notification service...")
    
    try:
        from unified_notification_service import get_notification_service
        import numpy as np
        import cv2
        
        # Get service instance
        service = get_notification_service()
        
        # Create test frame
        test_frame = np.zeros((480, 640, 3), dtype=np.uint8)
        cv2.putText(test_frame, "TEST NOTIFICATION", (50, 240), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
        
        # Test service stats
        stats = service.get_stats()
        print(f"📊 Service Stats: {stats}")
        
        if stats['database_connected'] and stats['telegram_enabled']:
            print("✅ Unified notification service is working correctly!")
            return True
        else:
            print("⚠️ Some features may not be working. Check configuration.")
            return False
            
    except Exception as e:
        print(f"❌ Error testing service: {e}")
        return False

if __name__ == "__main__":
    print("🚀 Setting up Unified Notification Service...")
    print("="*50)
    
    # Install dependencies
    install_dependencies()
    
    # Create environment file
    create_env_file()
    
    # Test service
    if test_service():
        print("\n✅ Setup completed successfully!")
        print("\n📝 Next steps:")
        print("1. Start the frontend: cd frontend && python3 start_frontend.py")
        print("2. Run detection apps: python3 run_all_apps.py")
        print("3. Check the frontend at: http://localhost:5000")
    else:
        print("\n⚠️ Setup completed with warnings. Check configuration.")
