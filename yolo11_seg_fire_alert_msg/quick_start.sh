#!/bin/bash

# YOLO11 Fire Detection System - Quick Start Script

echo "🔥 YOLO11 Fire Detection System - Quick Start"
echo "=============================================="

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Python3 is not installed. Please install Python 3.8+ first."
    exit 1
fi

# Check if virtual environment exists
if [ ! -d "fire_detection_env" ]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv fire_detection_env
fi

# Activate virtual environment
echo "🔧 Activating virtual environment..."
source fire_detection_env/bin/activate

# Run setup script
echo "⚙️  Running setup script..."
python3 setup.py

# Check if setup was successful
if [ $? -eq 0 ]; then
    echo ""
    echo "✅ Setup completed successfully!"
    echo ""
    echo "🚀 To start the fire detection system:"
    echo "   source fire_detection_env/bin/activate"
    echo "   python3 yolo11seg-track.py"
    echo ""
    echo "📖 For detailed instructions, see README.md"
else
    echo "❌ Setup failed. Please check the error messages above."
    exit 1
fi
