#!/usr/bin/env python3
"""
QPOS Display Off Detection System with NVIDIA CUDA Support
All-in-one solution for real-time QPOS display monitoring using multiple RTSP cameras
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
import sys

# Add parent directory to path for database import
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Import unified notification service
from unified_notification_service import get_notification_service

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('qpos_detection.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class QPOSDetectionSystem:
    def __init__(self):
        """Initialize the QPOS Display Off Detection System with NVIDIA CUDA support"""
        self.config = self.load_config()
        self.model = self.load_model()
        self.display_off_detections = {}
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
        
        logger.info("QPOS Display Off Detection System initialized with NVIDIA CUDA support")
    
    def load_config(self):
        """Load or create configuration"""
        default_config = {
            "model_path": "best.pt",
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
                "confidence_threshold": 0.3,
                "frame_skip": 1,
                "immediate_notification": True,
                "followup_delay": 3,
                "notification_limit": 2,
                "ignore_duration": 15
            },
            "cameras": [
                {
                    "name": "QPOS Camera 1",
                    "rtsp_url": "rtsp://admin:admin123@192.168.1.100:554/stream1",
                    "enabled": False
                },
                {
                    "name": "QPOS Camera 2", 
                    "rtsp_url": "rtsp://admin:admin123@192.168.1.101:554/stream1",
                    "enabled": False
                },
                {
                    "name": "QPOS Camera 3",
                    "rtsp_url": "rtsp://admin:admin123@192.168.1.102:554/stream1", 
                    "enabled": False
                }
            ],
            "fallback_video": "issue.mp4",
            "display": False
        }
        
        try:
            if os.path.exists("config.json"):
                with open("config.json", 'r') as f:
                    config = json.load(f)
                
                # Handle legacy config format (convert "cuda" to "nvidia_cuda")
                if "cuda" in config and "nvidia_cuda" not in config:
                    config["nvidia_cuda"] = {
                        "enabled": config.get("cuda", True),
                        "device": 0,
                        "memory_fraction": 0.8
                    }
                    del config["cuda"]
                
                # Merge with default config to ensure all keys exist
                for key, value in default_config.items():
                    if key not in config:
                        config[key] = value
                    elif isinstance(value, dict) and isinstance(config[key], dict):
                        for sub_key, sub_value in value.items():
                            if sub_key not in config[key]:
                                config[key][sub_key] = sub_value
                
                return config
            else:
                # Create default config file
                with open("config.json", 'w') as f:
                    json.dump(default_config, f, indent=4)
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
    
    def detect_qpos_display(self, frame, camera_name):
        """Detect QPOS display status using exact original working logic"""
        try:
            # Use exact same logic as original test.py - NO confidence threshold
            results = self.model(frame)
            
            # Check if monitor/display is detected (exact original logic)
            screen_detected = False
            for result in results:
                for box in result.boxes:
                    cls = int(box.cls[0])
                    if cls == 0:  # Monitor class
                        screen_detected = True
                        # Draw bounding box
                        x1, y1, x2, y2 = box.xyxy[0]
                        x1, y1, x2, y2 = int(x1), int(y1), int(x2), int(y2)
                        cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
                        label = "Monitor"
                        cv2.putText(frame, label, (x1, y1 - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
                        break
                
                if screen_detected:
                    break
            
            # Log detection status
            if screen_detected:
                logger.debug(f"Display DETECTED in {camera_name}")
            else:
                logger.debug(f"Display NOT DETECTED in {camera_name}")
            
            return screen_detected
            
        except Exception as e:
            logger.error(f"Error detecting QPOS display in {camera_name}: {e}")
            return False
    

    
    def store_qpos_event_in_database(self, camera_name, event_type, photo_path=None, metadata=None):
        """Store QPOS event in database for frontend display"""
        try:
            if not self.db:
                logger.warning("Database not available, skipping event storage")
                return None
            
            # Store photo first if provided
            photo_id = None
            if photo_path and os.path.exists(photo_path):
                try:
                    with open(photo_path, 'rb') as f:
                        photo_data = f.read()
                    
                    # Store photo in database
                    photo_id = self.db.store_telegram_photo(
                        app_name="qpos_detection",
                        camera_id=camera_name,
                        photo_data=photo_data,
                        caption=f"QPOS {event_type} - {camera_name}",
                        detection_type=event_type
                    )
                    logger.info(f"Photo stored in database with ID: {photo_id}")
                except Exception as e:
                    logger.error(f"Failed to store photo in database: {e}")
            
            # Store QPOS event
            event_id = self.db.store_qpos_event(
                camera_id=camera_name,
                event_type=event_type,
                photo_id=photo_id,
                metadata=metadata
            )
            
            logger.info(f"QPOS event stored in database with ID: {event_id}")
            return event_id
            
        except Exception as e:
            logger.error(f"Error storing QPOS event in database: {e}")
            return None

    def send_qpos_notification(self, camera_name, frame, timestamp, status="OFF"):
        """Send QPOS notification using unified notification service"""
        try:
            if self.notification_service:
                # Create metadata
                metadata = {
                    'timestamp': timestamp,
                    'status': status,
                    'model_path': self.config['model_path'],
                    'detection_threshold': self.config['detection']['display_off_threshold']
                }
                
                # Send notification through unified service
                self.notification_service.send_qpos_event(
                    camera_id=camera_name,
                    frame=frame,
                    event_type=f"display_{status.lower()}",
                    status=status,
                    metadata=metadata
                )
                
                # Write to log file
                log_filename = f"qpos_log_{camera_name}_{datetime.now().strftime('%Y%m%d')}.txt"
                log_path = os.path.join('logs', log_filename)
                with open(log_path, 'a') as f:
                    f.write(f"{timestamp} - {camera_name} - Display {status}\n")
                
                logger.info(f"💳 QPOS notification sent for {camera_name} - Display {status}")
            else:
                logger.error("❌ Notification service not available")
            
            # Send log file to Telegram
            url = f"https://api.telegram.org/bot{self.config['telegram']['bot_token']}/sendDocument"
            with open(log_path, 'rb') as log_file:
                data = {
                    'chat_id': self.config['telegram']['chat_id'],
                    'caption': f"QPOS Log - {camera_name}"
                }
                files = {'document': log_file}
                requests.post(url, data=data, files=files)
            
        except Exception as e:
            logger.error(f"Error sending Telegram notification: {e}")
    
    def process_camera_stream(self, camera_config):
        """Process a single camera stream with NVIDIA CUDA acceleration"""
        camera_name = camera_config['name']
        rtsp_url = camera_config['rtsp_url']
        
        logger.info(f"Starting processing for camera: {camera_name}")
        
        try:
            cap = cv2.VideoCapture(rtsp_url)
            
            # Set buffer size to prevent stuttering
            cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
            
            if not cap.isOpened():
                logger.error(f"Failed to open camera: {camera_name}")
                return
            
            fps = cap.get(cv2.CAP_PROP_FPS)
            if fps <= 0:
                fps = 25
            
            frame_count = 0
            last_off_notification_time = 0  # Track last OFF notification time for each camera
            screen_was_on = True  # Assume screen starts ON
            off_start_time = None
            immediate_notification_sent = False  # Track if immediate notification was sent
            notification_count = 0  # Track number of notifications sent
            ignore_detections_until = 0  # Time until we stop ignoring detections
            
            consecutive_failures = 0
            max_failures = 5
            
            while self.running:
                try:
                    ret, frame = cap.read()
                    if not ret:
                        consecutive_failures += 1
                        logger.warning(f"Failed to read frame from {camera_name} ({consecutive_failures}/{max_failures}), attempting to reconnect...")
                        
                        if consecutive_failures >= max_failures:
                            logger.error(f"Too many consecutive failures for {camera_name}, stopping this camera")
                            break
                        
                        cap.release()
                        time.sleep(2)
                        cap = cv2.VideoCapture(rtsp_url)
                        cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
                        if not cap.isOpened():
                            logger.error(f"Failed to reconnect to {camera_name}")
                            time.sleep(5)
                            continue
                        logger.info(f"Reconnected to {camera_name}")
                        continue
                    
                    consecutive_failures = 0  # Reset failure counter on successful read
                    
                    frame_count += 1
                    if frame_count % self.config['detection']['frame_skip'] != 0:
                        continue
                    
                    # Resize frame for processing (with error handling)
                    try:
                        frame = cv2.resize(frame, (1020, 600))
                    except Exception as resize_error:
                        logger.warning(f"Frame resize error for {camera_name}: {resize_error}")
                        continue
                    
                    # Detect QPOS display using exact original logic
                    screen_detected = self.detect_qpos_display(frame, camera_name)
                    
                    current_time = time.time()
                    
                    # Log current state for debugging
                    logger.debug(f"{camera_name}: screen_was_on={screen_was_on}, screen_detected={screen_detected}, frame={frame_count}")
                    
                    # If screen was ON and now not detected (OFF detection) - EXACT ORIGINAL LOGIC
                    if screen_was_on and not screen_detected:
                        # Check if we should ignore this detection
                        if current_time < ignore_detections_until:
                            logger.debug(f"Ignoring OFF detection for {camera_name} (cooldown active)")
                            screen_was_on = False
                            continue
                        
                        if off_start_time is None:
                            off_start_time = current_time
                            immediate_notification_sent = False
                            logger.info(f"OFF detection started for {camera_name} at frame {frame_count}")
                            
                            # Send immediate notification
                            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                            logger.info(f"Sending IMMEDIATE OFF notification for {camera_name}")
                            self.send_qpos_notification(camera_name, frame, timestamp, "OFF - IMMEDIATE")
                            last_off_notification_time = current_time
                            notification_count += 1
                        
                        # Send follow-up notification after 3 seconds if not already sent
                        off_duration = current_time - off_start_time
                        if off_duration >= 3.0 and not immediate_notification_sent:
                            time_since_last = current_time - last_off_notification_time
                            if time_since_last >= 3.0:
                                timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                                logger.info(f"Sending FOLLOW-UP OFF notification for {camera_name} - OFF for {off_duration:.2f}s")
                                self.send_qpos_notification(camera_name, frame, timestamp, "OFF - CONFIRMED")
                                last_off_notification_time = current_time
                                immediate_notification_sent = True
                                notification_count += 1
                                logger.info(f"Follow-up OFF notification sent for {camera_name} at {timestamp}")
                        
                        # Check if we've sent 2 notifications and should start ignoring
                        if notification_count >= 2:
                            ignore_detections_until = current_time + 15  # Ignore for 15 seconds
                            notification_count = 0  # Reset counter
                            logger.info(f"Sent 2 notifications for {camera_name}, ignoring next detections for 15 seconds")
                        
                        screen_was_on = False
                    
                    # If screen was OFF and now detected again (ON detection - store in database)
                    elif not screen_was_on and screen_detected:
                        screen_was_on = True
                        off_start_time = None
                        immediate_notification_sent = False
                        logger.info(f"Display back ON for {camera_name}")
                        
                        # Store ON event in database for frontend
                        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                        metadata = {
                            'timestamp': timestamp,
                            'status': 'ON',
                            'off_duration': current_time - off_start_time if off_start_time else None
                        }
                        self.store_qpos_event_in_database(camera_name, "display_on", None, metadata)
                    
                    # Display frame (optional)
                    if self.config.get('display', False):
                        cv2.imshow(f"QPOS Camera: {camera_name}", frame)
                        if cv2.waitKey(1) & 0xFF == ord('q'):
                            break
                            
                except Exception as e:
                    logger.error(f"Error processing frame for {camera_name}: {e}")
                    time.sleep(0.1)  # Short delay to prevent CPU overload
                    continue
            
            cap.release()
            if self.config.get('display', False):
                cv2.destroyWindow(f"QPOS Camera: {camera_name}")
                
        except Exception as e:
            logger.error(f"Error processing camera {camera_name}: {e}")
    
    def process_video_file(self, video_path):
        """Process a video file as fallback with CUDA acceleration"""
        logger.info(f"Processing video file: {video_path}")
        
        try:
            cap = cv2.VideoCapture(video_path)
            
            # Set buffer size to prevent stuttering
            cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
            
            if not cap.isOpened():
                logger.error(f"Failed to open video file: {video_path}")
                return
            
            fps = cap.get(cv2.CAP_PROP_FPS)
            frame_count = 0
            last_off_notification_time = 0  # Track last OFF notification time
            screen_was_on = True
            off_start_time = None
            immediate_notification_sent = False  # Track if immediate notification was sent
            notification_count = 0  # Track number of notifications sent
            ignore_detections_until = 0  # Time until we stop ignoring detections
            consecutive_failures = 0  # Track consecutive frame read failures
            max_failures = 10  # Maximum consecutive failures before restarting
            
            while self.running:
                try:
                    ret, frame = cap.read()
                    if not ret:
                        consecutive_failures += 1
                        logger.warning(f"Failed to read frame {consecutive_failures}/{max_failures} from video file")
                        
                        if consecutive_failures >= max_failures:
                            logger.info("End of video file reached or too many failures, restarting video")
                            break
                        
                        time.sleep(0.1)  # Short delay before retry
                        continue
                    
                    consecutive_failures = 0  # Reset failure counter on successful read
                    
                    frame_count += 1
                    if frame_count % self.config['detection']['frame_skip'] != 0:
                        continue
                    
                    # Resize frame for processing (with error handling)
                    try:
                        frame = cv2.resize(frame, (1020, 600))
                    except Exception as resize_error:
                        logger.warning(f"Frame resize error for Video File: {resize_error}")
                        continue
                    
                    screen_detected = self.detect_qpos_display(frame, "Video File")
                    
                    current_time = time.time()
                    
                    # If screen was ON and now not detected (OFF detection)
                    if screen_was_on and not screen_detected:
                        # Check if we should ignore this detection
                        if current_time < ignore_detections_until:
                            logger.debug(f"Ignoring OFF detection for Video File (cooldown active)")
                            screen_was_on = False
                            continue
                        
                        if off_start_time is None:
                            off_start_time = current_time
                            immediate_notification_sent = False
                            logger.info(f"OFF detection started for Video File at frame {frame_count}")
                            
                            # Send immediate notification
                            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                            logger.info(f"Sending IMMEDIATE OFF notification for Video File")
                            self.send_qpos_notification("Video File", frame, timestamp, "OFF - IMMEDIATE")
                            last_off_notification_time = current_time
                            notification_count += 1
                        
                        # Send follow-up notification after 3 seconds if not already sent
                        off_duration = current_time - off_start_time
                        if off_duration >= 3.0 and not immediate_notification_sent:
                            time_since_last = current_time - last_off_notification_time
                            if time_since_last >= 3.0:
                                timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                                logger.info(f"Sending FOLLOW-UP OFF notification for Video File - OFF for {off_duration:.2f}s")
                                self.send_qpos_notification("Video File", frame, timestamp, "OFF - CONFIRMED")
                                last_off_notification_time = current_time
                                immediate_notification_sent = True
                                notification_count += 1
                                logger.info(f"Follow-up OFF notification sent for Video File at {timestamp}")
                        
                        # Check if we've sent 2 notifications and should start ignoring
                        if notification_count >= 2:
                            ignore_detections_until = current_time + 15  # Ignore for 15 seconds
                            notification_count = 0  # Reset counter
                            logger.info(f"Sent 2 notifications for Video File, ignoring next detections for 15 seconds")
                        
                        screen_was_on = False
                    
                    # If screen was OFF and now detected again (ON detection - store in database)
                    elif not screen_was_on and screen_detected:
                        screen_was_on = True
                        off_start_time = None
                        immediate_notification_sent = False
                        logger.info("Display back ON for Video File")
                        
                        # Store ON event in database for frontend
                        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                        metadata = {
                            'timestamp': timestamp,
                            'status': 'ON',
                            'off_duration': current_time - off_start_time if off_start_time else None
                        }
                        self.store_qpos_event_in_database("Video File", "display_on", None, metadata)
                    
                    if self.config.get('display', False):
                        cv2.imshow("QPOS Video File", frame)
                        if cv2.waitKey(1) & 0xFF == ord('q'):
                            break
                            
                except Exception as e:
                    logger.error(f"Error processing video frame: {e}")
                    time.sleep(0.1)  # Short delay to prevent CPU overload
                    continue
            
            cap.release()
            if self.config.get('display', False):
                cv2.destroyWindow("QPOS Video File")
            
            # If system is still running, restart the video file
            if self.running:
                logger.info("Restarting video file for continuous monitoring...")
                time.sleep(2)  # Brief pause before restart
                self.process_video_file(video_path)  # Recursive call to restart
                
        except Exception as e:
            logger.error(f"Error processing video file: {e}")
            # If system is still running, try to restart after a delay
            if self.running:
                logger.info("Attempting to restart video processing after error...")
                time.sleep(5)  # Longer pause after error
                self.process_video_file(video_path)  # Recursive call to restart
    
    def setup_cameras_interactive(self):
        """Interactive camera setup"""
        print("\n=== QPOS Camera Setup ===")
        print("Configure your RTSP cameras for QPOS monitoring")
        
        cameras = []
        
        while True:
            print(f"\nCamera {len(cameras) + 1}:")
            name = input("Camera name (or 'done' to finish): ").strip()
            
            if name.lower() == 'done':
                break
            
            rtsp_url = input("RTSP URL: ").strip()
            enabled = input("Enable this camera? (y/n): ").strip().lower() == 'y'
            
            cameras.append({
                "name": name,
                "rtsp_url": rtsp_url,
                "enabled": enabled
            })
        
        if cameras:
            self.config['cameras'] = cameras
            with open("config.json", 'w') as f:
                json.dump(self.config, f, indent=4)
            print("✅ Camera configuration saved")
    
    def setup_telegram_interactive(self):
        """Interactive Telegram setup"""
        print("\n=== Telegram Setup ===")
        print("Configure Telegram notifications for QPOS alerts")
        
        bot_token = input("Telegram Bot Token: ").strip()
        chat_id = input("Telegram Chat ID: ").strip()
        enabled = input("Enable Telegram notifications? (y/n): ").strip().lower() == 'y'
        
        self.config['telegram'] = {
            "bot_token": bot_token,
            "chat_id": chat_id,
            "enabled": enabled
        }
        
        with open("config.json", 'w') as f:
            json.dump(self.config, f, indent=4)
        
        print("✅ Telegram configuration saved")
    
    def start(self):
        """Start the QPOS detection system"""
        self.running = True
        logger.info("Starting QPOS Display Off Detection System with NVIDIA CUDA...")
        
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
            fallback_video = self.config.get('fallback_video', 'issue.mp4')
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
        """Stop the QPOS detection system"""
        self.running = False
        logger.info("QPOS Display Off Detection System stopped")

def main():
    parser = argparse.ArgumentParser(description='QPOS Display Off Detection System with NVIDIA CUDA')
    parser.add_argument('--setup', action='store_true', help='Run interactive setup')
    parser.add_argument('--cameras', action='store_true', help='Setup cameras only')
    parser.add_argument('--telegram', action='store_true', help='Setup Telegram only')
    parser.add_argument('--display', action='store_true', help='Display video streams')
    parser.add_argument('--cuda', action='store_true', help='Enable NVIDIA CUDA acceleration')
    parser.add_argument('--device', type=int, default=0, help='CUDA device ID')
    parser.add_argument('--debug', action='store_true', help='Enable debug logging')
    
    args = parser.parse_args()
    
    # Create QPOS detection system
    system = QPOSDetectionSystem()
    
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
    
    # Enable debug logging if requested
    if args.debug:
        logging.getLogger().setLevel(logging.DEBUG)
        logger.info("Debug logging enabled")
    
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
