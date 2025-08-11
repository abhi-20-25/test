#!/bin/bash

# QPOS Display Off Detection System Launcher
# This script provides easy access to different modes of the QPOS system

echo "🚀 QPOS Display Off Detection System"
echo "======================================"

# Function to show usage
show_usage() {
    echo "Usage: $0 [OPTION]"
    echo ""
    echo "Options:"
    echo "  start       Start the system with CUDA acceleration"
    echo "  debug       Start with debug logging enabled"
    echo "  setup       Run interactive setup"
    echo "  cameras     Setup cameras only"
    echo "  telegram    Setup Telegram only"
    echo "  help        Show this help message"
    echo ""
    echo "Examples:"
    echo "  $0 start     # Start with CUDA"
    echo "  $0 setup     # Interactive setup"
    echo "  $0 test      # Test installation"
}

# Function to check if Python is available
check_python() {
    if ! command -v python3 &> /dev/null; then
        echo "❌ Python 3 is not installed or not in PATH"
        exit 1
    fi
}

# Function to check if required files exist
check_files() {
    if [ ! -f "qpos_detection.py" ]; then
        echo "❌ qpos_detection.py not found"
        exit 1
    fi
    
    if [ ! -f "best.pt" ]; then
        echo "⚠️  Warning: best.pt model file not found"
        echo "   The system will try to use the model if available"
    fi
}

# Main script logic
case "${1:-help}" in
    "start")
        echo "Starting QPOS Detection System with CUDA acceleration..."
        check_python
        check_files
        python3 qpos_detection.py --cuda --display
        ;;
    "debug")
        echo "Starting QPOS Detection System with debug logging..."
        check_python
        check_files
        python3 qpos_detection.py --cuda --display --debug
        ;;
    "setup")
        echo "Running interactive setup..."
        check_python
        check_files
        python3 qpos_detection.py --setup
        ;;
    "cameras")
        echo "Setting up cameras..."
        check_python
        check_files
        python3 qpos_detection.py --cameras
        ;;
    "telegram")
        echo "Setting up Telegram..."
        check_python
        check_files
        python3 qpos_detection.py --telegram
        ;;

    "help"|*)
        show_usage
        ;;
esac
