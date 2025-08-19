#!/usr/bin/env python3
"""
Unified Notification Service for DIY Latest
Handles Telegram notifications, database storage, and frontend real-time updates
"""

import os
import json
import logging
import asyncio
import requests
import cv2
import numpy as np
from datetime import datetime
from typing import Optional, Dict, Any, List
import threading
from queue import Queue
import time
import base64

# Database imports
from common_database import get_db_instance

# WebSocket imports for frontend updates
try:
    from flask_socketio import SocketIO
    import socketio
    SOCKETIO_AVAILABLE = True
except ImportError:
    SOCKETIO_AVAILABLE = False
    print("Warning: SocketIO not available. Frontend real-time updates disabled.")

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class UnifiedNotificationService:
    """
    Unified service for handling all notifications across detection apps
    Features:
    - Telegram notifications with photos
    - Database storage (PostgreSQL/SQLite)
    - Real-time frontend updates via WebSocket
    - Queue-based processing for reliability
    - Retry mechanisms for failed operations
    """
    
    def __init__(self, config: Optional[Dict] = None):
        """Initialize the unified notification service"""
        self.config = self._load_config(config)
        self.db = None
        self.notification_queue = Queue()
        self.socketio_client = None
        self.running = False
        self.worker_thread = None
        
        # Initialize components
        self._init_database()
        self._init_telegram()
        self._init_socketio()
        
        # Start worker thread
        self.start_worker()
        
        logger.info("✅ Unified Notification Service initialized")
    
    def _load_config(self, config: Optional[Dict] = None) -> Dict:
        """Load configuration from environment variables or provided config"""
        default_config = {
            'telegram': {
                'bot_token': os.getenv('TELEGRAM_BOT_TOKEN'),
                'chat_id': os.getenv('TELEGRAM_CHAT_ID'),
                'enabled': bool(os.getenv('TELEGRAM_BOT_TOKEN') and os.getenv('TELEGRAM_CHAT_ID'))
            },
            'database': {
                'type': os.getenv('DB_TYPE', 'postgresql'),
                'host': os.getenv('DB_HOST', '13.203.174.188'),
                'port': os.getenv('DB_PORT', '5432'),
                'database': os.getenv('DB_NAME', 'diy_common_db'),
                'user': os.getenv('DB_USER', 'postgres'),
                'password': os.getenv('DB_PASSWORD', 'Tneural01')
            },
            'frontend': {
                'websocket_url': os.getenv('FRONTEND_WS_URL', 'http://localhost:5000'),
                'enabled': True
            },
            'retry': {
                'max_attempts': 3,
                'delay_seconds': 2
            }
        }
        
        if config:
            # Merge provided config with defaults
            for key, value in config.items():
                if key in default_config and isinstance(value, dict):
                    default_config[key].update(value)
                else:
                    default_config[key] = value
        
        return default_config
    
    def _init_database(self):
        """Initialize database connection"""
        try:
            db_config = None
            if self.config['database']['type'] == 'postgresql':
                db_config = {
                    'host': self.config['database']['host'],
                    'port': self.config['database']['port'],
                    'database': self.config['database']['database'],
                    'user': self.config['database']['user'],
                    'password': self.config['database']['password']
                }
            
            self.db = get_db_instance(self.config['database']['type'], db_config)
            logger.info("✅ Database connection established")
        except Exception as e:
            logger.error(f"❌ Database initialization failed: {e}")
            raise
    
    def _init_telegram(self):
        """Initialize Telegram configuration"""
        if not self.config['telegram']['enabled']:
            logger.warning("⚠️ Telegram notifications disabled - missing bot token or chat ID")
        else:
            logger.info("✅ Telegram notifications enabled")
    
    def _init_socketio(self):
        """Initialize WebSocket client for frontend updates"""
        if not SOCKETIO_AVAILABLE or not self.config['frontend']['enabled']:
            logger.warning("⚠️ Frontend real-time updates disabled")
            return
        
        try:
            self.socketio_client = socketio.Client()
            
            @self.socketio_client.event
            def connect():
                logger.info("✅ Connected to frontend WebSocket")
            
            @self.socketio_client.event
            def disconnect():
                logger.info("📡 Disconnected from frontend WebSocket")
            
            # Connect to frontend
            frontend_url = self.config['frontend']['websocket_url']
            self.socketio_client.connect(frontend_url)
            
        except Exception as e:
            logger.warning(f"⚠️ Frontend WebSocket connection failed: {e}")
            self.socketio_client = None
    
    def start_worker(self):
        """Start the background worker thread"""
        if self.worker_thread and self.worker_thread.is_alive():
            return
        
        self.running = True
        self.worker_thread = threading.Thread(target=self._worker_loop, daemon=True)
        self.worker_thread.start()
        logger.info("🔄 Notification worker thread started")
    
    def stop_worker(self):
        """Stop the background worker thread"""
        self.running = False
        if self.worker_thread:
            self.worker_thread.join(timeout=5)
        logger.info("⏹️ Notification worker thread stopped")
    
    def _worker_loop(self):
        """Main worker loop for processing notifications"""
        logger.info("🔄 Worker loop started")
        
        while self.running:
            try:
                # Get notification from queue (blocking with timeout)
                notification = self.notification_queue.get(timeout=1)
                
                if notification is None:  # Shutdown signal
                    break
                
                # Process the notification
                self._process_notification(notification)
                
                # Mark task as done
                self.notification_queue.task_done()
                
            except Exception as e:
                if self.running:  # Only log if we're still supposed to be running
                    logger.error(f"❌ Error in worker loop: {e}")
                time.sleep(1)
    
    def _process_notification(self, notification: Dict):
        """Process a single notification"""
        try:
            notification_type = notification.get('type')
            app_name = notification.get('app_name')
            
            logger.info(f"📨 Processing {notification_type} notification for {app_name}")
            
            # Store in database first
            photo_id = self._store_in_database(notification)
            notification['photo_id'] = photo_id
            
            # Send Telegram notification
            self._send_telegram_notification(notification)
            
            # Update frontend
            self._update_frontend(notification)
            
            logger.info(f"✅ Successfully processed {notification_type} notification for {app_name}")
            
        except Exception as e:
            logger.error(f"❌ Failed to process notification: {e}")
    
    def _store_in_database(self, notification: Dict) -> Optional[int]:
        """Store notification data in database"""
        try:
            app_name = notification.get('app_name')
            photo_data = notification.get('photo_data')
            caption = notification.get('caption', '')
            detection_type = notification.get('detection_type', '')
            confidence_score = notification.get('confidence_score')
            camera_id = notification.get('camera_id', 'unknown')
            metadata = notification.get('metadata', {})
            
            # Store photo in telegram_photos table
            photo_id = self.db.store_telegram_photo(
                app_name=app_name,
                photo_data=photo_data,
                caption=caption,
                detection_type=detection_type,
                confidence_score=confidence_score,
                metadata=metadata
            )
            
            # Store app-specific data
            event_id = self._store_app_specific_data(app_name, notification, photo_id)
            
            logger.info(f"✅ Stored in database: photo_id={photo_id}, event_id={event_id}")
            return photo_id
            
        except Exception as e:
            logger.error(f"❌ Database storage failed: {e}")
            raise
    
    def _store_app_specific_data(self, app_name: str, notification: Dict, photo_id: int) -> Optional[int]:
        """Store app-specific detection data"""
        try:
            camera_id = notification.get('camera_id', 'unknown')
            confidence_score = notification.get('confidence_score', 0.0)
            metadata = notification.get('metadata', {})
            
            if app_name == 'fire_detection':
                return self.db.store_fire_detection(
                    camera_id=camera_id,
                    confidence_score=confidence_score,
                    photo_id=photo_id,
                    stream_name=notification.get('stream_name'),
                    metadata=metadata
                )
            elif app_name == 'fall_detection':
                return self.db.store_fall_detection(
                    camera_id=camera_id,
                    confidence_score=confidence_score,
                    photo_id=photo_id,
                    fall_type=notification.get('fall_type', 'general'),
                    metadata=metadata
                )
            elif app_name == 'qpos_detection':
                return self.db.store_qpos_event(
                    camera_id=camera_id,
                    event_type=notification.get('event_type', 'display_off'),
                    photo_id=photo_id,
                    metadata=metadata
                )
            elif app_name == 'heatmap':
                return self.db.store_heatmap_data(
                    camera_id=camera_id,
                    heatmap_path=notification.get('heatmap_path'),
                    photo_id=photo_id,
                    people_count=notification.get('people_count'),
                    density_score=notification.get('density_score'),
                    metadata=metadata
                )
            elif app_name == 'shoplifting_detection':
                return self.db.store_shoplifting_event(
                    camera_id=camera_id,
                    confidence_score=confidence_score,
                    photo_id=photo_id,
                    event_type=notification.get('event_type', 'theft_detected'),
                    metadata=metadata
                )
            elif app_name == 'people_counting':
                return self.db.store_people_count(
                    camera_id=camera_id,
                    in_count=notification.get('in_count', 0),
                    out_count=notification.get('out_count', 0),
                    total_count=notification.get('total_count'),
                    metadata=metadata
                )
            
            return None
            
        except Exception as e:
            logger.error(f"❌ App-specific data storage failed for {app_name}: {e}")
            return None
    
    def _send_telegram_notification(self, notification: Dict):
        """Send notification to Telegram"""
        if not self.config['telegram']['enabled']:
            return
        
        try:
            app_name = notification.get('app_name')
            caption = notification.get('caption', '')
            photo_data = notification.get('photo_data')
            
            bot_token = self.config['telegram']['bot_token']
            chat_id = self.config['telegram']['chat_id']
            
            # Send text message first
            if caption:
                msg_url = f"https://api.telegram.org/bot{bot_token}/sendMessage"
                msg_data = {
                    'chat_id': chat_id,
                    'text': caption,
                    'parse_mode': 'HTML'
                }
                response = requests.post(msg_url, data=msg_data, timeout=10)
                response.raise_for_status()
            
            # Send photo if available
            if photo_data:
                photo_url = f"https://api.telegram.org/bot{bot_token}/sendPhoto"
                photo_data_bytes = photo_data
                
                # If photo_data is base64 string, decode it
                if isinstance(photo_data, str):
                    photo_data_bytes = base64.b64decode(photo_data)
                
                files = {'photo': ('detection.jpg', photo_data_bytes)}
                photo_payload = {
                    'chat_id': chat_id,
                    'caption': f"📸 {app_name.replace('_', ' ').title()} Detection"
                }
                
                response = requests.post(photo_url, data=photo_payload, files=files, timeout=30)
                response.raise_for_status()
            
            logger.info(f"✅ Telegram notification sent for {app_name}")
            
        except Exception as e:
            logger.error(f"❌ Telegram notification failed: {e}")
    
    def _update_frontend(self, notification: Dict):
        """Send real-time update to frontend"""
        try:
            # Try WebSocket first
            if self.socketio_client and self.socketio_client.connected:
                app_name = notification.get('app_name')
                
                # Prepare frontend update data
                frontend_data = {
                    'app_name': app_name,
                    'type': notification.get('detection_type', ''),
                    'camera_id': notification.get('camera_id'),
                    'confidence': notification.get('confidence_score'),
                    'timestamp': datetime.now().isoformat(),
                    'photo_id': notification.get('photo_id'),
                    'has_image': notification.get('photo_data') is not None
                }
                
                # Send update to frontend
                self.socketio_client.emit('new_detection', frontend_data)
                
                # Also broadcast stats update
                self.socketio_client.emit('request_stats_update', {'app_name': app_name})
                
                logger.info(f"✅ Frontend WebSocket update sent for {app_name}")
            
            # Also try HTTP API as fallback
            try:
                frontend_url = self.config['frontend']['websocket_url']
                api_url = f"{frontend_url}/api/notify"
                
                frontend_data = {
                    'app_name': notification.get('app_name'),
                    'detection_type': notification.get('detection_type', ''),
                    'camera_id': notification.get('camera_id'),
                    'confidence_score': notification.get('confidence_score'),
                    'timestamp': datetime.now().isoformat(),
                    'photo_id': notification.get('photo_id')
                }
                
                response = requests.post(api_url, json=frontend_data, timeout=5)
                if response.status_code == 200:
                    logger.info(f"✅ Frontend HTTP API update sent for {notification.get('app_name')}")
                
            except Exception as api_error:
                logger.debug(f"Frontend HTTP API update failed: {api_error}")
            
        except Exception as e:
            logger.error(f"❌ Frontend update failed: {e}")
    
    # Public API methods for detection apps
    
    def send_fire_detection(self, camera_id: str, frame, confidence_score: float, 
                           stream_name: str = None, metadata: Dict = None):
        """Send fire detection notification"""
        photo_data = self._frame_to_bytes(frame)
        caption = f"🔥 EMERGENCY: Fire detected!\n📹 Camera: {camera_id}\n⏰ Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n🎯 Confidence: {confidence_score:.2f}"
        
        notification = {
            'type': 'fire_detection',
            'app_name': 'fire_detection',
            'camera_id': camera_id,
            'photo_data': photo_data,
            'caption': caption,
            'detection_type': 'fire',
            'confidence_score': confidence_score,
            'stream_name': stream_name,
            'metadata': metadata or {}
        }
        
        self.notification_queue.put(notification)
        logger.info(f"🔥 Fire detection queued for {camera_id}")
    
    def send_fall_detection(self, camera_id: str, frame, confidence_score: float = None,
                           fall_type: str = 'general', metadata: Dict = None):
        """Send fall detection notification"""
        photo_data = self._frame_to_bytes(frame)
        caption = f"🚨 EMERGENCY: Person fall detected!\n📹 Camera: {camera_id}\n⏰ Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
        if confidence_score:
            caption += f"\n🎯 Confidence: {confidence_score:.2f}"
        
        notification = {
            'type': 'fall_detection',
            'app_name': 'fall_detection',
            'camera_id': camera_id,
            'photo_data': photo_data,
            'caption': caption,
            'detection_type': 'fall',
            'confidence_score': confidence_score,
            'fall_type': fall_type,
            'metadata': metadata or {}
        }
        
        self.notification_queue.put(notification)
        logger.info(f"🚨 Fall detection queued for {camera_id}")
    
    def send_qpos_event(self, camera_id: str, frame, event_type: str, status: str = "OFF",
                        metadata: Dict = None):
        """Send QPOS event notification"""
        photo_data = self._frame_to_bytes(frame)
        caption = f"🚨 QPOS Alert - {camera_id}\nStatus: Display {status}\n⏰ Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\nLocation: {camera_id}"
        
        notification = {
            'type': 'qpos_event',
            'app_name': 'qpos_detection',
            'camera_id': camera_id,
            'photo_data': photo_data,
            'caption': caption,
            'detection_type': f'display_{status.lower()}',
            'event_type': event_type,
            'metadata': metadata or {}
        }
        
        self.notification_queue.put(notification)
        logger.info(f"💳 QPOS event queued for {camera_id}")
    
    def send_heatmap_data(self, camera_id: str, heatmap_image, people_count: int = None,
                         density_score: float = None, heatmap_path: str = None, metadata: Dict = None):
        """Send heatmap data notification"""
        photo_data = self._frame_to_bytes(heatmap_image)
        caption = f"🗺️ Heatmap Generated\n📹 Camera: {camera_id}\n⏰ Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
        if people_count is not None:
            caption += f"\n👥 People Count: {people_count}"
        if density_score is not None:
            caption += f"\n📊 Density Score: {density_score:.2f}"
        
        notification = {
            'type': 'heatmap_data',
            'app_name': 'heatmap',
            'camera_id': camera_id,
            'photo_data': photo_data,
            'caption': caption,
            'detection_type': 'heatmap',
            'people_count': people_count,
            'density_score': density_score,
            'heatmap_path': heatmap_path,
            'metadata': metadata or {}
        }
        
        self.notification_queue.put(notification)
        logger.info(f"🗺️ Heatmap data queued for {camera_id}")
    
    def send_shoplifting_detection(self, camera_id: str, frame, confidence_score: float,
                                  event_type: str = 'theft_detected', metadata: Dict = None):
        """Send shoplifting detection notification"""
        photo_data = self._frame_to_bytes(frame)
        caption = f"🛒 THEFT DETECTED!\n📹 Camera: {camera_id}\n⏰ Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n🎯 Confidence: {confidence_score:.2f}"
        
        notification = {
            'type': 'shoplifting_detection',
            'app_name': 'shoplifting_detection',
            'camera_id': camera_id,
            'photo_data': photo_data,
            'caption': caption,
            'detection_type': 'shoplifting',
            'confidence_score': confidence_score,
            'event_type': event_type,
            'metadata': metadata or {}
        }
        
        self.notification_queue.put(notification)
        logger.info(f"🛒 Shoplifting detection queued for {camera_id}")
    
    def send_people_count(self, camera_id: str, in_count: int = 0, out_count: int = 0,
                         total_count: int = None, frame=None, metadata: Dict = None):
        """Send people counting data notification"""
        photo_data = None
        if frame is not None:
            photo_data = self._frame_to_bytes(frame)
        
        if total_count is None:
            total_count = in_count + out_count
        
        caption = f"👥 People Count Update\n📹 Camera: {camera_id}\n⏰ Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n📊 In: {in_count} | Out: {out_count} | Total: {total_count}"
        
        notification = {
            'type': 'people_counting',
            'app_name': 'people_counting',
            'camera_id': camera_id,
            'photo_data': photo_data,
            'caption': caption,
            'detection_type': 'people_count',
            'in_count': in_count,
            'out_count': out_count,
            'total_count': total_count,
            'metadata': metadata or {}
        }
        
        self.notification_queue.put(notification)
        logger.info(f"👥 People count queued for {camera_id}")
    
    def _frame_to_bytes(self, frame) -> bytes:
        """Convert OpenCV frame to JPEG bytes"""
        if frame is None:
            return b''
        
        try:
            # If frame is already bytes, return as-is
            if isinstance(frame, bytes):
                return frame
            
            # If frame is a file path, read the file
            if isinstance(frame, str):
                with open(frame, 'rb') as f:
                    return f.read()
            
            # If frame is numpy array (OpenCV), encode as JPEG
            if isinstance(frame, np.ndarray):
                _, buffer = cv2.imencode('.jpg', frame, [cv2.IMWRITE_JPEG_QUALITY, 90])
                return buffer.tobytes()
            
            return b''
            
        except Exception as e:
            logger.error(f"❌ Frame conversion failed: {e}")
            return b''
    
    def get_stats(self) -> Dict:
        """Get service statistics"""
        return {
            'queue_size': self.notification_queue.qsize(),
            'worker_running': self.running,
            'telegram_enabled': self.config['telegram']['enabled'],
            'database_connected': self.db is not None,
            'frontend_connected': self.socketio_client and self.socketio_client.connected if self.socketio_client else False
        }
    
    def __del__(self):
        """Cleanup when service is destroyed"""
        self.stop_worker()
        if self.db:
            self.db.close()
        if self.socketio_client and self.socketio_client.connected:
            self.socketio_client.disconnect()


# Global service instance
_service_instance = None

def get_notification_service(config: Optional[Dict] = None) -> UnifiedNotificationService:
    """Get the global notification service instance"""
    global _service_instance
    
    if _service_instance is None:
        _service_instance = UnifiedNotificationService(config)
    
    return _service_instance


if __name__ == "__main__":
    # Test the service
    print("🧪 Testing Unified Notification Service...")
    
    service = get_notification_service()
    
    # Create test frame
    test_frame = np.zeros((480, 640, 3), dtype=np.uint8)
    cv2.putText(test_frame, "TEST DETECTION", (50, 240), cv2.FONT_HERSHEY_SIMPLEX, 2, (0, 255, 0), 3)
    
    # Test notifications
    print("📨 Sending test notifications...")
    service.send_fire_detection("test_camera", test_frame, 0.95, "test_stream")
    service.send_fall_detection("test_camera", test_frame, 0.88)
    
    # Wait for processing
    time.sleep(3)
    
    # Show stats
    stats = service.get_stats()
    print(f"📊 Service Stats: {stats}")
    
    print("✅ Test completed")
