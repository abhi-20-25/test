#!/usr/bin/env python3
"""
Person Fall Detection Database Integration
Integrates with the common database to store fall detection photos and events
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from common_database import get_db_instance, store_photo_and_event
import cv2
import logging
from datetime import datetime
from typing import Optional, Dict, Any

logger = logging.getLogger(__name__)

class FallDetectionDB:
    """Database integration for person fall detection system"""
    
    def __init__(self, db_type: str = "sqlite", db_config: Optional[Dict] = None):
        """
        Initialize fall detection database integration
        
        Args:
            db_type: "sqlite" or "postgresql"
            db_config: Database configuration dictionary
        """
        self.db = get_db_instance(db_type, db_config)
        self.app_name = "fall_detection"
        logger.info("✅ Person Fall Detection Database integration initialized")
    
    def store_fall_alert(self, frame, camera_name: str, confidence_score: float = None, 
                        telegram_message_id: int = None, chat_id: str = None,
                        metadata: Dict = None) -> Dict[str, int]:
        """
        Store fall detection alert with photo
        
        Args:
            frame: OpenCV frame (numpy array)
            camera_name: Name of the camera
            confidence_score: Detection confidence score
            telegram_message_id: Telegram message ID if sent
            chat_id: Telegram chat ID
            metadata: Additional metadata
            
        Returns:
            Dict with photo_id and detection_id
        """
        try:
            # Encode frame as JPEG
            _, buffer = cv2.imencode('.jpg', frame)
            photo_data = buffer.tobytes()
            
            # Prepare metadata
            if metadata is None:
                metadata = {}
            
            metadata.update({
                'camera_name': camera_name,
                'detection_time': datetime.now().isoformat(),
                'frame_shape': frame.shape,
                'detection_type': 'fall'
            })
            
            # Store photo first
            photo_id = self.db.store_telegram_photo(
                app_name=self.app_name,
                photo_data=photo_data,
                caption=f"🚨 FALL DETECTED in {camera_name}!",
                telegram_message_id=telegram_message_id,
                chat_id=chat_id,
                detection_type="fall_detection",
                confidence_score=confidence_score,
                metadata=metadata
            )
            
            # Store fall detection event
            detection_id = self.db.store_fall_detection(
                camera_id=camera_name,
                confidence_score=confidence_score,
                photo_id=photo_id,
                metadata=metadata
            )
            
            result = {'photo_id': photo_id, 'event_id': detection_id}
            
            logger.info(f"✅ Fall detection stored: Photo ID {result['photo_id']}, Event ID {result['event_id']}")
            return result
            
        except Exception as e:
            logger.error(f"❌ Error storing fall detection: {e}")
            raise
    
    def get_fall_detections(self, camera_name: str = None, limit: int = 100) -> list:
        """
        Get fall detection records
        
        Args:
            camera_name: Filter by camera name
            limit: Maximum number of records to return
            
        Returns:
            List of fall detection records
        """
        try:
            cursor = self.db.connection.cursor()
            
            if camera_name:
                if self.db.db_type == "postgresql":
                    cursor.execute("""
                        SELECT fd.*, tp.caption, tp.telegram_message_id, tp.sent_at
                        FROM fall_detections fd
                        LEFT JOIN telegram_photos tp ON fd.photo_id = tp.id
                        WHERE fd.camera_id = %s
                        ORDER BY fd.detection_time DESC
                        LIMIT %s
                    """, (camera_name, limit))
                else:
                    cursor.execute("""
                        SELECT fd.*, tp.caption, tp.telegram_message_id, tp.sent_at
                        FROM fall_detections fd
                        LEFT JOIN telegram_photos tp ON fd.photo_id = tp.id
                        WHERE fd.camera_id = ?
                        ORDER BY fd.detection_time DESC
                        LIMIT ?
                    """, (camera_name, limit))
            else:
                if self.db.db_type == "postgresql":
                    cursor.execute("""
                        SELECT fd.*, tp.caption, tp.telegram_message_id, tp.sent_at
                        FROM fall_detections fd
                        LEFT JOIN telegram_photos tp ON fd.photo_id = tp.id
                        ORDER BY fd.detection_time DESC
                        LIMIT %s
                    """, (limit,))
                else:
                    cursor.execute("""
                        SELECT fd.*, tp.caption, tp.telegram_message_id, tp.sent_at
                        FROM fall_detections fd
                        LEFT JOIN telegram_photos tp ON fd.photo_id = tp.id
                        ORDER BY fd.detection_time DESC
                        LIMIT ?
                    """, (limit,))
            
            columns = [desc[0] for desc in cursor.description]
            results = [dict(zip(columns, row)) for row in cursor.fetchall()]
            
            return results
            
        except Exception as e:
            logger.error(f"❌ Error getting fall detections: {e}")
            return []
    
    def close(self):
        """Close database connection"""
        if self.db:
            self.db.close()
