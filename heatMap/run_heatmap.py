#!/usr/bin/env python3
"""
Heatmap Detection System Launcher
Simple script to run the heatmap system or test cameras
"""

import sys
import os
import subprocess

def print_banner():
    """Print system banner"""
    print("🔥 People Heatmap Detection System")
    print("=" * 40)
    print("1. Run Heatmap Detection")
    print("2. Test Camera Connections")
    print("3. Install Dependencies")
    print("4. Install CUDA Support")
    print("5. Edit Configuration")
    print("6. Exit")
    print("=" * 40)

def install_dependencies():
    """Install required dependencies"""
    print("📦 Installing dependencies...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("✅ Dependencies installed successfully")
    except subprocess.CalledProcessError as e:
        print(f"❌ Error installing dependencies: {e}")
        return False
    return True

def install_cuda():
    """Install CUDA support"""
    print("🖥️ Installing CUDA support...")
    try:
        subprocess.run([sys.executable, "install_cuda.py"])
    except FileNotFoundError:
        print("❌ install_cuda.py not found")
    except Exception as e:
        print(f"❌ Error installing CUDA: {e}")

def edit_configuration():
    """Edit camera configuration"""
    print("⚙️ Opening configuration editor...")
    try:
        subprocess.run([sys.executable, "edit_config.py"])
    except FileNotFoundError:
        print("❌ edit_config.py not found")
    except Exception as e:
        print(f"❌ Error editing configuration: {e}")

def test_cameras():
    """Test camera connections"""
    print("🧪 Testing camera connections...")
    try:
        subprocess.run([sys.executable, "test_camera.py"])
    except FileNotFoundError:
        print("❌ test_camera.py not found")
    except Exception as e:
        print(f"❌ Error testing cameras: {e}")

def run_heatmap():
    """Run the main heatmap detection"""
    print("🚀 Starting heatmap detection...")
    try:
        subprocess.run([sys.executable, "heatmap_main.py"])
    except FileNotFoundError:
        print("❌ heatmap_main.py not found")
    except KeyboardInterrupt:
        print("\n⏹️ Heatmap detection stopped by user")
    except Exception as e:
        print(f"❌ Error running heatmap detection: {e}")

def check_files():
    """Check if required files exist"""
    required_files = ["heatmap_main.py", "camera_config.json", "requirements.txt"]
    missing_files = []
    
    for file in required_files:
        if not os.path.exists(file):
            missing_files.append(file)
    
    if missing_files:
        print("❌ Missing required files:")
        for file in missing_files:
            print(f"   - {file}")
        return False
    
    return True

def main():
    """Main launcher function"""
    if not check_files():
        print("\nPlease ensure all required files are present in the current directory.")
        return
    
    while True:
        print_banner()
        
        try:
            choice = input("Select an option (1-6): ").strip()
            
            if choice == "1":
                run_heatmap()
            elif choice == "2":
                test_cameras()
            elif choice == "3":
                install_dependencies()
            elif choice == "4":
                install_cuda()
            elif choice == "5":
                edit_configuration()
            elif choice == "6":
                print("👋 Goodbye!")
                break
            else:
                print("❌ Invalid option. Please select 1-6.")
                
        except KeyboardInterrupt:
            print("\n👋 Goodbye!")
            break
        except Exception as e:
            print(f"❌ Error: {e}")
        
        input("\nPress Enter to continue...")

if __name__ == "__main__":
    main()
