#!/usr/bin/env python3
"""
Heatmap Detection System - Auto Startup
Automatically sets up and runs the heatmap detection system
"""

import os
import sys
import subprocess
import time

def check_dependencies():
    """Check if required dependencies are installed"""
    required_packages = ['ultralytics', 'opencv-python', 'numpy', 'requests', 'schedule', 'torch']
    missing_packages = []
    
    for package in required_packages:
        try:
            __import__(package.replace('-', '_'))
        except ImportError:
            missing_packages.append(package)
    
    return missing_packages

def install_missing_dependencies(missing_packages):
    """Install missing dependencies"""
    if not missing_packages:
        return True
    
    print(f"📦 Installing missing packages: {', '.join(missing_packages)}")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install"] + missing_packages)
        print("✅ Dependencies installed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Error installing dependencies: {e}")
        return False

def check_cuda():
    """Check CUDA availability"""
    try:
        import torch
        if torch.cuda.is_available():
            print("✅ CUDA is available - GPU acceleration enabled")
            return True
        else:
            print("⚠️ CUDA not available - Using CPU (slower)")
            return False
    except ImportError:
        print("⚠️ PyTorch not installed - CUDA check skipped")
        return False

def check_config():
    """Check if configuration exists"""
    if os.path.exists("camera_config.json"):
        print("✅ Configuration file found")
        return True
    else:
        print("⚠️ Configuration file not found - will create default")
        return False

def check_video_files():
    """Check if video files exist"""
    video_files = ["heat.mp4", "fall5.mp4"]
    existing_files = []
    
    for video_file in video_files:
        if os.path.exists(video_file):
            existing_files.append(video_file)
    
    if existing_files:
        print(f"✅ Found video files: {', '.join(existing_files)}")
        return True
    else:
        print("⚠️ No video files found - you may need to add some for testing")
        return False

def main():
    """Main startup function"""
    print("🚀 Heatmap Detection System - Auto Startup")
    print("=" * 50)
    
    # Check system status
    print("🔍 Checking system status...")
    
    # Check dependencies
    missing_packages = check_dependencies()
    if missing_packages:
        print(f"❌ Missing packages: {', '.join(missing_packages)}")
        install_choice = input("Install missing packages? (y/n): ").strip().lower()
        if install_choice == 'y':
            if not install_missing_dependencies(missing_packages):
                print("❌ Failed to install dependencies. Please install manually.")
                return
        else:
            print("❌ Cannot continue without required packages.")
            return
    else:
        print("✅ All dependencies are installed")
    
    # Check CUDA
    check_cuda()
    
    # Check configuration
    check_config()
    
    # Check video files
    check_video_files()
    
    print("\n" + "=" * 50)
    print("🎯 System ready! Starting heatmap detection...")
    print("Press Ctrl+C to stop")
    print("=" * 50)
    
    # Wait a moment for user to read
    time.sleep(2)
    
    # Start the heatmap detection
    try:
        subprocess.run([sys.executable, "heatmap_main.py"])
    except KeyboardInterrupt:
        print("\n⏹️ Heatmap detection stopped by user")
    except FileNotFoundError:
        print("❌ heatmap_main.py not found")
    except Exception as e:
        print(f"❌ Error starting heatmap detection: {e}")

if __name__ == "__main__":
    main()
