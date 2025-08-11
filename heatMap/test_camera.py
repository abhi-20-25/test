import cv2
import json
import os
from datetime import datetime

def test_camera_connection(rtsp_url, camera_name):
    """Test RTSP camera connection"""
    print(f"🔍 Testing RTSP connection for {camera_name}...")
    print(f"URL: {rtsp_url}")
    
    try:
        cap = cv2.VideoCapture(rtsp_url)
        if cap.isOpened():
            print(f"✅ RTSP connection successful for {camera_name}")
            
            # Get camera properties
            fps = cap.get(cv2.CAP_PROP_FPS)
            width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
            height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
            
            print(f"   📊 FPS: {fps}")
            print(f"   📐 Resolution: {width}x{height}")
            
            # Try to read a frame
            ret, frame = cap.read()
            if ret:
                print(f"   ✅ Frame read successful")
                
                # Save test frame
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                test_file = f"test_frame_{camera_name}_{timestamp}.jpg"
                cv2.imwrite(test_file, frame)
                print(f"   💾 Test frame saved: {test_file}")
            else:
                print(f"   ❌ Failed to read frame")
            
            cap.release()
            return True
        else:
            print(f"❌ RTSP connection failed for {camera_name}")
            cap.release()
            return False
            
    except Exception as e:
        print(f"❌ Error testing RTSP for {camera_name}: {e}")
        return False

def test_fallback_video(video_path, camera_name):
    """Test fallback video file"""
    print(f"🎬 Testing fallback video for {camera_name}...")
    print(f"Path: {video_path}")
    
    if not os.path.exists(video_path):
        print(f"❌ Video file not found: {video_path}")
        return False
    
    try:
        cap = cv2.VideoCapture(video_path)
        if cap.isOpened():
            print(f"✅ Video file opened successfully for {camera_name}")
            
            # Get video properties
            fps = cap.get(cv2.CAP_PROP_FPS)
            width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
            height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
            frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
            duration = frame_count / fps if fps > 0 else 0
            
            print(f"   📊 FPS: {fps}")
            print(f"   📐 Resolution: {width}x{height}")
            print(f"   🎞️ Total frames: {frame_count}")
            print(f"   ⏱️ Duration: {duration:.2f} seconds")
            
            cap.release()
            return True
        else:
            print(f"❌ Failed to open video file for {camera_name}")
            cap.release()
            return False
            
    except Exception as e:
        print(f"❌ Error testing video for {camera_name}: {e}")
        return False

def main():
    """Test all cameras in configuration"""
    print("🧪 Camera Connection Test")
    print("=" * 40)
    
    # Load configuration
    config_file = "camera_config.json"
    if not os.path.exists(config_file):
        print(f"❌ Configuration file not found: {config_file}")
        return
    
    try:
        with open(config_file, 'r') as f:
            config = json.load(f)
    except Exception as e:
        print(f"❌ Error reading configuration: {e}")
        return
    
    # Test each camera
    for camera in config["cameras"]:
        camera_name = camera["name"]
        enabled = camera.get("enabled", True)
        
        print(f"\n📹 Camera: {camera_name}")
        print(f"Status: {'🟢 Enabled' if enabled else '🔴 Disabled'}")
        
        if not enabled:
            print("   ⏭️ Skipping disabled camera")
            continue
        
        # Test RTSP connection
        rtsp_url = camera.get("rtsp_url")
        if rtsp_url:
            rtsp_success = test_camera_connection(rtsp_url, camera_name)
        else:
            print("   ⚠️ No RTSP URL configured")
            rtsp_success = False
        
        # Test fallback video
        fallback_video = camera.get("fallback_video")
        if fallback_video:
            video_success = test_fallback_video(fallback_video, camera_name)
        else:
            print("   ⚠️ No fallback video configured")
            video_success = False
        
        # Summary
        if rtsp_success or video_success:
            print(f"   ✅ {camera_name} has at least one working source")
        else:
            print(f"   ❌ {camera_name} has no working sources")
    
    print("\n" + "=" * 40)
    print("🏁 Camera test completed")

if __name__ == "__main__":
    main()
