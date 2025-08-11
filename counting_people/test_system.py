#!/usr/bin/env python3
"""
Test script to verify system components
"""

import os
from dotenv import load_dotenv

def test_imports():
    """Test if all modules can be imported"""
    print("Testing imports...")
    try:
        from database import DatabaseManager
        print("✓ Database module imported")
    except Exception as e:
        print(f"✗ Database module error: {e}")
    
    try:
        from telegram_utils import TelegramReporter
        print("✓ Telegram module imported")
    except Exception as e:
        print(f"✗ Telegram module error: {e}")
    
    try:
        from people_counter import PeopleCounter
        print("✓ People counter module imported")
    except Exception as e:
        print(f"✗ People counter module error: {e}")

def test_environment():
    """Test environment variables"""
    print("\nTesting environment variables...")
    load_dotenv()
    
    required_vars = [
        'RTSP_URLS', 'DB_HOST', 'DB_PORT', 'DB_NAME', 
        'DB_USER', 'DB_PASSWORD', 'TELEGRAM_BOT_TOKEN', 'TELEGRAM_CHAT_ID'
    ]
    
    for var in required_vars:
        value = os.getenv(var)
        if value:
            print(f"✓ {var}: {value[:20]}{'...' if len(value) > 20 else ''}")
        else:
            print(f"✗ {var}: Not set")

def test_yolo_model():
    """Test if YOLO model file exists"""
    print("\nTesting YOLO model...")
    if os.path.exists('yolo12n.pt'):
        size = os.path.getsize('yolo12n.pt') / (1024 * 1024)  # MB
        print(f"✓ YOLO model found: {size:.1f} MB")
    else:
        print("✗ YOLO model not found")

def test_dependencies():
    """Test if required packages are installed"""
    print("\nTesting dependencies...")
    try:
        import cv2
        print("✓ OpenCV")
    except ImportError:
        print("✗ OpenCV")
    
    try:
        from ultralytics import YOLO
        print("✓ Ultralytics")
    except ImportError:
        print("✗ Ultralytics")
    
    try:
        import psycopg2
        print("✓ psycopg2")
    except ImportError:
        print("✗ psycopg2")
    
    try:
        import matplotlib
        print("✓ matplotlib")
    except ImportError:
        print("✗ matplotlib")
    
    try:
        import pandas
        print("✓ pandas")
    except ImportError:
        print("✗ pandas")

if __name__ == "__main__":
    print("=== People Counter System Test ===\n")
    
    test_imports()
    test_environment()
    test_yolo_model()
    test_dependencies()
    
    print("\n=== Test Complete ===")
    print("\nIf all tests pass, you can run:")
    print("  python main.py")
    print("or")
    print("  docker-compose up -d") 