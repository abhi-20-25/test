#!/usr/bin/env python3
"""
Frontend Startup Script
Starts the Flask backend API and serves the frontend
"""

import os
import sys
import subprocess
import threading
import time
import webbrowser
from pathlib import Path

def start_flask_backend():
    """Start the Flask backend API"""
    print("🚀 Starting Flask backend API...")
    
    # Change to frontend directory
    frontend_dir = Path(__file__).parent
    os.chdir(frontend_dir)
    
    # Start Flask app
    try:
        subprocess.run([sys.executable, "app.py"], check=True)
    except KeyboardInterrupt:
        print("\n🛑 Flask backend stopped")
    except Exception as e:
        print(f"❌ Error starting Flask backend: {e}")

def start_simple_server():
    """Start a simple HTTP server to serve frontend files"""
    print("🌐 Starting frontend server...")
    
    # Change to frontend directory
    frontend_dir = Path(__file__).parent
    os.chdir(frontend_dir)
    
    try:
        # Start Python HTTP server
        subprocess.run([
            sys.executable, "-m", "http.server", "3000"
        ], check=True)
    except KeyboardInterrupt:
        print("\n🛑 Frontend server stopped")
    except Exception as e:
        print(f"❌ Error starting frontend server: {e}")

def check_dependencies():
    """Check if required dependencies are installed"""
    print("🔍 Checking dependencies...")
    
    try:
        import flask
        import flask_cors
        print("✅ Flask and Flask-CORS are installed")
    except ImportError:
        print("❌ Flask or Flask-CORS not found. Installing...")
        subprocess.run([
            sys.executable, "-m", "pip", "install", "-r", "requirements.txt"
        ], check=True)
        print("✅ Dependencies installed")

def main():
    """Main startup function"""
    print("🎯 DIY Latest Database Frontend")
    print("=" * 50)
    
    # Check dependencies
    check_dependencies()
    
    # Start Flask backend in a separate thread
    flask_thread = threading.Thread(target=start_flask_backend, daemon=True)
    flask_thread.start()
    
    # Wait a moment for Flask to start
    print("⏳ Waiting for Flask backend to start...")
    time.sleep(3)
    
    # Start frontend server in a separate thread
    frontend_thread = threading.Thread(target=start_simple_server, daemon=True)
    frontend_thread.start()
    
    # Wait a moment for frontend server to start
    print("⏳ Waiting for frontend server to start...")
    time.sleep(2)
    
    # Open browser
    print("🌐 Opening browser...")
    try:
        webbrowser.open("http://localhost:3000")
    except:
        print("⚠️ Could not open browser automatically")
    
    print("\n✅ Frontend is running!")
    print("📡 API: http://localhost:5000")
    print("🌐 Frontend: http://localhost:3000")
    print("\n🛑 Press Ctrl+C to stop both servers")
    
    try:
        # Keep main thread alive
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n🛑 Shutting down...")

if __name__ == "__main__":
    main()
