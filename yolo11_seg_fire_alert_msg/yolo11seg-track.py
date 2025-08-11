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
from config import *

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
telegram_queue = queue.Queue()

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

def send_telegram_alert(frame, stream_name, max_retries=3, delay=5):
    """Send Telegram alert with retry mechanism"""
    attempt = 0
    while attempt < max_retries:
        try:
            # Encode the frame as JPEG
            _, buffer = cv2.imencode('.jpg', frame)
            img_bytes = buffer.tobytes()
            
            # Send alert message
            msg_data = {
                'chat_id': TELEGRAM_CHAT_ID,
                'text': f'🔥 EMERGENCY: Fire detected in {stream_name}!'
            }
            requests.post(TELEGRAM_MSG_URL, data=msg_data, timeout=10)
            
            # Send photo
            photo_data = {
                'chat_id': TELEGRAM_CHAT_ID,
                'caption': f'Fire detected in {stream_name}!'
            }
            files = {'photo': ('fire.jpg', img_bytes)}
            resp = requests.post(TELEGRAM_PHOTO_URL, data=photo_data, files=files, timeout=10)
            resp.raise_for_status()
            logger.info(f"Telegram alert sent successfully for {stream_name}.")
            break
        except Exception as e:
            attempt += 1
            logger.error(f"Failed to send Telegram alert for {stream_name}: {e}. Retrying {attempt}/{max_retries}...")
            time.sleep(delay)
    if attempt == max_retries:
        logger.error(f"Max retries reached for {stream_name}. Could not send Telegram alert.")

def telegram_worker():
    """Worker thread to handle Telegram alerts from queue"""
    while True:
        try:
            item = telegram_queue.get(timeout=1)
            if item is None:  # Shutdown signal
                break
            frame, stream_name = item
            send_telegram_alert(frame, stream_name)
            telegram_queue.task_done()
        except queue.Empty:
            continue
        except Exception as e:
            logger.error(f"Error in telegram worker: {e}")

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
        
        # Ensure boxes exist in the results
        if results[0].boxes is not None:
            boxes = results[0].boxes.xyxy.int().cpu().tolist()
            class_ids = results[0].boxes.cls.int().cpu().tolist()
            
            # Check if tracking IDs exist
            if results[0].boxes.id is not None:
                track_ids = results[0].boxes.id.int().cpu().tolist()
            else:
                track_ids = [-1] * len(boxes)
            
            masks = results[0].masks
            if masks is not None:
                masks = masks.xy
                overlay = frame_resized.copy()
                
                for box, track_id, class_id, mask in zip(boxes, track_ids, class_ids, masks):
                    c = names[class_id]
                    x1, y1, x2, y2 = box
                    
                    # Check if mask is not empty
                    if mask.size > 0:
                        mask = np.array(mask, dtype=np.int32).reshape((-1, 1, 2))
                        
                        # Draw the bounding box and mask
                        cv2.rectangle(frame_resized, (x1, y1), (x2, y2), (0, 255, 0), 2)
                        cv2.fillPoly(overlay, [mask], color=(0, 0, 255))
                        
                        # Draw the track ID and class label
                        cvzone.putTextRect(frame_resized, f'{track_id}', (x2, y2), 1, 1)
                        cvzone.putTextRect(frame_resized, f'{c}', (x1, y1), 1, 1)
                        
                        if 'fire' in c.lower():
                            fire_detected = True
                
                # Apply overlay
                alpha = 0.5
                frame_resized = cv2.addWeighted(overlay, alpha, frame_resized, 1 - alpha, 0)
        
        return frame_resized, fire_detected
        
    except Exception as e:
        logger.error(f"Error processing frame for {stream_name}: {e}")
        return frame, False

def process_stream(rtsp_url, stream_name, model, names):
    """Process a single RTSP stream"""
    logger.info(f"Starting stream processing for {stream_name}: {rtsp_url}")
    
    # Configure video capture for RTSP
    cap = cv2.VideoCapture(rtsp_url)
    
    # Set buffer size for RTSP
    cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
    
    # Set timeout for RTSP connection
    cap.set(cv2.CAP_PROP_OPEN_TIMEOUT_MSEC, 5000)
    cap.set(cv2.CAP_PROP_READ_TIMEOUT_MSEC, 5000)
    
    if not cap.isOpened():
        logger.error(f"Failed to open RTSP stream: {rtsp_url}")
        return
    
    count = 0
    last_alert_time = 0
    
    try:
        while True:
            ret, frame = cap.read()
            if not ret:
                logger.warning(f"Failed to read frame from {stream_name}, retrying...")
                time.sleep(1)
                continue
            
            count += 1
            if count % FRAME_SKIP != 0:
                continue
            
            # Process frame
            processed_frame, fire_detected = process_frame(frame, model, names, stream_name)
            
            # Check for fire detection and send alert
            if fire_detected:
                current_time = time.time()
                if current_time - last_alert_time >= ALERT_COOLDOWN:
                    # Add to telegram queue
                    telegram_queue.put((processed_frame.copy(), stream_name))
                    last_alert_time = current_time
                    logger.info(f"Fire detected in {stream_name}!")
            
            # Display frame (optional - comment out for headless operation)
            cv2.imshow(f"Stream: {stream_name}", processed_frame)
            
            # Check for quit key
            if cv2.waitKey(1) & 0xFF == ord("q"):
                break
                
    except Exception as e:
        logger.error(f"Error in stream processing for {stream_name}: {e}")
    finally:
        cap.release()
        logger.info(f"Stream processing stopped for {stream_name}")

def main():
    """Main function to run the fire detection system"""
    logger.info("🚀 Starting YOLO11 Fire Detection System with CUDA support")
    
    # Check CUDA availability
    cuda_available = check_cuda_availability()
    
    # Load the YOLOv8 model with GPU acceleration
    try:
        logger.info(f"📦 Loading model from: {MODEL_PATH}")
        model = YOLO(MODEL_PATH)
        
        if cuda_available and USE_GPU:
            device = f'cuda:{GPU_DEVICE}'
            model.to(device)
            logger.info(f"✅ Model loaded on GPU: {device}")
            
            # Warm up GPU
            logger.info("🔥 Warming up GPU...")
            dummy_input = torch.randn(1, 3, 640, 640).to(device)
            with torch.no_grad():
                _ = model(dummy_input)
            logger.info("✅ GPU warm-up complete")
        else:
            logger.info("💻 Model loaded on CPU")
            
        names = model.model.names
        logger.info(f"🎯 Model classes: {names}")
        
    except Exception as e:
        logger.error(f"❌ Failed to load model: {e}")
        return
    
    # Start telegram worker thread
    telegram_thread = threading.Thread(target=telegram_worker, daemon=True)
    telegram_thread.start()
    
    # Create thread pool for stream processing
    with ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
        # Submit all streams for processing
        futures = []
        for i, rtsp_url in enumerate(RTSP_LINKS):
            stream_name = f"Stream_{i+1}"
            future = executor.submit(process_stream, rtsp_url, stream_name, model, names)
            futures.append(future)
        
        try:
            # Wait for all streams to complete
            for future in futures:
                future.result()
        except KeyboardInterrupt:
            logger.info("Shutting down...")
        except Exception as e:
            logger.error(f"Error in main execution: {e}")
    
    # Cleanup
    cv2.destroyAllWindows()
    telegram_queue.put(None)  # Signal telegram worker to stop
    telegram_thread.join()
    logger.info("Fire detection system stopped")

if __name__ == "__main__":
    main()
