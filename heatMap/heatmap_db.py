#!/usr/bin/env python3
"""
Heat Map Database Integration
Integrates with the common database to store heatmap data and photos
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

class HeatmapDB:
    """Database integration for heatmap detection system"""
    
    def __init__(self, db_type: str = "sqlite", db_config: Optional[Dict] = None):
        """
        Initialize heatmap database integration
        
        Args:
            db_type: "sqlite" or "postgresql"
            db_config: Database configuration dictionary
        """
        self.db = get_db_instance(db_type, db_config)
        self.app_name = "heatmap"
        logger.info("✅ Heatmap Database integration initialized")
    
    def store_heatmap_data(self, heatmap_path: str, camera_name: str, 
                          people_count: int = None, density_score: float = None,
                          telegram_message_id: int = None, chat_id: str = None,
                          metadata: Dict = None) -> Dict[str, int]:
        """
        Store heatmap data with photo
        
        Args:
            heatmap_path: Path to the heatmap image file
            camera_name: Name of the camera
            people_count: Number of people detected
            density_score: Density score of the heatmap
            telegram_message_id: Telegram message ID if sent
            chat_id: Telegram chat ID
            metadata: Additional metadata
            
        Returns:
            Dict with photo_id and heatmap_id
        """
        try:
            # Read heatmap image
            with open(heatmap_path, 'rb') as f:
                photo_data = f.read()
            
            # Prepare metadata
            if metadata is None:
                metadata = {}
            
            metadata.update({
                'camera_name': camera_name,
                'heatmap_path': heatmap_path,
                'generated_time': datetime.now().isoformat(),
                'detection_type': 'heatmap'
            })
            
            # Store photo first
            photo_id = self.db.store_telegram_photo(
                app_name=self.app_name,
                photo_data=photo_data,
                caption=f"🗺️ Heatmap generated for {camera_name}",
                telegram_message_id=telegram_message_id,
                chat_id=chat_id,
                detection_type="heatmap_generation",
                metadata=metadata
            )
            
            # Store heatmap data
            heatmap_id = self.db.store_heatmap_data(
                camera_id=camera_name,
                heatmap_path=heatmap_path,
                photo_id=photo_id,
                people_count=people_count,
                density_score=density_score,
                metadata=metadata
            )
            
            result = {'photo_id': photo_id, 'heatmap_id': heatmap_id}
            

            
            logger.info(f"✅ Heatmap data stored: Photo ID {result['photo_id']}, Heatmap ID {heatmap_id}")
            return result
            
        except Exception as e:
            logger.error(f"❌ Error storing heatmap data: {e}")
            raise
    
    def get_heatmap_data(self, camera_name: str = None, limit: int = 100) -> list:
        """
        Get heatmap data records
        
        Args:
            camera_name: Filter by camera name
            limit: Maximum number of records to return
            
        Returns:
            List of heatmap data records
        """
        try:
            cursor = self.db.connection.cursor()
            
            if camera_name:
                if self.db.db_type == "postgresql":
                    cursor.execute("""
                        SELECT hd.*, tp.caption, tp.telegram_message_id, tp.sent_at
                        FROM heatmap_data hd
                        LEFT JOIN telegram_photos tp ON hd.photo_id = tp.id
                        WHERE hd.camera_id = %s
                        ORDER BY hd.generated_time DESC
                        LIMIT %s
                    """, (camera_name, limit))
                else:
                    cursor.execute("""
                        SELECT hd.*, tp.caption, tp.telegram_message_id, tp.sent_at
                        FROM heatmap_data hd
                        LEFT JOIN telegram_photos tp ON hd.photo_id = tp.id
                        WHERE hd.camera_id = ?
                        ORDER BY hd.generated_time DESC
                        LIMIT ?
                    """, (camera_name, limit))
            else:
                if self.db.db_type == "postgresql":
                    cursor.execute("""
                        SELECT hd.*, tp.caption, tp.telegram_message_id, tp.sent_at
                        FROM heatmap_data hd
                        LEFT JOIN telegram_photos tp ON hd.photo_id = tp.id
                        ORDER BY hd.generated_time DESC
                        LIMIT %s
                    """, (limit,))
                else:
                    cursor.execute("""
                        SELECT hd.*, tp.caption, tp.telegram_message_id, tp.sent_at
                        FROM heatmap_data hd
                        LEFT JOIN telegram_photos tp ON hd.photo_id = tp.id
                        ORDER BY hd.generated_time DESC
                        LIMIT ?
                    """, (limit,))
            
            columns = [desc[0] for desc in cursor.description]
            results = [dict(zip(columns, row)) for row in cursor.fetchall()]
            
            return results
            
        except Exception as e:
            logger.error(f"❌ Error getting heatmap data: {e}")
            return []
    
    def close(self):
        """Close database connection"""
        if self.db:
            self.db.close()
