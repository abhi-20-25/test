import cv2
import os
import pandas as pd
from ultralytics import YOLO
import xgboost as xgb
import numpy as np
import cvzone
import logging
from datetime import datetime, timedelta
import time
import threading
import psycopg2
import schedule
import asyncio
from telegram import Bot
import json
from collections import defaultdict
import queue
import tempfile
import torch
import sys
import hashlib

def load_env_file(file_path):
    """Load environment variables from a .env file"""
    if os.path.exists(file_path):
        with open(file_path, 'r') as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith('#') and '=' in line:
                    key, value = line.split('=', 1)
                    os.environ[key] = value

# Load environment variables from config.env
load_env_file('config.env')

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/theftapp_detector.log'),
        logging.StreamHandler()
    ]
)

class TheftAppDetector:
    def __init__(self):
        try:
            self.setup_device()
            self.setup_directories()
            self.setup_database()
            self.setup_models()
            self.setup_telegram()
            self.setup_cameras()
            self.suspicious_events = queue.Queue()
            self.daily_counts = defaultdict(lambda: defaultdict(int))
            # No recording frames needed - only screenshots
            self.is_recording = {}
            self.recording_start_time = {}
            # Track detected person IDs to prevent duplicates
            self.detected_person_ids = set()
            logging.info("TheftApp initialization completed successfully")
        except Exception as e:
            logging.error(f"Initialization failed: {e}")
            raise
        
    def setup_device(self):
        """Detect and setup device (CPU/CUDA)"""
        try:
            if torch.cuda.is_available():
                self.device = 'cuda'
                self.device_name = torch.cuda.get_device_name(0)
                logging.info(f"CUDA detected: {self.device_name}")
                logging.info(f"CUDA version: {torch.version.cuda}")
                logging.info(f"GPU memory: {torch.cuda.get_device_properties(0).total_memory / 1024**3:.1f} GB")
            else:
                self.device = 'cpu'
                self.device_name = 'CPU'
                logging.info("CUDA not available, using CPU")
        except Exception as e:
            self.device = 'cpu'
            self.device_name = 'CPU'
            logging.warning(f"Error detecting CUDA: {e}, using CPU")
        
    def setup_directories(self):
        """Create necessary directories"""
        try:
            os.makedirs('logs', exist_ok=True)
            os.makedirs('recordings', exist_ok=True)
            os.makedirs('screenshots', exist_ok=True)
            os.makedirs('models', exist_ok=True)
            logging.info("Directories created successfully")
        except Exception as e:
            logging.error(f"Failed to create directories: {e}")
            raise
        
    def setup_database(self):
        """Initialize database connection and create tables if they don't exist"""
        max_retries = 5
        retry_delay = 2
        
        for attempt in range(max_retries):
            try:
                # Check if we should use external database
                db_host = os.getenv('DB_HOST', 'postgres')
                db_port = os.getenv('DB_PORT', '5432')
                db_name = os.getenv('DB_NAME', 'shoplifting_detection')
                db_user = os.getenv('DB_USER', 'admin')
                db_password = os.getenv('DB_PASSWORD', 'admin123')
                
                logging.info(f"Attempting to connect to database: {db_host}:{db_port}/{db_name}")
                
                self.db_conn = psycopg2.connect(
                    host=db_host,
                    port=db_port,
                    database=db_name,
                    user=db_user,
                    password=db_password,
                    connect_timeout=10
                )
                self.db_conn.autocommit = True
                
                # Test the connection
                cursor = self.db_conn.cursor()
                cursor.execute("SELECT version();")
                version = cursor.fetchone()
                cursor.close()
                
                logging.info(f"Database connection established successfully")
                logging.info(f"Database version: {version[0] if version else 'Unknown'}")
                
                # Create tables if they don't exist
                self.create_database_tables()
                return
                
            except Exception as e:
                logging.warning(f"Database connection attempt {attempt + 1}/{max_retries} failed: {e}")
                if attempt < max_retries - 1:
                    logging.info(f"Retrying in {retry_delay} seconds...")
                    time.sleep(retry_delay)
                    retry_delay *= 2  # Exponential backoff
                else:
                    logging.error(f"Failed to connect to database after {max_retries} attempts")
                    raise
    
    def create_database_tables(self):
        """Create database tables if they don't exist"""
        try:
            cursor = self.db_conn.cursor()
            
            # Create suspicious_events table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS suspicious_events (
                    id SERIAL PRIMARY KEY,
                    camera_id VARCHAR(50) NOT NULL,
                    confidence_score DECIMAL(5,4) NOT NULL,
                    recording_path TEXT,
                    screenshot_path TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # Add screenshot_path column if it doesn't exist (for existing databases)
            try:
                cursor.execute("ALTER TABLE suspicious_events ADD COLUMN screenshot_path TEXT")
                logging.info("Added screenshot_path column to existing table")
            except Exception:
                # Column already exists
                pass
            
            # Create daily_counts table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS daily_counts (
                    id SERIAL PRIMARY KEY,
                    date DATE NOT NULL,
                    camera_id VARCHAR(50) NOT NULL,
                    suspicious_count INTEGER DEFAULT 0,
                    total_detections INTEGER DEFAULT 0,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    UNIQUE(date, camera_id)
                )
            """)
            
            # Create telegram_alerts table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS telegram_alerts (
                    id SERIAL PRIMARY KEY,
                    event_id INTEGER REFERENCES suspicious_events(id),
                    message_sent TEXT,
                    success BOOLEAN DEFAULT TRUE,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # Create indexes for better performance
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_suspicious_events_camera_id ON suspicious_events(camera_id)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_suspicious_events_created_at ON suspicious_events(created_at)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_daily_counts_date ON daily_counts(date)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_daily_counts_camera_id ON daily_counts(camera_id)")
            
            # Insert initial data if needed
            cursor.execute("""
                INSERT INTO daily_counts (date, camera_id, suspicious_count, total_detections) 
                VALUES (CURRENT_DATE, 'main_camera', 0, 0)
                ON CONFLICT (date, camera_id) DO NOTHING
            """)
            
            cursor.close()
            logging.info("Database tables created/verified successfully")
            
        except Exception as e:
            logging.error(f"Failed to create database tables: {e}")
            raise

    def setup_cameras(self):
        """Load camera configuration from JSON file"""
        try:
            cameras_config_path = 'cameras.json'
            if os.path.exists(cameras_config_path):
                with open(cameras_config_path, 'r') as f:
                    config = json.load(f)
                
                self.cameras = config.get('cameras', [])
                self.camera_settings = config.get('settings', {})
                
                # Filter enabled cameras
                self.enabled_cameras = [cam for cam in self.cameras if cam.get('enabled', True)]
                
                logging.info(f"Loaded {len(self.enabled_cameras)} enabled cameras from configuration")
                for camera in self.enabled_cameras:
                    logging.info(f"Camera: {camera['name']} ({camera['id']}) - {camera['location']}")
                    
            else:
                logging.warning("cameras.json not found, using default camera configuration")
                self.cameras = []
                self.enabled_cameras = []
                self.camera_settings = {
                    "frame_skip": 3,
                    "confidence_threshold": 0.55,
                    "recording_duration": 5,
                    "max_cameras": 10
                }
                
        except Exception as e:
            logging.error(f"Failed to load camera configuration: {e}")
            self.cameras = []
            self.enabled_cameras = []
            self.camera_settings = {}

    def setup_models(self):
        """Load YOLO and XGBoost models"""
        try:
            # Load YOLOv8 model with device selection
            yolo_model_path = 'models/yolo11n-pose.pt'
            if os.path.exists(yolo_model_path):
                self.model_yolo = YOLO(yolo_model_path)
                # Move model to appropriate device
                if self.device == 'cuda':
                    self.model_yolo.to('cuda')
                logging.info(f"YOLO model loaded successfully on {self.device.upper()}")
            else:
                logging.warning("YOLO model not found, downloading...")
                self.model_yolo = YOLO('yolov8n-pose.pt')
                # Move model to appropriate device
                if self.device == 'cuda':
                    self.model_yolo.to('cuda')
                # Save the model for future use
                self.model_yolo.save(yolo_model_path)

            # Load XGBoost model
            xgb_model_path = 'models/trained_model.json'
            if os.path.exists(xgb_model_path):
                self.model_xgb = xgb.Booster()
                self.model_xgb.load_model(xgb_model_path)
                logging.info("XGBoost model loaded successfully")
            else:
                logging.error("XGBoost model not found. Please ensure trained_model.json is in models/ directory")
                raise FileNotFoundError("XGBoost model not found")
                
        except Exception as e:
            logging.error(f"Model loading failed: {e}")
            raise

    def setup_telegram(self):
        """Initialize Telegram bot"""
        try:
            bot_token = os.getenv('TELEGRAM_BOT_TOKEN')
            chat_id = os.getenv('TELEGRAM_CHAT_ID')
            
            logging.info(f"Telegram setup - Bot token: {'SET' if bot_token else 'NOT SET'}")
            logging.info(f"Telegram setup - Chat ID: {'SET' if chat_id else 'NOT SET'}")
            
            if bot_token and chat_id:
                self.telegram_bot = Bot(token=bot_token)
                self.telegram_chat_id = chat_id
                logging.info("Telegram bot configured successfully")
            else:
                self.telegram_bot = None
                self.telegram_chat_id = None
                logging.warning("Telegram configuration incomplete - alerts will be logged only")
        except Exception as e:
            logging.error(f"Telegram setup failed: {e}")
            self.telegram_bot = None
            self.telegram_chat_id = None

    def save_suspicious_event(self, confidence_score, camera_id, recording_path=None, screenshot_path=None):
        """Save suspicious event to database"""
        try:
            logging.info(f"💾 Saving theft event: Camera={camera_id}, Confidence={confidence_score}, Screenshot={screenshot_path}")
            
            cursor = self.db_conn.cursor()
            cursor.execute("""
                INSERT INTO suspicious_events (camera_id, confidence_score, recording_path, screenshot_path)
                VALUES (%s, %s, %s, %s) RETURNING id
            """, (camera_id, confidence_score, recording_path, screenshot_path))
            event_id = cursor.fetchone()[0]
            cursor.close()

            # Update daily count
            self.update_daily_count(camera_id)

            # Queue for alert (only screenshot, no recording)
            alert_data = (event_id, confidence_score, None, camera_id, screenshot_path)
            self.suspicious_events.put(alert_data)
            logging.info(f"📬 Alert queued for event {event_id}: {alert_data}")

            logging.info(f"✅ Theft event saved for {camera_id}: Confidence: {confidence_score}, Screenshot: {screenshot_path}, Event ID: {event_id}")
            return event_id
        except Exception as e:
            logging.error(f"❌ Failed to save theft event: {e}")
            return None

    def update_daily_count(self, camera_id):
        """Update daily suspicious count for specific camera"""
        try:
            cursor = self.db_conn.cursor()
            today = datetime.now().date()

            cursor.execute("""
                INSERT INTO daily_counts (date, camera_id, suspicious_count, total_detections)
                VALUES (%s, %s, 1, 1)
                ON CONFLICT (date, camera_id)
                DO UPDATE SET
                    suspicious_count = daily_counts.suspicious_count + 1,
                    total_detections = daily_counts.total_detections + 1,
                    updated_at = CURRENT_TIMESTAMP
            """, (today, camera_id))
            cursor.close()
        except Exception as e:
            logging.error(f"Failed to update daily count for {camera_id}: {e}")

    def start_recording(self, frame, camera_id):
        """Start recording suspicious activity for specific camera - DISABLED (screenshots only)"""
        # Recording disabled - only screenshots are used
        pass

    def save_screenshot(self, frame, camera_id, person_id):
        """Save screenshot of detected suspicious activity"""
        try:
            logging.info(f"Saving screenshot for camera {camera_id}, person {person_id}")
            
            screenshots_dir = 'screenshots'
            os.makedirs(screenshots_dir, exist_ok=True)

            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"theft_{camera_id}_{person_id}_{timestamp}.jpg"
            filepath = os.path.join(screenshots_dir, filename)

            # Save the frame as image
            success = cv2.imwrite(filepath, frame)
            if success:
                logging.info(f"Screenshot saved successfully for {camera_id}: {filepath}")
                return filepath
            else:
                logging.error(f"Failed to write screenshot file: {filepath}")
                return None
        except Exception as e:
            logging.error(f"Failed to save screenshot for {camera_id}: {e}")
            return None

    def generate_person_id(self, keypoints):
        """Generate a unique ID for a person based on keypoints"""
        try:
            # Create a hash from keypoints data
            keypoints_str = str(sorted(keypoints))
            person_id = hashlib.md5(keypoints_str.encode()).hexdigest()[:8]
            return person_id
        except Exception as e:
            logging.error(f"Failed to generate person ID: {e}")
            return None

    def is_duplicate_detection(self, person_id, camera_id):
        """Check if this person ID was already detected recently"""
        # Create a unique key for this person on this camera
        detection_key = f"{person_id}_{camera_id}"
        
        # Check if this person was detected in the last 30 seconds
        current_time = time.time()
        
        # Clean old entries (older than 30 seconds)
        self.detected_person_ids = {
            key for key in self.detected_person_ids 
            if current_time - float(key.split('_')[2]) < 30
        }
        
        # Check if this person was recently detected
        for key in self.detected_person_ids:
            if key.startswith(f"{person_id}_{camera_id}_"):
                return True
        
        # Add this detection to the set
        self.detected_person_ids.add(f"{detection_key}_{current_time}")
        return False

    def save_recording(self, camera_id):
        """Save recording to file for specific camera - DISABLED (screenshots only)"""
        # Recording disabled - only screenshots are used
        return None

    async def send_telegram_alert(self, event_id, confidence_score, recording_path=None, camera_id=None, screenshot_path=None):
        """Send Telegram alert with recording and screenshot"""
        logging.info(f"Attempting to send Telegram alert for event {event_id}")
        logging.info(f"Telegram bot: {'Available' if self.telegram_bot else 'Not available'}")
        logging.info(f"Telegram chat ID: {'Available' if self.telegram_chat_id else 'Not available'}")
        
        if not self.telegram_bot or not self.telegram_chat_id:
            logging.warning("Telegram not configured - alert not sent")
            return
            
        try:
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            
            # Get camera name if available
            camera_name = camera_id
            if camera_id and hasattr(self, 'enabled_cameras'):
                for camera in self.enabled_cameras:
                    if camera['id'] == camera_id:
                        camera_name = camera['name']
                        break
            
            message = f"🚨 THEFT DETECTED!\n\n"
            message += f"📹 Camera: {camera_name}\n"
            message += f"⏰ Time: {timestamp}\n"
            message += f"🎯 Confidence: {confidence_score:.2f}\n"
            message += f"🆔 Event ID: {event_id}\n"
            message += f"💻 Device: {self.device_name}"

            # Send text message
            await self.telegram_bot.send_message(
                chat_id=self.telegram_chat_id,
                text=message
            )

            # Send screenshot if available
            if screenshot_path and os.path.exists(screenshot_path):
                try:
                    with open(screenshot_path, 'rb') as photo:
                        await self.telegram_bot.send_photo(
                            chat_id=self.telegram_chat_id,
                            photo=photo,
                            caption=f"Theft detection screenshot - {timestamp}"
                        )
                    logging.info(f"Screenshot sent to Telegram: {screenshot_path}")
                except Exception as e:
                    logging.error(f"Failed to send screenshot to Telegram: {e}")
            else:
                logging.warning(f"Screenshot not found or not provided: {screenshot_path}")

            # Log alert in database
            cursor = self.db_conn.cursor()
            cursor.execute("""
                INSERT INTO telegram_alerts (event_id, message_sent, success)
                VALUES (%s, %s, %s)
            """, (event_id, message, True))
            cursor.close()

            logging.info(f"Telegram alert sent for event {event_id}")
        except Exception as e:
            logging.error(f"Failed to send Telegram alert: {e}")

    def alert_worker(self):
        """Background worker for sending alerts"""
        logging.info("Alert worker started")
        while True:
            try:
                if not self.suspicious_events.empty():
                    event_data = self.suspicious_events.get()
                    logging.info(f"🔔 Processing alert event: {event_data}")
                    
                    # Handle different formats
                    if len(event_data) == 5:
                        event_id, confidence_score, recording_path, camera_id, screenshot_path = event_data
                        logging.info(f"📤 Processing 5-element event: ID={event_id}, Camera={camera_id}, Screenshot={screenshot_path}")
                    elif len(event_data) == 4:
                        event_id, confidence_score, recording_path, camera_id = event_data
                        screenshot_path = None
                        logging.info(f"📤 Processing 4-element event: ID={event_id}, Camera={camera_id}")
                    else:
                        event_id, confidence_score, recording_path = event_data
                        camera_id = None
                        screenshot_path = None
                        logging.info(f"📤 Processing 3-element event: ID={event_id}")

                    # Run async function in new event loop
                    loop = asyncio.new_event_loop()
                    asyncio.set_event_loop(loop)
                    try:
                        logging.info(f"🚀 Starting Telegram alert for event {event_id}")
                        loop.run_until_complete(
                            self.send_telegram_alert(event_id, confidence_score, recording_path, camera_id, screenshot_path)
                        )
                        logging.info(f"✅ Telegram alert completed for event {event_id}")
                    except Exception as e:
                        logging.error(f"❌ Error in async telegram alert: {e}")
                        time.sleep(5)  # Wait longer on error
                    finally:
                        loop.close()
                else:
                    # Log when no events are in queue (less frequently)
                    if int(time.time()) % 30 == 0:  # Log every 30 seconds
                        logging.info("⏳ Alert worker waiting for events...")

                time.sleep(1)
            except Exception as e:
                logging.error(f"❌ Alert worker error: {e}")
                time.sleep(5)  # Wait longer on error

    def get_daily_report(self):
        """Generate and send daily report"""
        if not self.telegram_bot or not self.telegram_chat_id:
            logging.warning("Telegram not configured - daily report not sent")
            return
            
        try:
            cursor = self.db_conn.cursor()
            today = datetime.now().date()

            cursor.execute("""
                SELECT camera_id, suspicious_count, total_detections
                FROM daily_counts
                WHERE date = %s
                ORDER BY camera_id
            """, (today,))

            results = cursor.fetchall()
            cursor.close()

            if not results:
                return

            report = f"📊 DAILY THEFT REPORT - {today}\n\n"

            total_suspicious = 0
            total_detections = 0

            for camera_id, suspicious_count, total_detections in results:
                report += f"📹 {camera_id.upper()}:\n"
                report += f"   🚨 Theft Events: {suspicious_count}\n"
                report += f"   👥 Total Detections: {total_detections}\n\n"
                total_suspicious += suspicious_count
                total_detections += total_detections

            report += f"📈 SUMMARY:\n"
            report += f"   🚨 Total Theft Events: {total_suspicious}\n"
            report += f"   👥 Total Detections: {total_detections}\n"
            report += f"   ⏰ Report Time: {datetime.now().strftime('%H:%M:%S')}\n"
            report += f"   💻 Device: {self.device_name}"

            # Send report
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            loop.run_until_complete(
                self.telegram_bot.send_message(
                    chat_id=self.telegram_chat_id,
                    text=report
                )
            )
            loop.close()

            logging.info("Daily report sent successfully")
        except Exception as e:
            logging.error(f"Failed to send daily report: {e}")

    def schedule_daily_report(self):
        """Schedule daily report at 8 PM"""
        try:
            daily_time = os.getenv('DAILY_REPORT_TIME', '20:00')
            # Ensure time format is HH:MM
            if ':' in daily_time:
                time_parts = daily_time.split(':')
                if len(time_parts) >= 2:
                    hour = time_parts[0]
                    minute = time_parts[1]
                    formatted_time = f"{hour}:{minute}"
                    schedule.every().day.at(formatted_time).do(self.get_daily_report)
                    logging.info(f"Daily report scheduled for {formatted_time}")
                else:
                    logging.warning(f"Invalid time format: {daily_time}, using default 20:00")
                    schedule.every().day.at("20:00").do(self.get_daily_report)
            else:
                logging.warning(f"Invalid time format: {daily_time}, using default 20:00")
                schedule.every().day.at("20:00").do(self.get_daily_report)
        except Exception as e:
            logging.error(f"Error scheduling daily report: {e}")
            # Fallback to default time
            schedule.every().day.at("20:00").do(self.get_daily_report)
            logging.info("Daily report scheduled for 20:00 (fallback)")

    def process_video(self, video_path):
        """Process a video file for theft detection"""
        cap = cv2.VideoCapture(video_path)

        if not cap.isOpened():
            logging.error(f"Could not open video: {video_path}")
            return

        logging.info(f"Processing video: {video_path} on {self.device.upper()}")

        frame_count = 0
        theft_count = 0

        try:
            while cap.isOpened():
                success, frame = cap.read()
                if not success:
                    break

                frame_count += 1

                # Process every 3rd frame for performance
                if frame_count % 3 != 0:
                    continue

                # Resize frame
                frame = cv2.resize(frame, (640, 480))

                # Run YOLO detection with device optimization
                results = self.model_yolo(frame, verbose=False)
                annotated_frame = results[0].plot(boxes=False)

                theft_detected = False

                for r in results:
                    bound_box = r.boxes.xyxy
                    conf = r.boxes.conf.tolist()
                    keypoints = r.keypoints.xyn.tolist()

                    for index, box in enumerate(bound_box):
                        if conf[index] > 0.55:  # Confidence threshold
                            x1, y1, x2, y2 = box.tolist()

                            # Prepare data for XGBoost prediction
                            data = {}
                            for j in range(len(keypoints[index])):
                                data[f'x{j}'] = keypoints[index][j][0]
                                data[f'y{j}'] = keypoints[index][j][1]

                            # Make prediction
                            df = pd.DataFrame(data, index=[0])
                            dmatrix = xgb.DMatrix(df)
                            sus = self.model_xgb.predict(dmatrix)
                            binary_predictions = (sus > 0.5).astype(int)

                            # Generate person ID for duplicate detection
                            person_id = self.generate_person_id(keypoints[index])
                            
                            # Annotate frame
                            if binary_predictions == 0:  # Suspicious/Theft
                                # Check for duplicate detection
                                if person_id and not self.is_duplicate_detection(person_id, "video_processing"):
                                    cv2.rectangle(annotated_frame, (int(x1), int(y1)), (int(x2), int(y2)), (0, 0, 255), 2)
                                    cvzone.putTextRect(annotated_frame, "THEFT", (int(x1), int(y1)), 1, 1)
                                    theft_detected = True
                                    theft_count += 1

                                    # Save screenshot
                                    screenshot_path = self.save_screenshot(frame, "video_processing", person_id)
                                    
                                    # Save event with screenshot
                                    event_id = self.save_suspicious_event(float(sus[0]), "video_processing", None, screenshot_path)
                                    logging.info(f"Theft detected at frame {frame_count} - Person ID: {person_id}, Screenshot: {screenshot_path}")
                                else:
                                    # Still annotate but don't trigger alerts
                                    cv2.rectangle(annotated_frame, (int(x1), int(y1)), (int(x2), int(y2)), (255, 165, 0), 2)
                                    cvzone.putTextRect(annotated_frame, "DUPLICATE", (int(x1), int(y1)), 1, 1)
                                    logging.info(f"Duplicate theft detection ignored for person {person_id}")
                            else:  # Normal
                                cv2.rectangle(annotated_frame, (int(x1), int(y1)), (int(x2), int(y2)), (0, 255, 0), 2)
                                cvzone.putTextRect(annotated_frame, "Normal", (int(x1), int(y1) + 50), 1, 1)

                # Recording logic removed - only screenshots are used
                
                # Log progress every 100 frames
                if frame_count % 100 == 0:
                    logging.info(f"Processed {frame_count} frames, {theft_count} thefts detected")

        except Exception as e:
            logging.error(f"Error processing video: {e}")
        finally:
            cap.release()

        logging.info(f"Video processing complete. Frames processed: {frame_count}, Theft detections: {theft_count}")

    def process_camera(self, camera_id=0):
        """Process live camera feed"""
        cap = cv2.VideoCapture(camera_id)

        if not cap.isOpened():
            logging.error(f"Could not open camera {camera_id}")
            return

        logging.info(f"Processing camera {camera_id} on {self.device.upper()}")

        frame_count = 0
        theft_count = 0

        try:
            while True:
                success, frame = cap.read()
                if not success:
                    logging.warning("Failed to read frame from camera")
                    time.sleep(1)
                    continue

                frame_count += 1

                # Process every 3rd frame for performance
                if frame_count % 3 != 0:
                    continue

                # Resize frame
                frame = cv2.resize(frame, (640, 480))

                # Run YOLO detection with device optimization
                results = self.model_yolo(frame, verbose=False)
                annotated_frame = results[0].plot(boxes=False)

                theft_detected = False

                for r in results:
                    bound_box = r.boxes.xyxy
                    conf = r.boxes.conf.tolist()
                    keypoints = r.keypoints.xyn.tolist()

                    for index, box in enumerate(bound_box):
                        if conf[index] > 0.55:  # Confidence threshold
                            x1, y1, x2, y2 = box.tolist()

                            # Prepare data for XGBoost prediction
                            data = {}
                            for j in range(len(keypoints[index])):
                                data[f'x{j}'] = keypoints[index][j][0]
                                data[f'y{j}'] = keypoints[index][j][1]

                            # Make prediction
                            df = pd.DataFrame(data, index=[0])
                            dmatrix = xgb.DMatrix(df)
                            sus = self.model_xgb.predict(dmatrix)
                            binary_predictions = (sus > 0.5).astype(int)

                            # Annotate frame
                            if binary_predictions == 0:  # Suspicious/Theft
                                cv2.rectangle(annotated_frame, (int(x1), int(y1)), (int(x2), int(y2)), (0, 0, 255), 2)
                                cvzone.putTextRect(annotated_frame, "THEFT", (int(x1), int(y1)), 1, 1)
                                theft_detected = True
                                theft_count += 1

                                # Save event (no recording, only screenshots)
                                event_id = self.save_suspicious_event(float(sus[0]), str(camera_id))
                                logging.info(f"Theft detected at frame {frame_count}")
                            else:  # Normal
                                cv2.rectangle(annotated_frame, (int(x1), int(y1)), (int(x2), int(y2)), (0, 255, 0), 2)
                                cvzone.putTextRect(annotated_frame, "Normal", (int(x1), int(y1) + 50), 1, 1)

                # Recording logic removed - only screenshots are used
                
                # Log progress every 100 frames
                if frame_count % 100 == 0:
                    logging.info(f"Processed {frame_count} frames, {theft_count} thefts detected")

        except Exception as e:
            logging.error(f"Error processing camera: {e}")
        finally:
            cap.release()

        logging.info(f"Camera processing stopped. Frames processed: {frame_count}, Theft detections: {theft_count}")

    def process_rtsp_camera(self, camera_config):
        """Process a single RTSP camera"""
        camera_id = camera_config['id']
        camera_name = camera_config['name']
        rtsp_url = camera_config['rtsp_url']
        
        logging.info(f"Starting RTSP camera: {camera_name} ({camera_id})")
        logging.info(f"RTSP URL: {rtsp_url}")
        
        cap = cv2.VideoCapture(rtsp_url)
        
        if not cap.isOpened():
            logging.error(f"Could not open RTSP stream: {rtsp_url}")
            return
        
        logging.info(f"Processing RTSP camera {camera_name} on {self.device.upper()}")
        
        frame_count = 0
        theft_count = 0
        frame_skip = self.camera_settings.get('frame_skip', 3)
        confidence_threshold = self.camera_settings.get('confidence_threshold', 0.55)
        recording_duration = self.camera_settings.get('recording_duration', 5)
        
        try:
            while True:
                success, frame = cap.read()
                if not success:
                    logging.warning(f"Failed to read frame from {camera_name}")
                    time.sleep(1)
                    continue
                
                frame_count += 1
                
                # Process every Nth frame for performance
                if frame_count % frame_skip != 0:
                    continue
                
                # Resize frame
                frame = cv2.resize(frame, (640, 480))
                
                # Run YOLO detection with device optimization
                results = self.model_yolo(frame, verbose=False)
                annotated_frame = results[0].plot(boxes=False)
                
                theft_detected = False
                
                for r in results:
                    bound_box = r.boxes.xyxy
                    conf = r.boxes.conf.tolist()
                    keypoints = r.keypoints.xyn.tolist()
                    
                    for index, box in enumerate(bound_box):
                        if conf[index] > confidence_threshold:
                            x1, y1, x2, y2 = box.tolist()
                            
                            # Prepare data for XGBoost prediction
                            data = {}
                            for j in range(len(keypoints[index])):
                                data[f'x{j}'] = keypoints[index][j][0]
                                data[f'y{j}'] = keypoints[index][j][1]
                            
                            # Make prediction
                            df = pd.DataFrame(data, index=[0])
                            dmatrix = xgb.DMatrix(df)
                            sus = self.model_xgb.predict(dmatrix)
                            binary_predictions = (sus > 0.5).astype(int)
                            
                            # Generate person ID for duplicate detection
                            person_id = self.generate_person_id(keypoints[index])
                            
                            # Annotate frame
                            if binary_predictions == 0:  # Suspicious/Theft
                                # Check for duplicate detection
                                if person_id and not self.is_duplicate_detection(person_id, camera_id):
                                    cv2.rectangle(annotated_frame, (int(x1), int(y1)), (int(x2), int(y2)), (0, 0, 255), 2)
                                    cvzone.putTextRect(annotated_frame, "THEFT", (int(x1), int(y1)), 1, 1)
                                    theft_detected = True
                                    theft_count += 1
                                    
                                    # Save screenshot
                                    screenshot_path = self.save_screenshot(frame, camera_id, person_id)
                                    
                                    # Save event (no recording)
                                    event_id = self.save_suspicious_event(float(sus[0]), camera_id, None, screenshot_path)
                                    logging.info(f"Theft detected on {camera_name} at frame {frame_count} - Person ID: {person_id}, Screenshot: {screenshot_path}")
                                else:
                                    # Still annotate but don't trigger alerts
                                    cv2.rectangle(annotated_frame, (int(x1), int(y1)), (int(x2), int(y2)), (255, 165, 0), 2)
                                    cvzone.putTextRect(annotated_frame, "DUPLICATE", (int(x1), int(y1)), 1, 1)
                                    logging.info(f"Duplicate theft detection ignored for person {person_id} on {camera_name}")
                            else:  # Normal
                                cv2.rectangle(annotated_frame, (int(x1), int(y1)), (int(x2), int(y2)), (0, 255, 0), 2)
                                cvzone.putTextRect(annotated_frame, "Normal", (int(x1), int(y1) + 50), 1, 1)
                
                # No recording logic - only screenshots are used
                
                # Log progress every 100 frames
                if frame_count % 100 == 0:
                    logging.info(f"Processed {frame_count} frames from {camera_name}, {theft_count} thefts detected")
                    
        except Exception as e:
            logging.error(f"Error processing RTSP camera {camera_name}: {e}")
        finally:
            cap.release()
            logging.info(f"RTSP camera {camera_name} processing stopped. Frames processed: {frame_count}, Theft detections: {theft_count}")

    def run(self):
        """Main run method"""
        logging.info(f"Starting TheftApp Detection System on {self.device.upper()}")

        # Start alert worker thread
        alert_thread = threading.Thread(target=self.alert_worker, daemon=True)
        alert_thread.start()

        # Schedule daily report
        self.schedule_daily_report()

        # Check if video file exists (try multiple locations)
        video_paths = [
            "recordings/vid.mp4",
            "vid.mp4",
            "recordings/susp1.mp4",
            "susp1.mp4",
            "recordings/nm1.mp4",
            "nm1.mp4"
        ]
        
        video_found = False
        for video_path in video_paths:
            if os.path.exists(video_path):
                logging.info(f"Found video file: {video_path}")
                self.process_video(video_path)
                video_found = True
                break
        
        if not video_found and self.enabled_cameras:
            logging.info(f"Found {len(self.enabled_cameras)} enabled cameras. Starting RTSP processing...")
            
            # Start processing for each camera in separate threads
            camera_threads = []
            for camera_config in self.enabled_cameras:
                thread = threading.Thread(
                    target=self.process_rtsp_camera,
                    args=(camera_config,),
                    daemon=True
                )
                camera_threads.append(thread)
                thread.start()
                logging.info(f"Started thread for camera: {camera_config['name']}")
            
            # Wait for all camera threads
            try:
                while True:
                    # Check if any camera threads are still alive
                    alive_threads = [t for t in camera_threads if t.is_alive()]
                    if not alive_threads:
                        logging.warning("All camera threads have stopped")
                        break
                    time.sleep(5)
            except KeyboardInterrupt:
                logging.info("Shutting down camera threads...")
                
        else:
            logging.info("No video file or cameras found. Starting default camera processing...")
            self.process_camera()

        # Main loop for scheduling
        try:
            while True:
                schedule.run_pending()
                time.sleep(1)
        except KeyboardInterrupt:
            logging.info("Shutting down...")
        finally:
            if hasattr(self, 'db_conn'):
                self.db_conn.close()

def main():
    """Main function"""
    try:
        detector = TheftAppDetector()
        detector.run()
    except Exception as e:
        logging.error(f"Application failed to start: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main() 