#!/usr/bin/env python3
"""
Person Fall Detection System with NVIDIA CUDA Support
All-in-one solution for real-time fall detection using multiple RTSP cameras
"""

import cv2
import numpy as np
import pandas as pd
import os
import time
import threading
import json
import requests
import argparse
import logging
from ultralytics import YOLO
import cvzone
from datetime import datetime
import torch

# Add parent directory to path for unified notification service
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Import unified notification service
from unified_notification_service import get_notification_service

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('fall_detection.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class FallDetectionSystem:
    def __init__(self):
        """Initialize the Fall Detection System with NVIDIA CUDA support"""
        self.config = self.load_config()
        self.model = self.load_model()
        self.class_list = self.load_class_list()
        self.fall_detections = {}
        self.telegram_sent = {}
        self.running = False
        self.threads = []
        
        # Initialize unified notification service
        self.notification_service = None
        try:
            self.notification_service = get_notification_service()
            logger.info("✅ Unified notification service initialized")
        except Exception as e:
            logger.warning(f"❌ Notification service initialization failed: {e}")
        
        # Create directories
        os.makedirs(self.config['save_dir'], exist_ok=True)
        os.makedirs('logs', exist_ok=True)
        
        logger.info("Fall Detection System initialized with NVIDIA CUDA support")
    
    def load_config(self):
        """Load or create configuration"""
        default_config = {
            "model_path": "yolov10s.pt",
            "class_list_path": "coco.txt",
            "save_dir": "detections",
            "telegram": {
                "bot_token": "7843300957:AAGVv866cPiDPVD0Wrk_wwEEHDSD64Pgaqs",
                "chat_id": "-4835836048",
                "enabled": True
            },
            "nvidia_cuda": {
                "enabled": True,
                "device": 0,
                "memory_fraction": 0.8
            },
            "detection": {
                "confidence_threshold": 0.5,
                "frame_skip": 3,
                "fall_threshold": 0.0,
                "notification_cooldown": 60
            },
            "cameras": [
                {
                    "name": "Camera 1",
                    "rtsp_url": "rtsp://admin:admin123@192.168.1.100:554/stream1",
                    "enabled": False
                },
                {
                    "name": "Camera 2", 
                    "rtsp_url": "rtsp://admin:admin123@192.168.1.101:554/stream1",
                    "enabled": False
                },
                {
                    "name": "Camera 3",
                    "rtsp_url": "rtsp://admin:admin123@192.168.1.102:554/stream1", 
                    "enabled": False
                }
            ],
            "fallback_video": "fall5.mp4",
            "display": False
        }
        
        try:
            if os.path.exists("config.json"):
                with open("config.json", 'r') as f:
                    config = json.load(f)
                
                # Handle legacy config format (convert "cuda" to "nvidia_cuda")
                if "cuda" in config and "nvidia_cuda" not in config:
                    config["nvidia_cuda"] = {
                        "enabled": config["cuda"].get("enabled", True),
                        "device": config["cuda"].get("device", 0),
                        "memory_fraction": 0.8
                    }
                    # Remove old cuda section
                    del config["cuda"]
                
                # Ensure all required sections exist
                if "nvidia_cuda" not in config:
                    config["nvidia_cuda"] = default_config["nvidia_cuda"]
                
                logger.info("Configuration loaded from config.json")
                return config
            else:
                with open("config.json", 'w') as f:
                    json.dump(default_config, f, indent=4)
                logger.info("Default configuration created")
                return default_config
        except Exception as e:
            logger.error(f"Error loading config: {e}")
            return default_config
    
    def setup_nvidia_cuda(self):
        """Setup NVIDIA CUDA with proper configuration"""
        try:
            if not torch.cuda.is_available():
                logger.warning("NVIDIA CUDA not available, using CPU")
                return False
            
            # Get CUDA device info
            device_count = torch.cuda.device_count()
            logger.info(f"Found {device_count} NVIDIA GPU(s)")
            
            for i in range(device_count):
                gpu_name = torch.cuda.get_device_name(i)
                gpu_memory = torch.cuda.get_device_properties(i).total_memory / 1024**3
                logger.info(f"GPU {i}: {gpu_name} ({gpu_memory:.1f} GB)")
            
            # Set CUDA device
            device_id = self.config['nvidia_cuda']['device']
            if device_id >= device_count:
                logger.warning(f"CUDA device {device_id} not available, using device 0")
                device_id = 0
            
            torch.cuda.set_device(device_id)
            torch.cuda.empty_cache()
            
            # Set memory fraction (only if supported)
            try:
                memory_fraction = self.config['nvidia_cuda']['memory_fraction']
                torch.cuda.set_per_process_memory_fraction(memory_fraction)
            except Exception as mem_error:
                logger.warning(f"Memory fraction setting failed: {mem_error}")
            
            logger.info(f"Using NVIDIA GPU {device_id}: {torch.cuda.get_device_name(device_id)}")
            return True
            
        except Exception as e:
            logger.error(f"CUDA setup failed: {e}")
            return False
    
    def load_model(self):
        """Load YOLO model with NVIDIA CUDA optimization"""
        try:
            model = YOLO(self.config['model_path'])
            
            # Setup NVIDIA CUDA
            cuda_available = self.setup_nvidia_cuda()
            
            if cuda_available and self.config['nvidia_cuda']['enabled']:
                device_id = self.config['nvidia_cuda']['device']
                model.to(f'cuda:{device_id}')
                
                # Optimize for inference
                model.fuse()
                
                logger.info(f"Model loaded on NVIDIA GPU {device_id}")
            else:
                model.to('cpu')
                logger.info("Model loaded on CPU")
            
            return model
        except Exception as e:
            logger.error(f"Error loading model: {e}")
            raise
    
    def load_class_list(self):
        """Load class list from file"""
        try:
            with open(self.config['class_list_path'], 'r') as f:
                class_list = f.read().split('\n')
            return class_list
        except Exception as e:
            logger.error(f"Error loading class list: {e}")
            return ['person']
    
    def detect_fall(self, frame, camera_name):
        """Detect fall in frame using NVIDIA CUDA acceleration"""
        try:
            # Run inference with CUDA optimization
            results = self.model(frame, conf=self.config['detection']['confidence_threshold'])
            
            if len(results) == 0:
                return False
            
            a = results[0].boxes.data
            px = pd.DataFrame(a.cpu().numpy()).astype("float")
            
            fall_detected = False
            
            for index, row in px.iterrows():
                x1, y1, x2, y2, conf, d = int(row[0]), int(row[1]), int(row[2]), int(row[3]), row[4], int(row[5])
                
                if d < len(self.class_list) and self.class_list[d] == 'person':
                    h = y2 - y1
                    w = x2 - x1
                    thresh = h - w
                    
                    if thresh < self.config['detection']['fall_threshold']:
                        # Fall detected
                        cvzone.putTextRect(frame, 'FALL DETECTED', (x1, y1), 1, 1, colorR=(0, 0, 255))
                        cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 0, 255), 2)
                        fall_detected = True
                    else:
                        # Normal person
                        cvzone.putTextRect(frame, 'person', (x1, y1), 1, 1)
                        cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
            
            return fall_detected
            
        except Exception as e:
            logger.error(f"Error in fall detection: {e}")
            return False
    
    def send_fall_detection_notification(self, camera_name, frame, timestamp, confidence_score=None):
        """Send fall detection notification using unified notification service"""
        try:
            if self.notification_service:
                # Create metadata
                metadata = {
                    'timestamp': timestamp,
                    'detection_threshold': self.config['detection']['fall_threshold'],
                    'confidence_threshold': self.config['detection']['confidence_threshold'],
                    'model_path': self.config['model_path']
                }
                
                # Send notification through unified service
                self.notification_service.send_fall_detection(
                    camera_id=camera_name,
                    frame=frame,
                    confidence_score=confidence_score,
                    fall_type='general',
                    metadata=metadata
                )
                
                logger.info(f"🚨 Fall detection notification sent for {camera_name}")
            else:
                logger.error("❌ Notification service not available")
        except Exception as e:
            logger.error(f"❌ Failed to send fall detection notification: {e}")
            
            # Store failed attempt in database if available
            if self.db:
                try:
                    result = self.db.store_fall_alert(
                        frame=frame,
                        camera_name=camera_name,
                        metadata={
                            'timestamp': timestamp,
                            'telegram_success': False,
                            'error': str(e)
                        }
                    )
                    logger.info(f"✅ Failed fall detection stored in database: {result}")
                except Exception as db_error:
                    logger.error(f"❌ Failed to store failed detection in database: {db_error}")
    
    def process_camera_stream(self, camera_config):
        """Process a single camera stream with NVIDIA CUDA acceleration"""
        camera_name = camera_config['name']
        rtsp_url = camera_config['rtsp_url']
        
        logger.info(f"Starting processing for camera: {camera_name}")
        
        try:
            cap = cv2.VideoCapture(rtsp_url)
            
            if not cap.isOpened():
                logger.error(f"Failed to open camera: {camera_name}")
                return
            
            fps = cap.get(cv2.CAP_PROP_FPS)
            if fps <= 0:
                fps = 25
            
            frame_count = 0
            last_notification_time = 0
            
            while self.running:
                ret, frame = cap.read()
                if not ret:
                    logger.warning(f"Failed to read frame from {camera_name}")
                    time.sleep(1)
                    continue
                
                frame_count += 1
                if frame_count % self.config['detection']['frame_skip'] != 0:
                    continue
                
                # Resize frame for processing
                frame = cv2.resize(frame, (1020, 600))
                
                # Detect fall with CUDA acceleration
                fall_detected = self.detect_fall(frame, camera_name)
                
                if fall_detected:
                    current_time = time.time()
                    
                    # Check cooldown period
                    if current_time - last_notification_time > self.config['detection']['notification_cooldown']:
                        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                        self.send_fall_detection_notification(camera_name, frame, timestamp)
                        last_notification_time = current_time
                
                # Display frame (optional)
                if self.config.get('display', False):
                    cv2.imshow(f"Camera: {camera_name}", frame)
                    if cv2.waitKey(1) & 0xFF == ord('q'):
                        break
            
            cap.release()
            if self.config.get('display', False):
                cv2.destroyWindow(f"Camera: {camera_name}")
                
        except Exception as e:
            logger.error(f"Error processing camera {camera_name}: {e}")
    
    def process_video_file(self, video_path):
        """Process a video file as fallback with CUDA acceleration"""
        logger.info(f"Processing video file: {video_path}")
        
        try:
            cap = cv2.VideoCapture(video_path)
            
            if not cap.isOpened():
                logger.error(f"Failed to open video file: {video_path}")
                return
            
            fps = cap.get(cv2.CAP_PROP_FPS)
            frame_count = 0
            last_notification_time = 0
            
            while self.running:
                ret, frame = cap.read()
                if not ret:
                    break
                
                frame_count += 1
                if frame_count % self.config['detection']['frame_skip'] != 0:
                    continue
                
                frame = cv2.resize(frame, (1020, 600))
                
                fall_detected = self.detect_fall(frame, "Video File")
                
                if fall_detected:
                    current_time = time.time()
                    if current_time - last_notification_time > self.config['detection']['notification_cooldown']:
                        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                        self.send_fall_detection_notification("Video File", frame, timestamp)
                        last_notification_time = current_time
                
                if self.config.get('display', False):
                    cv2.imshow("Video File", frame)
                    if cv2.waitKey(1) & 0xFF == ord('q'):
                        break
            
            cap.release()
            if self.config.get('display', False):
                cv2.destroyWindow("Video File")
                
        except Exception as e:
            logger.error(f"Error processing video file: {e}")
    
    def setup_cameras_interactive(self):
        """Interactive camera setup"""
        print("🎥 RTSP Camera Setup")
        print("=" * 40)
        
        cameras = []
        
        while True:
            print(f"\nCamera {len(cameras) + 1}:")
            name = input("Camera name (or 'done' to finish): ").strip()
            
            if name.lower() == 'done':
                break
                
            if not name:
                print("❌ Camera name cannot be empty")
                continue
            
            print("\nCommon RTSP URL patterns:")
            print("1. rtsp://username:password@ip:port/stream")
            print("2. rtsp://username:password@ip:port/h264Preview_01_main")
            print("3. rtsp://username:password@ip:port/cam/realmonitor?channel=1&subtype=0")
            
            rtsp_url = input("Enter RTSP URL: ").strip()
            
            if not rtsp_url:
                print("❌ RTSP URL cannot be empty")
                continue
            
            # Test connection
            print("🔍 Testing connection...")
            cap = cv2.VideoCapture(rtsp_url)
            if cap.isOpened():
                ret, frame = cap.read()
                cap.release()
                if ret:
                    print("✅ Connection successful!")
                    enabled = True
                else:
                    print("❌ Connection failed")
                    enabled = input("Enable anyway? (y/n): ").lower().startswith('y')
            else:
                print("❌ Connection failed")
                enabled = input("Enable anyway? (y/n): ").lower().startswith('y')
            
            camera_config = {
                "name": name,
                "rtsp_url": rtsp_url,
                "enabled": enabled
            }
            
            cameras.append(camera_config)
            print(f"✅ Added camera: {name}")
        
        self.config['cameras'] = cameras
        
        # Save updated config
        with open("config.json", 'w') as f:
            json.dump(self.config, f, indent=4)
        
        print(f"\n✅ Configuration saved")
        print(f"📊 Cameras configured: {len(cameras)}")
    
    def setup_telegram_interactive(self):
        """Interactive Telegram setup"""
        print("📱 Telegram Bot Setup")
        print("=" * 40)
        
        print("To get a Telegram bot token:")
        print("1. Message @BotFather on Telegram")
        print("2. Send /newbot and follow instructions")
        print("3. Copy the bot token")
        
        bot_token = input("Enter your Telegram bot token: ").strip()
        if bot_token:
            self.config['telegram']['bot_token'] = bot_token
        
        print("\nTo get your chat ID:")
        print("1. Add your bot to a group or start a chat with it")
        print("2. Send a message to the bot")
        print("3. Visit: https://api.telegram.org/bot<YOUR_BOT_TOKEN>/getUpdates")
        print("4. Look for 'chat' -> 'id' in the response")
        
        chat_id = input("Enter your chat ID: ").strip()
        if chat_id:
            self.config['telegram']['chat_id'] = chat_id
            self.config['telegram']['enabled'] = True
        
        # Save updated config
        with open("config.json", 'w') as f:
            json.dump(self.config, f, indent=4)
        
        print("✅ Telegram configuration saved")
    
    def start(self):
        """Start the fall detection system"""
        self.running = True
        logger.info("Starting Fall Detection System with NVIDIA CUDA...")
        
        # Check for available cameras
        available_cameras = [cam for cam in self.config['cameras'] if cam['enabled']]
        
        if available_cameras:
            # Start threads for each camera
            for camera_config in available_cameras:
                thread = threading.Thread(
                    target=self.process_camera_stream,
                    args=(camera_config,),
                    daemon=True
                )
                thread.start()
                self.threads.append(thread)
                logger.info(f"Started thread for camera: {camera_config['name']}")
        else:
            # Use fallback video
            logger.info("No RTSP cameras available, using fallback video")
            fallback_video = self.config.get('fallback_video', 'fall5.mp4')
            if os.path.exists(fallback_video):
                thread = threading.Thread(
                    target=self.process_video_file,
                    args=(fallback_video,),
                    daemon=True
                )
                thread.start()
                self.threads.append(thread)
            else:
                logger.error(f"Fallback video not found: {fallback_video}")
                return
        
        try:
            # Wait for threads to complete
            for thread in self.threads:
                thread.join()
        except KeyboardInterrupt:
            logger.info("Shutting down...")
            self.stop()
    
    def stop(self):
        """Stop the fall detection system"""
        self.running = False
        logger.info("Fall Detection System stopped")

def main():
    parser = argparse.ArgumentParser(description='Person Fall Detection System with NVIDIA CUDA')
    parser.add_argument('--setup', action='store_true', help='Run interactive setup')
    parser.add_argument('--cameras', action='store_true', help='Setup cameras only')
    parser.add_argument('--telegram', action='store_true', help='Setup Telegram only')
    parser.add_argument('--display', action='store_true', help='Display video streams')
    parser.add_argument('--cuda', action='store_true', help='Enable NVIDIA CUDA acceleration')
    parser.add_argument('--device', type=int, default=0, help='CUDA device ID')
    
    args = parser.parse_args()
    
    # Create fall detection system
    system = FallDetectionSystem()
    
    # Update config based on command line arguments
    if args.display:
        system.config['display'] = True
    if args.cuda:
        # Ensure nvidia_cuda section exists
        if 'nvidia_cuda' not in system.config:
            system.config['nvidia_cuda'] = {
                "enabled": True,
                "device": 0,
                "memory_fraction": 0.8
            }
        system.config['nvidia_cuda']['enabled'] = True
        system.config['nvidia_cuda']['device'] = args.device
    
    # Run setup if requested
    if args.setup or args.cameras:
        system.setup_cameras_interactive()
    
    if args.setup or args.telegram:
        system.setup_telegram_interactive()
    
    # Save updated config
    with open("config.json", 'w') as f:
        json.dump(system.config, f, indent=4)
    
    try:
        system.start()
    except KeyboardInterrupt:
        logger.info("Interrupted by user")
    finally:
        system.stop()

if __name__ == "__main__":
    main()
