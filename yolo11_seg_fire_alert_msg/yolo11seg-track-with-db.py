#!/usr/bin/env python3
"""
Fire Detection with Database Integration
Modified version of yolo11seg-track.py that stores photos in the common database
"""

import cv2
import numpy as np
from ultralytics import YOLO
import cvzone
import requests
import threading
import time
import io
import torch
from concurrent.futures import ThreadPoolExecutor
import queue
import logging
import os
import sys
from config import *

# Add parent directory to path for database import
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Import unified notification service
from unified_notification_service import get_notification_service

# Configure logging
log_config = {
    'level': getattr(logging, LOG_LEVEL),
    'format': '%(asctime)s - %(levelname)s - %(message)s'
}

if LOG_FILE:
    log_config['filename'] = LOG_FILE

logging.basicConfig(**log_config)
logger = logging.getLogger(__name__)

# Telegram URLs
TELEGRAM_MSG_URL = f'https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage'
TELEGRAM_PHOTO_URL = f'https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendPhoto'

# Global variables for alert cooldown per stream
last_alert_times = {}

# Initialize notification service
notification_service = None

def initialize_notification_service():
    """Initialize the unified notification service"""
    global notification_service
    try:
        notification_service = get_notification_service()
        logger.info("✅ Unified notification service initialized")
    except Exception as e:
        logger.error(f"❌ Failed to initialize notification service: {e}")
        notification_service = None

def check_cuda_availability():
    """Check if CUDA is available and configure GPU settings"""
    if torch.cuda.is_available():
        gpu_name = torch.cuda.get_device_name(0)
        cuda_version = torch.version.cuda
        gpu_count = torch.cuda.device_count()
        gpu_memory = torch.cuda.get_device_properties(0).total_memory / 1024**3  # GB
        
        logger.info(f"✅ CUDA is available!")
        logger.info(f"🖥️  GPU: {gpu_name}")
        logger.info(f"📊 GPU Memory: {gpu_memory:.1f} GB")
        logger.info(f"🔧 CUDA version: {cuda_version}")
        logger.info(f"🎯 Number of GPUs: {gpu_count}")
        
        # Set CUDA device
        torch.cuda.set_device(GPU_DEVICE)
        logger.info(f"🎮 Using GPU device: {GPU_DEVICE}")
        
        # Enable CUDA optimizations
        torch.backends.cudnn.benchmark = True
        torch.backends.cudnn.deterministic = False
        
        return True
    else:
        logger.warning("❌ CUDA is not available. Using CPU.")
        logger.info("💡 To enable GPU acceleration, install CUDA and PyTorch with CUDA support")
        return False

def send_fire_detection_alert(frame, stream_name, confidence_score=None):
    """Send fire detection alert using unified notification service"""
    try:
        if notification_service:
            # Add metadata
            metadata = {
                'gpu_used': USE_GPU and torch.cuda.is_available(),
                'model_path': MODEL_PATH,
                'confidence_threshold': CONFIDENCE_THRESHOLD
            }
            
            # Send notification through unified service
            notification_service.send_fire_detection(
                camera_id=stream_name,
                frame=frame,
                confidence_score=confidence_score or 0.0,
                stream_name=stream_name,
                metadata=metadata
            )
            
            logger.info(f"🔥 Fire detection alert sent for {stream_name} with confidence: {confidence_score:.2f}")
        else:
            logger.error("❌ Notification service not available")
    except Exception as e:
        logger.error(f"❌ Failed to send fire detection alert: {e}")

def process_frame(frame, model, names, stream_name):
    """Process a single frame for fire detection"""
    try:
        # Resize frame for processing
        frame_resized = cv2.resize(frame, (FRAME_WIDTH, FRAME_HEIGHT))
        
        # Determine device to use
        device = f'cuda:{GPU_DEVICE}' if USE_GPU and torch.cuda.is_available() else 'cpu'
        
        # Run YOLOv8 tracking on the frame with GPU acceleration
        results = model.track(
            frame_resized, 
            persist=True, 
            device=device,
            conf=CONFIDENCE_THRESHOLD,
            iou=IOU_THRESHOLD
        )
        
        fire_detected = False
        max_confidence = 0.0
        
        # Ensure boxes exist in the results
        if results[0].boxes is not None:
            boxes = results[0].boxes.xyxy.int().cpu().tolist()
            class_ids = results[0].boxes.cls.int().cpu().tolist()
            confidences = results[0].boxes.conf.cpu().tolist()
            
            # Check if tracking IDs exist
            if results[0].boxes.id is not None:
                track_ids = results[0].boxes.id.int().cpu().tolist()
            else:
                track_ids = [-1] * len(boxes)
            
            masks = results[0].masks
            if masks is not None:
                masks = masks.xy
                overlay = frame_resized.copy()
                
                for box, track_id, class_id, confidence, mask in zip(boxes, track_ids, class_ids, confidences, masks):
                    c = names[class_id]
                    x1, y1, x2, y2 = box
                    
                    # Update max confidence
                    max_confidence = max(max_confidence, confidence)
                    
                    # Check if mask is not empty
                    if mask.size > 0:
                        mask = np.array(mask, dtype=np.int32).reshape((-1, 1, 2))
                        
                        # Draw the bounding box and mask
                        cv2.rectangle(frame_resized, (x1, y1), (x2, y2), (0, 255, 0), 2)
                        cv2.fillPoly(overlay, [mask], color=(0, 0, 255))
                        
                        # Add confidence text
                        cv2.putText(frame_resized, f'{c} {confidence:.2f}', 
                                  (x1, y1 - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)
                        
                        fire_detected = True
                
                # Apply overlay if fire detected
                if fire_detected:
                    alpha = 0.3
                    frame_resized = cv2.addWeighted(overlay, alpha, frame_resized, 1 - alpha, 0)
        
        # Check alert cooldown
        current_time = time.time()
        if stream_name in last_alert_times:
            time_since_last_alert = current_time - last_alert_times[stream_name]
            if time_since_last_alert < ALERT_COOLDOWN:
                fire_detected = False
        
        # Send alert if fire detected
        if fire_detected:
            last_alert_times[stream_name] = current_time
            send_fire_detection_alert(frame_resized, stream_name, max_confidence)
            logger.info(f"🔥 Fire detected in {stream_name} with confidence: {max_confidence:.2f}")
        
        return frame_resized, fire_detected
        
    except Exception as e:
        logger.error(f"Error processing frame for {stream_name}: {e}")
        return frame, False

def process_stream(stream_url, stream_name, model, names):
    """Process a single stream"""
    cap = cv2.VideoCapture(stream_url)
    
    if not cap.isOpened():
        logger.error(f"❌ Failed to open stream: {stream_url}")
        return
    
    logger.info(f"✅ Started processing stream: {stream_name}")
    
    try:
        while True:
            ret, frame = cap.read()
            if not ret:
                logger.warning(f"⚠️ Failed to read frame from {stream_name}, retrying...")
                time.sleep(1)
                continue
            
            # Process frame
            processed_frame, fire_detected = process_frame(frame, model, names, stream_name)
            
            # Display if enabled
            if SHOW_DISPLAY:
                cv2.imshow(f'Fire Detection - {stream_name}', processed_frame)
                if cv2.waitKey(1) & 0xFF == ord('q'):
                    break
            
    except KeyboardInterrupt:
        logger.info(f"🛑 Stopping stream processing: {stream_name}")
    except Exception as e:
        logger.error(f"❌ Error processing stream {stream_name}: {e}")
    finally:
        cap.release()
        if SHOW_DISPLAY:
            cv2.destroyAllWindows()

def main():
    """Main function"""
    global notification_service
    
    try:
        # Initialize notification service
        initialize_notification_service()
        
        # Check CUDA availability
        check_cuda_availability()
        
        # Load YOLO model
        logger.info("🔄 Loading YOLO model...")
        model = YOLO(MODEL_PATH)
        names = model.names
        logger.info(f"✅ Model loaded successfully. Classes: {names}")
        
        # Process streams
        with ThreadPoolExecutor(max_workers=len(RTSP_LINKS)) as executor:
            futures = []
            for i, rtsp_url in enumerate(RTSP_LINKS):
                stream_name = f"Stream_{i+1}"
                future = executor.submit(process_stream, rtsp_url, stream_name, model, names)
                futures.append(future)
            
            # Wait for all streams to complete
            for future in futures:
                future.result()
                
    except KeyboardInterrupt:
        logger.info("🛑 Shutting down fire detection system...")
    except Exception as e:
        logger.error(f"❌ Error in main function: {e}")
    finally:
        # Cleanup notification service
        if notification_service:
            notification_service.stop_worker()
        
        logger.info("✅ Fire detection system shutdown complete")

if __name__ == "__main__":
    main()
