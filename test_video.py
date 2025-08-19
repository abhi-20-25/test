#!/usr/bin/env python3
"""
Test script to verify video file can be opened
"""

import cv2
import os

def test_video():
    """Test if video file can be opened"""
    video_path = "yolo11_seg_fire_alert_msg/vid.mp4"
    
    if not os.path.exists(video_path):
        print(f"Video file not found: {video_path}")
        return False
    
    print(f"Testing video file: {video_path}")
    
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        print("Failed to open video file")
        return False
    
    print("✅ Video file opened successfully")
    
    # Get video properties
    fps = cap.get(cv2.CAP_PROP_FPS)
    frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    
    print(f"FPS: {fps}")
    print(f"Frame count: {frame_count}")
    print(f"Resolution: {width}x{height}")
    
    # Read first frame
    ret, frame = cap.read()
    if ret:
        print("✅ Successfully read first frame")
        print(f"Frame shape: {frame.shape}")
    else:
        print("❌ Failed to read first frame")
    
    cap.release()
    return True

if __name__ == "__main__":
    test_video()
