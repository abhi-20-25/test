import cv2
from ultralytics import YOLO
import numpy as np
import requests
import os
import time
import schedule
import threading
from datetime import datetime
import torch
import json
from pathlib import Path

# Add parent directory to path for unified notification service
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Import unified notification service
from unified_notification_service import get_notification_service

class HeatmapDetector:
    def __init__(self, config_file="camera_config.json"):
        self.config_file = config_file
        self.cameras = self.load_camera_config()
        self.model = None
        self.heatmap_data = {}
        self.telegram_sent_today = False
        
        # Telegram configuration
        self.TELEGRAM_BOT_TOKEN = '7843300957:AAGVv866cPiDPVD0Wrk_wwEEHDSD64Pgaqs'
        self.TELEGRAM_CHAT_ID = '-4835836048'
        self.TELEGRAM_PHOTO_URL = f'https://api.telegram.org/bot{self.TELEGRAM_BOT_TOKEN}/sendPhoto'
        
        # Initialize model with CUDA support
        self.initialize_model()
        
        # Initialize unified notification service
        self.notification_service = None
        try:
            self.notification_service = get_notification_service()
            logger.info("✅ Unified notification service initialized")
        except Exception as e:
            logger.warning(f"❌ Notification service initialization failed: {e}")
        
        # Create output directories
        self.output_dir = Path("heatmap_outputs")
        self.output_dir.mkdir(exist_ok=True)
        
        # Set up logging for Docker environment
        self.setup_logging()
        
    def setup_logging(self):
        """Set up logging for Docker environment"""
        import logging
        from datetime import datetime
        
        # Create logs directory
        log_dir = Path("logs")
        log_dir.mkdir(exist_ok=True)
        
        # Set up logging
        log_file = log_dir / f"heatmap_{datetime.now().strftime('%Y%m%d')}.log"
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(log_file),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(__name__)
        self.logger.info("Heatmap Detection System started")
    
    def load_camera_config(self):
        """Load camera configuration from JSON file"""
        default_config = {
            "cameras": [
                {
                    "name": "Test Camera",
                    "rtsp_url": "",
                    "fallback_video": "videos/heat.mp4",
                    "enabled": True
                }
            ],
            "settings": {
                "telegram_daily_time": "20:00",
                "heatmap_quality": "high",
                "processing_interval": 2,
                "max_dimension": 640
            }
        }
        
        if os.path.exists(self.config_file):
            try:
                with open(self.config_file, 'r') as f:
                    return json.load(f)
            except:
                print(f"Error reading {self.config_file}, using default config")
                return default_config
        else:
            # Create default config file
            with open(self.config_file, 'w') as f:
                json.dump(default_config, f, indent=4)
            print(f"Created default config file: {self.config_file}")
            return default_config
    
    def initialize_model(self):
        """Initialize YOLO model with CUDA support if available"""
        try:
            self.model = YOLO("yolov8n.pt")
            
            # Check if CUDA is available
            if torch.cuda.is_available():
                print("✅ CUDA is available - Using GPU acceleration")
                self.model.to('cuda')
            else:
                print("⚠️ CUDA not available - Using CPU")
                
        except Exception as e:
            print(f"❌ Error initializing model: {e}")
            self.model = None
    
    def get_video_source(self, camera_config):
        """Get video source (RTSP or fallback video)"""
        if camera_config.get("enabled", True):
            # Try RTSP first
            if camera_config.get("rtsp_url"):
                try:
                    cap = cv2.VideoCapture(camera_config["rtsp_url"])
                    if cap.isOpened():
                        print(f"✅ Connected to RTSP: {camera_config['name']}")
                        return cap
                    else:
                        cap.release()
                        print(f"⚠️ RTSP failed for {camera_config['name']}, trying fallback video")
                except Exception as e:
                    print(f"❌ RTSP error for {camera_config['name']}: {e}")
            
            # Fallback to video file
            fallback_video = camera_config.get("fallback_video", "videos/heat.mp4")
            if os.path.exists(fallback_video):
                cap = cv2.VideoCapture(fallback_video)
                print(f"📹 Using fallback video: {fallback_video} for {camera_config['name']}")
                return cap
            else:
                print(f"❌ Fallback video not found: {fallback_video}")
                # Try to find any video file in videos directory
                videos_dir = Path("videos")
                if videos_dir.exists():
                    video_files = list(videos_dir.glob("*.mp4")) + list(videos_dir.glob("*.avi"))
                    if video_files:
                        fallback_video = str(video_files[0])
                        cap = cv2.VideoCapture(fallback_video)
                        print(f"📹 Using found video: {fallback_video} for {camera_config['name']}")
                        return cap
        
        return None
    
    def process_camera(self, camera_config):
        """Process single camera and generate heatmap"""
        camera_name = camera_config["name"]
        print(f"🎥 Processing camera: {camera_name}")
        
        cap = self.get_video_source(camera_config)
        if cap is None:
            print(f"❌ No video source available for {camera_name}")
            return
        
        # Initialize heatmap
        ret, frame = cap.read()
        if not ret:
            print(f"❌ Couldn't read video from {camera_name}")
            cap.release()
            return
        
        # Resize for processing
        max_dim = 640
        height, width = frame.shape[:2]
        scale = max_dim / max(height, width)
        new_w, new_h = int(width * scale), int(height * scale)
        
        heatmap_accum = np.zeros((new_h, new_w), dtype=np.float32)
        frame_count = 0
        CIRCLE_RADIUS = 14
        BLUR_SIGMA = 51
        
        try:
            while True:
                grabbed, frame = cap.read()
                if not grabbed or frame is None:
                    break
                
                frame = cv2.resize(frame, (new_w, new_h))
                frame_count += 1
                
                # Process every 2nd frame for speed
                if frame_count % 2 != 0:
                    continue
                
                # Detect people
                if self.model:
                    results = self.model(frame, verbose=False)
                    boxes = results[0].boxes.xyxy.cpu().numpy() if results[0].boxes.xyxy is not None else []
                    
                    for box in boxes:
                        x1, y1, x2, y2 = map(int, box[:4])
                        cx, cy = (x1 + x2) // 2, (y1 + y2) // 2
                        cv2.circle(heatmap_accum, (cx, cy), CIRCLE_RADIUS, 1, -1)
                
                # Generate heatmap every 10 frames
                if frame_count % 10 == 0:
                    self.generate_heatmap_frame(heatmap_accum, frame, camera_name, new_w, new_h, BLUR_SIGMA)
                    
        except Exception as e:
            print(f"❌ Error processing {camera_name}: {e}")
        finally:
            cap.release()
        
        # Generate final heatmap
        self.generate_final_heatmap(heatmap_accum, frame, camera_name, new_w, new_h, BLUR_SIGMA)
    
    def generate_heatmap_frame(self, heatmap_accum, frame, camera_name, width, height, blur_sigma):
        """Generate heatmap frame for display"""
        blurred = cv2.GaussianBlur(heatmap_accum, (0, 0), sigmaX=blur_sigma, sigmaY=blur_sigma)
        norm = blurred / (blurred.max() if blurred.max() > 0 else 1)
        norm = (norm * 255).astype(np.uint8)
        heatmap_color = cv2.applyColorMap(norm, cv2.COLORMAP_JET)
        
        # Create transparent overlay
        alpha = (norm / 255.0) ** 2.2
        alpha = np.clip(alpha * 0.7, 0, 0.7)
        alpha3 = np.repeat(alpha[:, :, np.newaxis], 3, axis=2)
        overlay = (frame * (1 - alpha3) + heatmap_color * alpha3).astype(np.uint8)
        
        # Display
        cv2.imshow(f'Heatmap - {camera_name}', overlay)
        if cv2.waitKey(1) & 0xFF == 27:
            return False
        return True
    
    def generate_final_heatmap(self, heatmap_accum, frame, camera_name, width, height, blur_sigma):
        """Generate and save final heatmap"""
        if heatmap_accum.max() > 0:
            blurred = cv2.GaussianBlur(heatmap_accum, (0, 0), sigmaX=blur_sigma, sigmaY=blur_sigma)
            norm = blurred / (blurred.max() if blurred.max() > 0 else 1)
            norm = (norm * 255).astype(np.uint8)
            heatmap_color = cv2.applyColorMap(norm, cv2.COLORMAP_JET)
            
            alpha = (norm / 255.0) ** 1.8
            alpha = np.clip(alpha * 0.7, 0, 0.7)
            alpha3 = np.repeat(alpha[:, :, np.newaxis], 3, axis=2)
            overlay = (frame * (1 - alpha3) + heatmap_color * alpha3).astype(np.uint8)
            
            # Save heatmap
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            heatmap_file = self.output_dir / f"heatmap_{camera_name}_{timestamp}.jpg"
            cv2.imwrite(str(heatmap_file), overlay)
            print(f"✅ Saved heatmap: {heatmap_file}")
            
            # Store for daily report
            self.heatmap_data[camera_name] = str(heatmap_file)
    
    def send_heatmap_notification(self, image_path, caption=None, camera_name=None, people_count=None, density_score=None):
        """Send heatmap notification using unified notification service"""
        try:
            if self.notification_service:
                # Read image for notification
                with open(image_path, 'rb') as f:
                    image_data = f.read()
                
                # Create metadata
                metadata = {
                    'caption': caption or 'Daily People Heatmap Report',
                    'image_path': image_path,
                    'generation_time': datetime.now().isoformat()
                }
                
                # Send notification through unified service
                self.notification_service.send_heatmap_data(
                    camera_id=camera_name or 'default_camera',
                    heatmap_image=image_data,
                    people_count=people_count,
                    density_score=density_score,
                    heatmap_path=image_path,
                    metadata=metadata
                )
                
                print('✅ Heatmap notification sent via unified service.')
                return True
            else:
                print("❌ Notification service not available")
                return False
        except Exception as e:
            print(f'❌ Telegram send error: {e}')
            
            # Store failed attempt in database if available
            if self.db and camera_name:
                try:
                    result = self.db.store_heatmap_data(
                        heatmap_path=image_path,
                        camera_name=camera_name,
                        metadata={
                            'caption': caption,
                            'telegram_success': False,
                            'error': str(e)
                        }
                    )
                    print(f"✅ Failed heatmap stored in database: {result}")
                except Exception as db_error:
                    print(f"❌ Failed to store failed heatmap in database: {db_error}")
            
            return False
    
    def send_daily_report(self):
        """Send daily heatmap report to Telegram at 8 PM"""
        if not self.heatmap_data:
            print("⚠️ No heatmap data available for daily report")
            return
        
        print("📊 Sending daily heatmap report...")
        
        # Send each camera's heatmap
        for camera_name, heatmap_path in self.heatmap_data.items():
            caption = f"Daily Heatmap Report - {camera_name}\nTime: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
            if self.send_heatmap_notification(heatmap_path, caption, camera_name):
                # Clean up sent files
                try:
                    os.remove(heatmap_path)
                except:
                    pass
        
        # Reset for next day
        self.heatmap_data = {}
        self.telegram_sent_today = False
        print("✅ Daily report sent successfully")
    
    def run_heatmap_detection(self):
        """Run heatmap detection for all cameras"""
        print("🚀 Starting heatmap detection...")
        
        # Process each camera
        for camera_config in self.cameras["cameras"]:
            if camera_config.get("enabled", True):
                self.process_camera(camera_config)
        
        cv2.destroyAllWindows()
        print("✅ Heatmap detection completed")
    
    def start_scheduler(self):
        """Start the daily scheduler"""
        schedule.every().day.at("20:00").do(self.send_daily_report)
        print("⏰ Scheduled daily report for 8:00 PM")
        
        while True:
            schedule.run_pending()
            time.sleep(60)  # Check every minute
    
    def run(self):
        """Main run method"""
        print("🔥 Heatmap Detection System")
        print("=" * 40)
        
        # Start scheduler in background thread
        scheduler_thread = threading.Thread(target=self.start_scheduler, daemon=True)
        scheduler_thread.start()
        
        # Run heatmap detection
        self.run_heatmap_detection()

def main():
    detector = HeatmapDetector()
    detector.run()

if __name__ == "__main__":
    main()
