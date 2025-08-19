#!/usr/bin/env python3
"""
Fire Detection Database Integration
Integrates with the common database to store fire detection photos and events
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

class FireDetectionDB:
    """Database integration for fire detection system"""
    
    def __init__(self, db_type: str = "sqlite", db_config: Optional[Dict] = None):
        """
        Initialize fire detection database integration
        
        Args:
            db_type: "sqlite" or "postgresql"
            db_config: Database configuration dictionary
        """
        self.db_type = db_type
        self.db_config = db_config
        self.app_name = "fire_detection"
        logger.info("✅ Fire Detection Database integration initialized")
    
    def store_fire_alert(self, frame, stream_name: str, confidence_score: float = None, 
                        telegram_message_id: int = None, chat_id: str = None,
                        metadata: Dict = None) -> Dict[str, int]:
        """
        Store fire detection alert with photo
        
        Args:
            frame: OpenCV frame (numpy array)
            stream_name: Name of the camera stream
            confidence_score: Detection confidence score
            telegram_message_id: Telegram message ID if sent
            chat_id: Telegram chat ID
            metadata: Additional metadata
            
        Returns:
            Dict with photo_id and detection_id
        """
        try:
            # Create a new database instance for this thread
            db = get_db_instance(self.db_type, self.db_config)
            
            # Encode frame as JPEG
            _, buffer = cv2.imencode('.jpg', frame)
            photo_data = buffer.tobytes()
            
            # Prepare metadata
            if metadata is None:
                metadata = {}
            
            metadata.update({
                'stream_name': stream_name,
                'detection_time': datetime.now().isoformat(),
                'frame_shape': frame.shape,
                'detection_type': 'fire'
            })
            
            # Store photo first
            photo_id = db.store_telegram_photo(
                app_name=self.app_name,
                photo_data=photo_data,
                caption=f"🔥 Fire detected in {stream_name}!",
                telegram_message_id=telegram_message_id,
                chat_id=chat_id,
                detection_type="fire_detection",
                confidence_score=confidence_score,
                metadata=metadata
            )
            
            # Store fire detection event
            detection_id = db.store_fire_detection(
                camera_id=stream_name,
                confidence_score=confidence_score,
                photo_id=photo_id,
                metadata=metadata
            )
            
            result = {'photo_id': photo_id, 'event_id': detection_id}
            
            logger.info(f"✅ Fire detection stored: Photo ID {result['photo_id']}, Event ID {result['event_id']}")
            
            # Close the database connection
            db.close()
            
            return result
            
        except Exception as e:
            logger.error(f"❌ Error storing fire detection: {e}")
            raise
    
    def get_fire_detections(self, stream_name: str = None, limit: int = 100) -> list:
        """
        Get fire detection records
        
        Args:
            stream_name: Filter by stream name
            limit: Maximum number of records to return
            
        Returns:
            List of fire detection records
        """
        try:
            cursor = self.db.connection.cursor()
            
            if stream_name:
                if self.db.db_type == "postgresql":
                    cursor.execute("""
                        SELECT fd.*, tp.caption, tp.sent_at as photo_sent_at
                        FROM fire_detections fd
                        LEFT JOIN telegram_photos tp ON fd.photo_id = tp.id
                        WHERE fd.camera_id = %s
                        ORDER BY fd.detection_time DESC
                        LIMIT %s
                    """, (stream_name, limit))
                else:
                    cursor.execute("""
                        SELECT fd.*, tp.caption, tp.sent_at as photo_sent_at
                        FROM fire_detections fd
                        LEFT JOIN telegram_photos tp ON fd.photo_id = tp.id
                        WHERE fd.camera_id = ?
                        ORDER BY fd.detection_time DESC
                        LIMIT ?
                    """, (stream_name, limit))
            else:
                if self.db.db_type == "postgresql":
                    cursor.execute("""
                        SELECT fd.*, tp.caption, tp.sent_at as photo_sent_at
                        FROM fire_detections fd
                        LEFT JOIN telegram_photos tp ON fd.photo_id = tp.id
                        ORDER BY fd.detection_time DESC
                        LIMIT %s
                    """, (limit,))
                else:
                    cursor.execute("""
                        SELECT fd.*, tp.caption, tp.sent_at as photo_sent_at
                        FROM fire_detections fd
                        LEFT JOIN telegram_photos tp ON fd.photo_id = tp.id
                        ORDER BY fd.detection_time DESC
                        LIMIT ?
                    """, (limit,))
            
            columns = [desc[0] for desc in cursor.description]
            return [dict(zip(columns, row)) for row in cursor.fetchall()]
            
        except Exception as e:
            logger.error(f"❌ Error getting fire detections: {e}")
            return []
    
    def get_fire_statistics(self, days: int = 7) -> Dict[str, Any]:
        """
        Get fire detection statistics
        
        Args:
            days: Number of days to analyze
            
        Returns:
            Dictionary with statistics
        """
        try:
            cursor = self.db.connection.cursor()
            
            if self.db.db_type == "postgresql":
                cursor.execute("""
                    SELECT 
                        COUNT(*) as total_detections,
                        COUNT(DISTINCT camera_id) as unique_streams,
                        AVG(confidence_score) as avg_confidence,
                        MAX(detection_time) as last_detection
                    FROM fire_detections 
                    WHERE detection_time >= CURRENT_DATE - INTERVAL '%s days'
                """, (days,))
            else:
                cursor.execute("""
                    SELECT 
                        COUNT(*) as total_detections,
                        COUNT(DISTINCT camera_id) as unique_streams,
                        AVG(confidence_score) as avg_confidence,
                        MAX(detection_time) as last_detection
                    FROM fire_detections 
                    WHERE detection_time >= datetime('now', '-{} days')
                """.format(days))
            
            result = cursor.fetchone()
            return {
                'total_detections': result[0],
                'unique_streams': result[1],
                'avg_confidence': float(result[2]) if result[2] else 0.0,
                'last_detection': result[3],
                'analysis_period_days': days
            }
            
        except Exception as e:
            logger.error(f"❌ Error getting fire statistics: {e}")
            return {}
    
    def get_stream_statistics(self, stream_name: str, days: int = 7) -> Dict[str, Any]:
        """
        Get statistics for a specific stream
        
        Args:
            stream_name: Name of the stream
            days: Number of days to analyze
            
        Returns:
            Dictionary with stream statistics
        """
        try:
            cursor = self.db.connection.cursor()
            
            if self.db.db_type == "postgresql":
                cursor.execute("""
                    SELECT 
                        COUNT(*) as total_detections,
                        AVG(confidence_score) as avg_confidence,
                        MAX(detection_time) as last_detection,
                        MIN(detection_time) as first_detection
                    FROM fire_detections 
                    WHERE camera_id = %s 
                    AND detection_time >= CURRENT_DATE - INTERVAL '%s days'
                """, (stream_name, days))
            else:
                cursor.execute("""
                    SELECT 
                        COUNT(*) as total_detections,
                        AVG(confidence_score) as avg_confidence,
                        MAX(detection_time) as last_detection,
                        MIN(detection_time) as first_detection
                    FROM fire_detections 
                    WHERE camera_id = ? 
                    AND detection_time >= datetime('now', '-{} days')
                """.format(days), (stream_name,))
            
            result = cursor.fetchone()
            return {
                'stream_name': stream_name,
                'total_detections': result[0],
                'avg_confidence': float(result[1]) if result[1] else 0.0,
                'last_detection': result[2],
                'first_detection': result[3],
                'analysis_period_days': days
            }
            
        except Exception as e:
            logger.error(f"❌ Error getting stream statistics: {e}")
            return {}
    
    def get_telegram_photos(self, limit: int = 50) -> list:
        """
        Get photos sent to Telegram for fire detection
        
        Args:
            limit: Maximum number of photos to return
            
        Returns:
            List of photo records
        """
        return self.db.get_telegram_photos(self.app_name, limit)
    
    def close(self):
        """Close database connection"""
        self.db.close()


# Integration function for the main fire detection script
def integrate_with_fire_detection():
    """
    Example integration function showing how to use the database
    with the existing fire detection system
    """
    # Initialize database integration
    fire_db = FireDetectionDB()
    
    try:
        # Example: Store a fire detection
        # This would be called from the main fire detection script
        # when a fire is detected and photo is sent to Telegram
        
        # Get statistics
        stats = fire_db.get_fire_statistics(7)
        print(f"📊 Fire Detection Statistics (7 days): {stats}")
        
        # Get recent detections
        detections = fire_db.get_fire_detections(limit=10)
        print(f"🔥 Recent Fire Detections: {len(detections)} records")
        
        # Get Telegram photos
        photos = fire_db.get_telegram_photos(limit=5)
        print(f"📸 Recent Telegram Photos: {len(photos)} photos")
        
    finally:
        fire_db.close()


if __name__ == "__main__":
    print("🧪 Testing Fire Detection Database Integration...")
    integrate_with_fire_detection()
    print("✅ Fire Detection Database Integration test completed")
