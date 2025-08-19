#!/usr/bin/env python3
"""
People Counting Database Integration
Integrates with the common database to store people counting data and photos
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

class PeopleCountingDB:
    """Database integration for people counting system"""
    
    def __init__(self, db_type: str = "sqlite", db_config: Optional[Dict] = None):
        """
        Initialize people counting database integration
        
        Args:
            db_type: "sqlite" or "postgresql"
            db_config: Database configuration dictionary
        """
        self.db = get_db_instance(db_type, db_config)
        self.app_name = "people_counting"
        logger.info("✅ People Counting Database integration initialized")
    
    def store_counting_data(self, camera_id: str, in_count: int, out_count: int,
                          photo_data: bytes = None, telegram_message_id: int = None, 
                          chat_id: str = None, metadata: Dict = None) -> Dict[str, int]:
        """
        Store people counting data with optional photo
        
        Args:
            camera_id: Camera identifier
            in_count: Number of people entering
            out_count: Number of people exiting
            photo_data: Optional photo data
            telegram_message_id: Telegram message ID if sent
            chat_id: Telegram chat ID
            metadata: Additional metadata
            
        Returns:
            Dict with photo_id and count_id
        """
        try:
            photo_id = None
            count_id = None
            
            # Store photo if provided
            if photo_data:
                photo_id = self.db.store_telegram_photo(
                    app_name=self.app_name,
                    photo_data=photo_data,
                    caption=f"👥 People Count: IN={in_count}, OUT={out_count}",
                    telegram_message_id=telegram_message_id,
                    chat_id=chat_id,
                    detection_type="people_counting",
                    metadata=metadata
                )
            
            # Store counting data
            count_id = self.db.store_people_count(
                camera_id=camera_id,
                in_count=in_count,
                out_count=out_count,
                photo_id=photo_id,
                metadata=metadata
            )
            
            logger.info(f"✅ People counting data stored: Count ID {count_id}, Photo ID {photo_id}")
            return {'photo_id': photo_id, 'count_id': count_id}
            
        except Exception as e:
            logger.error(f"❌ Error storing people counting data: {e}")
            raise
    
    def store_hourly_report(self, camera_id: str, in_count: int, out_count: int,
                          chart_data: bytes = None, telegram_message_id: int = None,
                          chat_id: str = None, metadata: Dict = None) -> Dict[str, int]:
        """
        Store hourly report with chart
        
        Args:
            camera_id: Camera identifier
            in_count: Total in count for the hour
            out_count: Total out count for the hour
            chart_data: Chart image data
            telegram_message_id: Telegram message ID if sent
            chat_id: Telegram chat ID
            metadata: Additional metadata
            
        Returns:
            Dict with photo_id and count_id
        """
        try:
            photo_id = None
            count_id = None
            
            # Store chart if provided
            if chart_data:
                photo_id = self.db.store_telegram_photo(
                    app_name=self.app_name,
                    photo_data=chart_data,
                    caption=f"📊 Hourly Report: IN={in_count}, OUT={out_count}",
                    telegram_message_id=telegram_message_id,
                    chat_id=chat_id,
                    detection_type="hourly_report",
                    metadata=metadata
                )
            
            # Store counting data
            count_id = self.db.store_people_count(
                camera_id=camera_id,
                in_count=in_count,
                out_count=out_count,
                photo_id=photo_id,
                metadata=metadata
            )
            
            logger.info(f"✅ Hourly report stored: Count ID {count_id}, Photo ID {photo_id}")
            return {'photo_id': photo_id, 'count_id': count_id}
            
        except Exception as e:
            logger.error(f"❌ Error storing hourly report: {e}")
            raise
    
    def get_counting_data(self, camera_id: str = None, limit: int = 100) -> list:
        """
        Get people counting records
        
        Args:
            camera_id: Filter by camera ID
            limit: Maximum number of records to return
            
        Returns:
            List of counting records
        """
        try:
            cursor = self.db.connection.cursor()
            
            if camera_id:
                if self.db.db_type == "postgresql":
                    cursor.execute("""
                        SELECT pc.*, tp.caption, tp.telegram_message_id, tp.sent_at
                        FROM people_counts pc
                        LEFT JOIN telegram_photos tp ON pc.photo_id = tp.id
                        WHERE pc.camera_id = %s
                        ORDER BY pc.count_time DESC
                        LIMIT %s
                    """, (camera_id, limit))
                else:
                    cursor.execute("""
                        SELECT pc.*, tp.caption, tp.telegram_message_id, tp.sent_at
                        FROM people_counts pc
                        LEFT JOIN telegram_photos tp ON pc.photo_id = tp.id
                        WHERE pc.camera_id = ?
                        ORDER BY pc.count_time DESC
                        LIMIT ?
                    """, (camera_id, limit))
            else:
                if self.db.db_type == "postgresql":
                    cursor.execute("""
                        SELECT pc.*, tp.caption, tp.telegram_message_id, tp.sent_at
                        FROM people_counts pc
                        LEFT JOIN telegram_photos tp ON pc.photo_id = tp.id
                        ORDER BY pc.count_time DESC
                        LIMIT %s
                    """, (limit,))
                else:
                    cursor.execute("""
                        SELECT pc.*, tp.caption, tp.telegram_message_id, tp.sent_at
                        FROM people_counts pc
                        LEFT JOIN telegram_photos tp ON pc.photo_id = tp.id
                        ORDER BY pc.count_time DESC
                        LIMIT ?
                    """, (limit,))
            
            columns = [desc[0] for desc in cursor.description]
            results = [dict(zip(columns, row)) for row in cursor.fetchall()]
            
            return results
            
        except Exception as e:
            logger.error(f"❌ Error getting counting data: {e}")
            return []
    
    def close(self):
        """Close database connection"""
        if self.db:
            self.db.close()
