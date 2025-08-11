#!/usr/bin/env python3
"""
Setup script for YOLO11 Fire Detection System
"""

import os
import sys
import subprocess
import platform
import torch

def check_python_version():
    """Check if Python version is compatible"""
    if sys.version_info < (3, 8):
        print("❌ Python 3.8 or higher is required")
        sys.exit(1)
    print(f"✅ Python {sys.version_info.major}.{sys.version_info.minor} detected")

def check_cuda_availability():
    """Check CUDA availability and provide installation guidance"""
    if torch.cuda.is_available():
        print(f"✅ CUDA is available!")
        print(f"🖥️  GPU: {torch.cuda.get_device_name(0)}")
        print(f"📊 GPU Memory: {torch.cuda.get_device_properties(0).total_memory / 1024**3:.1f} GB")
        return True
    else:
        print("❌ CUDA is not available")
        print("💡 To enable GPU acceleration:")
        print("   1. Install NVIDIA drivers")
        print("   2. Install CUDA Toolkit 11.8+")
        print("   3. Install cuDNN 8.6+")
        print("   4. Reinstall PyTorch with CUDA support")
        return False

def install_dependencies():
    """Install required Python packages"""
    print("📦 Installing Python dependencies...")
    
    # Install base requirements
    subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
    
    # Check if CUDA is available and install GPU version if needed
    if not torch.cuda.is_available():
        print("🔄 Installing PyTorch with CUDA support...")
        try:
            subprocess.check_call([
                sys.executable, "-m", "pip", "install", 
                "torch", "torchvision", "torchaudio", 
                "--index-url", "https://download.pytorch.org/whl/cu118"
            ])
            print("✅ PyTorch with CUDA installed")
        except subprocess.CalledProcessError:
            print("⚠️  Failed to install PyTorch with CUDA. Using CPU version.")

def create_config_template():
    """Create a configuration template if it doesn't exist"""
    if not os.path.exists("config.py"):
        print("📝 Creating configuration template...")
        config_content = '''# Configuration file for YOLO11 Fire Detection System

# RTSP Links Configuration
# Add your RTSP URLs here in the format: 'rtsp://username:password@ip:port/stream'
RTSP_LINKS = [
    # Example RTSP links - replace with your actual RTSP URLs
    'rtsp://admin:password@192.168.1.100:554/stream1',
    'rtsp://admin:password@192.168.1.101:554/stream1',
    # Add more RTSP links as needed
]

# Telegram Configuration
TELEGRAM_BOT_TOKEN = 'your_bot_token_here'  # Replace with your bot token
TELEGRAM_CHAT_ID = 'your_chat_id_here'      # Replace with your chat ID

# System Configuration
ALERT_COOLDOWN = 30  # Send alert only once every 30 seconds per stream
FRAME_SKIP = 2       # Process every nth frame (higher = faster but less accurate)
MAX_WORKERS = 4      # Maximum number of concurrent threads for stream processing
FRAME_QUEUE_SIZE = 10  # Queue size for frame processing

# Model Configuration
MODEL_PATH = "best.pt"  # Path to your YOLO model
CONFIDENCE_THRESHOLD = 0.5  # Minimum confidence for detection
IOU_THRESHOLD = 0.45  # Intersection over Union threshold

# Display Configuration
SHOW_DISPLAY = True  # Set to False for headless operation
FRAME_WIDTH = 1020   # Display frame width
FRAME_HEIGHT = 500   # Display frame height

# Network Configuration
RTSP_TIMEOUT = 5000  # RTSP connection timeout in milliseconds
RTSP_BUFFER_SIZE = 1  # RTSP buffer size

# Logging Configuration
LOG_LEVEL = "INFO"  # DEBUG, INFO, WARNING, ERROR
LOG_FILE = "fire_detection.log"  # Log file path (optional)

# GPU Configuration
USE_GPU = True  # Set to False to force CPU usage
GPU_DEVICE = 0  # GPU device index (0 for first GPU)
'''
        with open("config.py", "w") as f:
            f.write(config_content)
        print("✅ Configuration template created")

def check_model_file():
    """Check if model file exists"""
    if not os.path.exists("best.pt"):
        print("⚠️  Model file 'best.pt' not found")
        print("💡 Please place your trained YOLO model file in the project directory")
    else:
        print("✅ Model file found")

def main():
    """Main setup function"""
    print("🚀 Setting up YOLO11 Fire Detection System")
    print("=" * 50)
    
    # Check Python version
    check_python_version()
    
    # Check CUDA availability
    cuda_available = check_cuda_availability()
    
    # Install dependencies
    install_dependencies()
    
    # Create config template
    create_config_template()
    
    # Check model file
    check_model_file()
    
    print("\n" + "=" * 50)
    print("✅ Setup completed!")
    print("\n📋 Next steps:")
    print("1. Edit config.py with your RTSP links and Telegram settings")
    print("2. Place your YOLO model file (best.pt) in the project directory")
    print("3. Run: python yolo11seg-track.py")
    print("\n📖 For detailed instructions, see README.md")

if __name__ == "__main__":
    main()
