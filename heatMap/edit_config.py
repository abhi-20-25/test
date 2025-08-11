#!/usr/bin/env python3
"""
Camera Configuration Editor
Simple tool to edit camera configuration
"""

import json
import os
import sys

def load_config():
    """Load current configuration"""
    config_file = "camera_config.json"
    if os.path.exists(config_file):
        try:
            with open(config_file, 'r') as f:
                return json.load(f)
        except Exception as e:
            print(f"❌ Error reading config: {e}")
            return None
    else:
        print("❌ Configuration file not found")
        return None

def save_config(config):
    """Save configuration to file"""
    config_file = "camera_config.json"
    try:
        with open(config_file, 'w') as f:
            json.dump(config, f, indent=4)
        print("✅ Configuration saved successfully")
        return True
    except Exception as e:
        print(f"❌ Error saving config: {e}")
        return False

def print_cameras(config):
    """Print current camera configuration"""
    print("\n📹 Current Cameras:")
    print("-" * 50)
    
    for i, camera in enumerate(config["cameras"], 1):
        status = "🟢 Enabled" if camera.get("enabled", True) else "🔴 Disabled"
        print(f"{i}. {camera['name']} - {status}")
        print(f"   RTSP: {camera.get('rtsp_url', 'Not set')}")
        print(f"   Fallback: {camera.get('fallback_video', 'Not set')}")
        print()

def add_camera(config):
    """Add a new camera"""
    print("\n➕ Adding New Camera")
    print("-" * 30)
    
    name = input("Camera name: ").strip()
    if not name:
        print("❌ Camera name is required")
        return config
    
    rtsp_url = input("RTSP URL (optional): ").strip()
    fallback_video = input("Fallback video file (optional): ").strip()
    enabled = input("Enable camera? (y/n, default: y): ").strip().lower() != 'n'
    
    new_camera = {
        "name": name,
        "enabled": enabled
    }
    
    if rtsp_url:
        new_camera["rtsp_url"] = rtsp_url
    if fallback_video:
        new_camera["fallback_video"] = fallback_video
    
    config["cameras"].append(new_camera)
    print(f"✅ Added camera: {name}")
    return config

def edit_camera(config):
    """Edit existing camera"""
    print_cameras(config)
    
    try:
        choice = int(input("\nSelect camera to edit (number): ")) - 1
        if 0 <= choice < len(config["cameras"]):
            camera = config["cameras"][choice]
            print(f"\n✏️ Editing: {camera['name']}")
            print("-" * 30)
            
            # Edit name
            new_name = input(f"Name ({camera['name']}): ").strip()
            if new_name:
                camera["name"] = new_name
            
            # Edit RTSP URL
            current_rtsp = camera.get("rtsp_url", "")
            new_rtsp = input(f"RTSP URL ({current_rtsp}): ").strip()
            if new_rtsp:
                camera["rtsp_url"] = new_rtsp
            elif new_rtsp == "" and current_rtsp:
                camera.pop("rtsp_url", None)
            
            # Edit fallback video
            current_fallback = camera.get("fallback_video", "")
            new_fallback = input(f"Fallback video ({current_fallback}): ").strip()
            if new_fallback:
                camera["fallback_video"] = new_fallback
            elif new_fallback == "" and current_fallback:
                camera.pop("fallback_video", None)
            
            # Edit enabled status
            current_enabled = camera.get("enabled", True)
            enabled_input = input(f"Enabled (y/n, current: {'y' if current_enabled else 'n'}): ").strip().lower()
            if enabled_input in ['y', 'n']:
                camera["enabled"] = enabled_input == 'y'
            
            print(f"✅ Updated camera: {camera['name']}")
        else:
            print("❌ Invalid camera number")
    except ValueError:
        print("❌ Please enter a valid number")
    
    return config

def delete_camera(config):
    """Delete a camera"""
    print_cameras(config)
    
    try:
        choice = int(input("\nSelect camera to delete (number): ")) - 1
        if 0 <= choice < len(config["cameras"]):
            camera_name = config["cameras"][choice]["name"]
            confirm = input(f"Are you sure you want to delete '{camera_name}'? (y/n): ").strip().lower()
            if confirm == 'y':
                deleted_camera = config["cameras"].pop(choice)
                print(f"✅ Deleted camera: {deleted_camera['name']}")
            else:
                print("❌ Deletion cancelled")
        else:
            print("❌ Invalid camera number")
    except ValueError:
        print("❌ Please enter a valid number")
    
    return config

def edit_settings(config):
    """Edit general settings"""
    print("\n⚙️ General Settings")
    print("-" * 30)
    
    settings = config.get("settings", {})
    
    # Telegram time
    current_time = settings.get("telegram_daily_time", "20:00")
    new_time = input(f"Daily report time (HH:MM, current: {current_time}): ").strip()
    if new_time:
        settings["telegram_daily_time"] = new_time
    
    # Processing interval
    current_interval = settings.get("processing_interval", 2)
    new_interval = input(f"Processing interval (frames, current: {current_interval}): ").strip()
    if new_interval.isdigit():
        settings["processing_interval"] = int(new_interval)
    
    # Max dimension
    current_dim = settings.get("max_dimension", 640)
    new_dim = input(f"Max dimension (pixels, current: {current_dim}): ").strip()
    if new_dim.isdigit():
        settings["max_dimension"] = int(new_dim)
    
    config["settings"] = settings
    print("✅ Settings updated")
    return config

def main():
    """Main configuration editor"""
    print("⚙️ Camera Configuration Editor")
    print("=" * 40)
    
    config = load_config()
    if config is None:
        return
    
    while True:
        print("\nOptions:")
        print("1. View cameras")
        print("2. Add camera")
        print("3. Edit camera")
        print("4. Delete camera")
        print("5. Edit settings")
        print("6. Save and exit")
        print("7. Exit without saving")
        
        try:
            choice = input("\nSelect option (1-7): ").strip()
            
            if choice == "1":
                print_cameras(config)
            elif choice == "2":
                config = add_camera(config)
            elif choice == "3":
                config = edit_camera(config)
            elif choice == "4":
                config = delete_camera(config)
            elif choice == "5":
                config = edit_settings(config)
            elif choice == "6":
                if save_config(config):
                    print("👋 Configuration saved. Goodbye!")
                    break
            elif choice == "7":
                print("👋 Exiting without saving. Goodbye!")
                break
            else:
                print("❌ Invalid option. Please select 1-7.")
                
        except KeyboardInterrupt:
            print("\n👋 Goodbye!")
            break
        except Exception as e:
            print(f"❌ Error: {e}")

if __name__ == "__main__":
    main()
