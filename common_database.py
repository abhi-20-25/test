#!/usr/bin/env python3
"""
Common Database Module for DIY Latest Projects
Handles centralized database operations and Telegram photo storage
"""

import sqlite3
import os
import json
import logging
from datetime import datetime
from typing import Optional, Dict, Any, List
import base64
from pathlib import Path

# Try to import psycopg2 for PostgreSQL support
try:
    import psycopg2
    PSYCOPG2_AVAILABLE = True
except ImportError:
    PSYCOPG2_AVAILABLE = False
    print("Warning: psycopg2 not available. PostgreSQL support disabled.")

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class CommonDatabase:
    """Centralized database manager for all DIY projects"""
    
    def __init__(self, db_type: str = "sqlite", db_config: Optional[Dict] = None):
        """
        Initialize database connection
        
        Args:
            db_type: "sqlite" or "postgresql"
            db_config: Database configuration dictionary
        """
        self.db_type = db_type
        self.connection = None
        self.db_config = db_config or self._get_default_config()
        self.connect()
        self.create_tables()
    
    def _get_default_config(self) -> Dict:
        """Get default database configuration"""
        if self.db_type == "postgresql":
            return {
                'host': os.getenv('DB_HOST', '13.203.174.188'),
                'port': os.getenv('DB_PORT', '5432'),
                'database': os.getenv('DB_NAME', 'diy_common_db'),
                'user': os.getenv('DB_USER', 'postgres'),
                'password': os.getenv('DB_PASSWORD', 'Tneural01')
            }
        else:
            return {
                'database': os.getenv('DB_PATH', 'diy_common.db')
            }
    
    def connect(self):
        """Establish database connection"""
        try:
            if self.db_type == "postgresql":
                if not PSYCOPG2_AVAILABLE:
                    logger.warning("PostgreSQL requested but psycopg2 not available, falling back to SQLite")
                    self.db_type = "sqlite"
                    self.db_config = {'database': 'diy_common.db'}
                
                self.connection = psycopg2.connect(**self.db_config)
                self.connection.autocommit = True
                logger.info("✅ PostgreSQL database connected successfully")
            else:
                self.connection = sqlite3.connect(self.db_config['database'])
                self.connection.row_factory = sqlite3.Row
                logger.info("✅ SQLite database connected successfully")
        except Exception as e:
            logger.error(f"❌ Database connection error: {e}")
            raise
    
    def create_tables(self):
        """Create all necessary tables for different applications"""
        try:
            cursor = self.connection.cursor()
            
            # Common telegram_photos table for all applications
            if self.db_type == "postgresql":
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS telegram_photos (
                        id SERIAL PRIMARY KEY,
                        app_name VARCHAR(50) NOT NULL,
                        camera_id VARCHAR(100),
                        photo_data BYTEA,
                        photo_path TEXT,
                        caption TEXT,
                        telegram_message_id BIGINT,
                        chat_id VARCHAR(50),
                        sent_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        detection_type VARCHAR(50),
                        confidence_score DECIMAL(5,4),
                        metadata JSONB
                    )
                """)
                
                # Fire detection specific table
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS fire_detections (
                        id SERIAL PRIMARY KEY,
                        camera_id VARCHAR(100) NOT NULL,
                        detection_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        confidence_score DECIMAL(5,4),
                        photo_id INTEGER REFERENCES telegram_photos(id),
                        stream_name VARCHAR(100),
                        alert_sent BOOLEAN DEFAULT FALSE,
                        metadata JSONB
                    )
                """)
                
                # Person fall detection table
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS fall_detections (
                        id SERIAL PRIMARY KEY,
                        camera_id VARCHAR(100) NOT NULL,
                        detection_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        confidence_score DECIMAL(5,4),
                        photo_id INTEGER REFERENCES telegram_photos(id),
                        fall_type VARCHAR(50),
                        alert_sent BOOLEAN DEFAULT FALSE,
                        metadata JSONB
                    )
                """)
                
                # QPOS display control table
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS qpos_events (
                        id SERIAL PRIMARY KEY,
                        camera_id VARCHAR(100) NOT NULL,
                        event_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        event_type VARCHAR(50),
                        photo_id INTEGER REFERENCES telegram_photos(id),
                        alert_sent BOOLEAN DEFAULT FALSE,
                        metadata JSONB
                    )
                """)
                
                # Heat map data table
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS heatmap_data (
                        id SERIAL PRIMARY KEY,
                        camera_id VARCHAR(100) NOT NULL,
                        generated_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        heatmap_path TEXT,
                        photo_id INTEGER REFERENCES telegram_photos(id),
                        people_count INTEGER,
                        density_score DECIMAL(5,4),
                        metadata JSONB
                    )
                """)
                
                # Shoplifting detection table (already exists in some projects)
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS shoplifting_events (
                        id SERIAL PRIMARY KEY,
                        camera_id VARCHAR(100) NOT NULL,
                        detection_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        confidence_score DECIMAL(5,4),
                        photo_id INTEGER REFERENCES telegram_photos(id),
                        event_type VARCHAR(50),
                        alert_sent BOOLEAN DEFAULT FALSE,
                        metadata JSONB
                    )
                """)
                
                # People counting table (already exists in some projects)
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS people_counts (
                        id SERIAL PRIMARY KEY,
                        camera_id VARCHAR(100) NOT NULL,
                        count_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        in_count INTEGER DEFAULT 0,
                        out_count INTEGER DEFAULT 0,
                        total_count INTEGER DEFAULT 0,
                        metadata JSONB
                    )
                """)
                
            else:  # SQLite
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS telegram_photos (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        app_name TEXT NOT NULL,
                        camera_id TEXT,
                        photo_data BLOB,
                        photo_path TEXT,
                        caption TEXT,
                        telegram_message_id INTEGER,
                        chat_id TEXT,
                        sent_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        detection_type TEXT,
                        confidence_score REAL,
                        metadata TEXT
                    )
                """)
                
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS fire_detections (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        camera_id TEXT NOT NULL,
                        detection_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        confidence_score REAL,
                        photo_id INTEGER,
                        stream_name TEXT,
                        alert_sent BOOLEAN DEFAULT 0,
                        metadata TEXT,
                        FOREIGN KEY (photo_id) REFERENCES telegram_photos(id)
                    )
                """)
                
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS fall_detections (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        camera_id TEXT NOT NULL,
                        detection_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        confidence_score REAL,
                        photo_id INTEGER,
                        fall_type TEXT,
                        alert_sent BOOLEAN DEFAULT 0,
                        metadata TEXT,
                        FOREIGN KEY (photo_id) REFERENCES telegram_photos(id)
                    )
                """)
                
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS qpos_events (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        camera_id TEXT NOT NULL,
                        event_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        event_type TEXT,
                        photo_id INTEGER,
                        alert_sent BOOLEAN DEFAULT 0,
                        metadata TEXT,
                        FOREIGN KEY (photo_id) REFERENCES telegram_photos(id)
                    )
                """)
                
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS heatmap_data (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        camera_id TEXT NOT NULL,
                        generated_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        heatmap_path TEXT,
                        photo_id INTEGER,
                        people_count INTEGER,
                        density_score REAL,
                        metadata TEXT,
                        FOREIGN KEY (photo_id) REFERENCES telegram_photos(id)
                    )
                """)
                
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS shoplifting_events (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        camera_id TEXT NOT NULL,
                        detection_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        confidence_score REAL,
                        photo_id INTEGER,
                        event_type TEXT,
                        alert_sent BOOLEAN DEFAULT 0,
                        metadata TEXT,
                        FOREIGN KEY (photo_id) REFERENCES telegram_photos(id)
                    )
                """)
                
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS people_counts (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        camera_id TEXT NOT NULL,
                        count_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        in_count INTEGER DEFAULT 0,
                        out_count INTEGER DEFAULT 0,
                        total_count INTEGER DEFAULT 0,
                        metadata TEXT
                    )
                """)
            
            # Create indexes for better performance
            if self.db_type == "postgresql":
                cursor.execute("CREATE INDEX IF NOT EXISTS idx_telegram_photos_app_name ON telegram_photos(app_name)")
                cursor.execute("CREATE INDEX IF NOT EXISTS idx_telegram_photos_sent_at ON telegram_photos(sent_at)")
                cursor.execute("CREATE INDEX IF NOT EXISTS idx_fire_detections_camera_id ON fire_detections(camera_id)")
                cursor.execute("CREATE INDEX IF NOT EXISTS idx_fall_detections_camera_id ON fall_detections(camera_id)")
                cursor.execute("CREATE INDEX IF NOT EXISTS idx_qpos_events_camera_id ON qpos_events(camera_id)")
                cursor.execute("CREATE INDEX IF NOT EXISTS idx_heatmap_data_camera_id ON heatmap_data(camera_id)")
                cursor.execute("CREATE INDEX IF NOT EXISTS idx_shoplifting_events_camera_id ON shoplifting_events(camera_id)")
                cursor.execute("CREATE INDEX IF NOT EXISTS idx_people_counts_camera_id ON people_counts(camera_id)")
            else:
                cursor.execute("CREATE INDEX IF NOT EXISTS idx_telegram_photos_app_name ON telegram_photos(app_name)")
                cursor.execute("CREATE INDEX IF NOT EXISTS idx_telegram_photos_sent_at ON telegram_photos(sent_at)")
                cursor.execute("CREATE INDEX IF NOT EXISTS idx_fire_detections_camera_id ON fire_detections(camera_id)")
                cursor.execute("CREATE INDEX IF NOT EXISTS idx_fall_detections_camera_id ON fall_detections(camera_id)")
                cursor.execute("CREATE INDEX IF NOT EXISTS idx_qpos_events_camera_id ON qpos_events(camera_id)")
                cursor.execute("CREATE INDEX IF NOT EXISTS idx_heatmap_data_camera_id ON heatmap_data(camera_id)")
                cursor.execute("CREATE INDEX IF NOT EXISTS idx_shoplifting_events_camera_id ON shoplifting_events(camera_id)")
                cursor.execute("CREATE INDEX IF NOT EXISTS idx_people_counts_camera_id ON people_counts(camera_id)")
            
            self.connection.commit()
            logger.info("✅ All database tables created successfully")
            
        except Exception as e:
            logger.error(f"❌ Error creating tables: {e}")
            raise
    
    def store_telegram_photo(self, app_name: str, photo_data: bytes, photo_path: str = None, 
                           caption: str = None, telegram_message_id: int = None, 
                           chat_id: str = None, detection_type: str = None, 
                           confidence_score: float = None, metadata: Dict = None) -> int:
        """
        Store a photo that was sent to Telegram
        
        Returns:
            int: The ID of the stored photo record
        """
        try:
            cursor = self.connection.cursor()
            
            if self.db_type == "postgresql":
                cursor.execute("""
                    INSERT INTO telegram_photos 
                    (app_name, photo_data, photo_path, caption, telegram_message_id, 
                     chat_id, detection_type, confidence_score, metadata)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
                    RETURNING id
                """, (app_name, photo_data, photo_path, caption, telegram_message_id,
                     chat_id, detection_type, confidence_score, 
                     json.dumps(metadata) if metadata else None))
            else:
                cursor.execute("""
                    INSERT INTO telegram_photos 
                    (app_name, photo_data, photo_path, caption, telegram_message_id, 
                     chat_id, detection_type, confidence_score, metadata)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (app_name, photo_data, photo_path, caption, telegram_message_id,
                     chat_id, detection_type, confidence_score, 
                     json.dumps(metadata) if metadata else None))
                cursor.execute("SELECT last_insert_rowid()")
            
            photo_id = cursor.fetchone()[0]
            self.connection.commit()
            logger.info(f"✅ Photo stored for {app_name} with ID: {photo_id}")
            return photo_id
            
        except Exception as e:
            logger.error(f"❌ Error storing telegram photo: {e}")
            raise
    
    def store_fire_detection(self, camera_id: str, confidence_score: float, 
                           photo_id: int = None, stream_name: str = None, 
                           metadata: Dict = None) -> int:
        """Store fire detection event"""
        try:
            cursor = self.connection.cursor()
            
            if self.db_type == "postgresql":
                cursor.execute("""
                    INSERT INTO fire_detections 
                    (camera_id, confidence_score, photo_id, stream_name, metadata)
                    VALUES (%s, %s, %s, %s, %s)
                    RETURNING id
                """, (camera_id, confidence_score, photo_id, stream_name,
                     json.dumps(metadata) if metadata else None))
            else:
                cursor.execute("""
                    INSERT INTO fire_detections 
                    (camera_id, confidence_score, photo_id, stream_name, metadata)
                    VALUES (?, ?, ?, ?, ?)
                """, (camera_id, confidence_score, photo_id, stream_name,
                     json.dumps(metadata) if metadata else None))
                cursor.execute("SELECT last_insert_rowid()")
            
            detection_id = cursor.fetchone()[0]
            self.connection.commit()
            return detection_id
            
        except Exception as e:
            logger.error(f"❌ Error storing fire detection: {e}")
            raise
    
    def store_fall_detection(self, camera_id: str, confidence_score: float, 
                           photo_id: int = None, fall_type: str = None, 
                           metadata: Dict = None) -> int:
        """Store fall detection event"""
        try:
            cursor = self.connection.cursor()
            
            if self.db_type == "postgresql":
                cursor.execute("""
                    INSERT INTO fall_detections 
                    (camera_id, confidence_score, photo_id, fall_type, metadata)
                    VALUES (%s, %s, %s, %s, %s)
                    RETURNING id
                """, (camera_id, confidence_score, photo_id, fall_type,
                     json.dumps(metadata) if metadata else None))
            else:
                cursor.execute("""
                    INSERT INTO fall_detections 
                    (camera_id, confidence_score, photo_id, fall_type, metadata)
                    VALUES (?, ?, ?, ?, ?)
                """, (camera_id, confidence_score, photo_id, fall_type,
                     json.dumps(metadata) if metadata else None))
                cursor.execute("SELECT last_insert_rowid()")
            
            detection_id = cursor.fetchone()[0]
            self.connection.commit()
            return detection_id
            
        except Exception as e:
            logger.error(f"❌ Error storing fall detection: {e}")
            raise
    
    def store_qpos_event(self, camera_id: str, event_type: str, photo_id: int = None, 
                        metadata: Dict = None) -> int:
        """Store QPOS display control event"""
        try:
            cursor = self.connection.cursor()
            
            if self.db_type == "postgresql":
                cursor.execute("""
                    INSERT INTO qpos_events 
                    (camera_id, event_type, photo_id, metadata)
                    VALUES (%s, %s, %s, %s)
                    RETURNING id
                """, (camera_id, event_type, photo_id,
                     json.dumps(metadata) if metadata else None))
            else:
                cursor.execute("""
                    INSERT INTO qpos_events 
                    (camera_id, event_type, photo_id, metadata)
                    VALUES (?, ?, ?, ?)
                """, (camera_id, event_type, photo_id,
                     json.dumps(metadata) if metadata else None))
                cursor.execute("SELECT last_insert_rowid()")
            
            event_id = cursor.fetchone()[0]
            self.connection.commit()
            return event_id
            
        except Exception as e:
            logger.error(f"❌ Error storing QPOS event: {e}")
            raise
    
    def store_heatmap_data(self, camera_id: str, heatmap_path: str, photo_id: int = None,
                          people_count: int = None, density_score: float = None,
                          metadata: Dict = None) -> int:
        """Store heatmap data"""
        try:
            cursor = self.connection.cursor()
            
            if self.db_type == "postgresql":
                cursor.execute("""
                    INSERT INTO heatmap_data 
                    (camera_id, heatmap_path, photo_id, people_count, density_score, metadata)
                    VALUES (%s, %s, %s, %s, %s, %s)
                    RETURNING id
                """, (camera_id, heatmap_path, photo_id, people_count, density_score,
                     json.dumps(metadata) if metadata else None))
            else:
                cursor.execute("""
                    INSERT INTO heatmap_data 
                    (camera_id, heatmap_path, photo_id, people_count, density_score, metadata)
                    VALUES (?, ?, ?, ?, ?, ?)
                """, (camera_id, heatmap_path, photo_id, people_count, density_score,
                     json.dumps(metadata) if metadata else None))
                cursor.execute("SELECT last_insert_rowid()")
            
            heatmap_id = cursor.fetchone()[0]
            self.connection.commit()
            return heatmap_id
            
        except Exception as e:
            logger.error(f"❌ Error storing heatmap data: {e}")
            raise
    
    def store_shoplifting_event(self, camera_id: str, confidence_score: float,
                               photo_id: int = None, event_type: str = None,
                               metadata: Dict = None) -> int:
        """Store shoplifting detection event"""
        try:
            cursor = self.connection.cursor()
            
            if self.db_type == "postgresql":
                cursor.execute("""
                    INSERT INTO shoplifting_events 
                    (camera_id, confidence_score, photo_id, event_type, metadata)
                    VALUES (%s, %s, %s, %s, %s)
                    RETURNING id
                """, (camera_id, confidence_score, photo_id, event_type,
                     json.dumps(metadata) if metadata else None))
            else:
                cursor.execute("""
                    INSERT INTO shoplifting_events 
                    (camera_id, confidence_score, photo_id, event_type, metadata)
                    VALUES (?, ?, ?, ?, ?)
                """, (camera_id, confidence_score, photo_id, event_type,
                     json.dumps(metadata) if metadata else None))
                cursor.execute("SELECT last_insert_rowid()")
            
            event_id = cursor.fetchone()[0]
            self.connection.commit()
            return event_id
            
        except Exception as e:
            logger.error(f"❌ Error storing shoplifting event: {e}")
            raise
    
    def store_people_count(self, camera_id: str, in_count: int = 0, out_count: int = 0,
                          total_count: int = None, metadata: Dict = None) -> int:
        """Store people counting data"""
        try:
            cursor = self.connection.cursor()
            
            if total_count is None:
                total_count = in_count + out_count
            
            if self.db_type == "postgresql":
                cursor.execute("""
                    INSERT INTO people_counts 
                    (camera_id, in_count, out_count, total_count, metadata)
                    VALUES (%s, %s, %s, %s, %s)
                    RETURNING id
                """, (camera_id, in_count, out_count, total_count,
                     json.dumps(metadata) if metadata else None))
            else:
                cursor.execute("""
                    INSERT INTO people_counts 
                    (camera_id, in_count, out_count, total_count, metadata)
                    VALUES (?, ?, ?, ?, ?)
                """, (camera_id, in_count, out_count, total_count,
                     json.dumps(metadata) if metadata else None))
                cursor.execute("SELECT last_insert_rowid()")
            
            count_id = cursor.fetchone()[0]
            self.connection.commit()
            return count_id
            
        except Exception as e:
            logger.error(f"❌ Error storing people count: {e}")
            raise
    
    def get_telegram_photos(self, app_name: str = None, limit: int = 100, offset: int = 0, days: int = None) -> List[Dict]:
        """Get stored telegram photos with pagination and filtering"""
        try:
            cursor = self.connection.cursor()
            
            # Build query with proper filtering and pagination
            if app_name:
                if self.db_type == "postgresql":
                    if days:
                        cursor.execute("""
                                                    SELECT id, app_name, camera_id, photo_data, caption, telegram_message_id, 
                               chat_id, sent_at, detection_type, confidence_score, metadata,
                               CASE WHEN photo_data IS NOT NULL THEN 1 ELSE 0 END as has_image
                        FROM telegram_photos 
                        WHERE app_name = %s AND sent_at >= NOW() - INTERVAL '%s days'
                        ORDER BY sent_at DESC 
                        LIMIT %s OFFSET %s
                        """, (app_name, days, limit, offset))
                    else:
                        cursor.execute("""
                                                    SELECT id, app_name, camera_id, photo_data, caption, telegram_message_id, 
                               chat_id, sent_at, detection_type, confidence_score, metadata,
                               CASE WHEN photo_data IS NOT NULL THEN 1 ELSE 0 END as has_image
                        FROM telegram_photos 
                        WHERE app_name = %s 
                        ORDER BY sent_at DESC 
                        LIMIT %s OFFSET %s
                        """, (app_name, limit, offset))
                else:
                    if days:
                        cursor.execute("""
                                                    SELECT id, app_name, camera_id, photo_data, caption, telegram_message_id, 
                               chat_id, sent_at, detection_type, confidence_score, metadata,
                               CASE WHEN photo_data IS NOT NULL THEN 1 ELSE 0 END as has_image
                        FROM telegram_photos 
                        WHERE app_name = ? AND sent_at >= datetime('now', '-{} days')
                        ORDER BY sent_at DESC 
                        LIMIT ? OFFSET ?
                        """.format(days), (app_name, limit, offset))
                    else:
                        cursor.execute("""
                                                    SELECT id, app_name, camera_id, photo_data, caption, telegram_message_id, 
                               chat_id, sent_at, detection_type, confidence_score, metadata,
                               CASE WHEN photo_data IS NOT NULL THEN 1 ELSE 0 END as has_image
                        FROM telegram_photos 
                        WHERE app_name = ? 
                        ORDER BY sent_at DESC 
                        LIMIT ? OFFSET ?
                        """, (app_name, limit, offset))
            else:
                if self.db_type == "postgresql":
                    cursor.execute("""
                        SELECT id, app_name, camera_id, photo_data, caption, telegram_message_id, 
                               chat_id, sent_at, detection_type, confidence_score, metadata,
                               CASE WHEN photo_data IS NOT NULL THEN 1 ELSE 0 END as has_image
                        FROM telegram_photos 
                        ORDER BY sent_at DESC 
                        LIMIT %s OFFSET %s
                    """, (limit, offset))
                else:
                    cursor.execute("""
                        SELECT id, app_name, camera_id, photo_data, caption, telegram_message_id, 
                               chat_id, sent_at, detection_type, confidence_score, metadata,
                               CASE WHEN photo_data IS NOT NULL THEN 1 ELSE 0 END as has_image
                        FROM telegram_photos 
                        ORDER BY sent_at DESC 
                        LIMIT ? OFFSET ?
                    """, (limit, offset))
            
            columns = [desc[0] for desc in cursor.description]
            return [dict(zip(columns, row)) for row in cursor.fetchall()]
            
        except Exception as e:
            logger.error(f"❌ Error getting telegram photos: {e}")
            return []
    
    def get_app_statistics(self, app_name: str, days: int = 7) -> Dict:
        """Get statistics for a specific application"""
        try:
            cursor = self.connection.cursor()
            
            if self.db_type == "postgresql":
                cursor.execute("""
                    SELECT 
                        COUNT(*) as total_photos,
                        COUNT(DISTINCT camera_id) as unique_cameras,
                        AVG(confidence_score) as avg_confidence
                    FROM telegram_photos 
                    WHERE app_name = %s 
                    AND sent_at >= CURRENT_DATE - INTERVAL '%s days'
                """, (app_name, days))
            else:
                cursor.execute("""
                    SELECT 
                        COUNT(*) as total_photos,
                        COUNT(DISTINCT camera_id) as unique_cameras,
                        AVG(confidence_score) as avg_confidence
                    FROM telegram_photos 
                    WHERE app_name = ? 
                    AND sent_at >= datetime('now', '-{} days')
                """.format(days), (app_name,))
            
            result = cursor.fetchone()
            return {
                'app_name': app_name,
                'total_photos': result[0],
                'unique_cameras': result[1],
                'avg_confidence': float(result[2]) if result[2] else 0.0
            }
            
        except Exception as e:
            logger.error(f"❌ Error getting app statistics: {e}")
            return {}

    def get_overview_statistics(self, apps: List[str], days: int = 7) -> Dict:
        """Get overview statistics for all applications in a single query"""
        try:
            cursor = self.connection.cursor()
            
            if self.db_type == "postgresql":
                cursor.execute("""
                    SELECT 
                        app_name,
                        COUNT(*) as total_photos,
                        COUNT(DISTINCT camera_id) as unique_cameras,
                        AVG(confidence_score) as avg_confidence
                    FROM telegram_photos 
                    WHERE app_name = ANY(%s) AND sent_at >= NOW() - INTERVAL '%s days'
                    GROUP BY app_name
                """, (apps, days))
            else:
                placeholders = ','.join(['?' for _ in apps])
                cursor.execute(f"""
                    SELECT 
                        app_name,
                        COUNT(*) as total_photos,
                        COUNT(DISTINCT camera_id) as unique_cameras,
                        AVG(confidence_score) as avg_confidence
                    FROM telegram_photos 
                    WHERE app_name IN ({placeholders}) AND sent_at >= datetime('now', '-{days} days')
                    GROUP BY app_name
                """, apps)
            
            results = cursor.fetchall()
            
            overview = {
                'total_photos': 0,
                'total_apps': len(apps),
                'apps': {}
            }
            
            # Initialize all apps with zero stats
            for app in apps:
                overview['apps'][app] = {
                    'total_photos': 0,
                    'unique_cameras': 0,
                    'avg_confidence': 0.0
                }
            
            # Fill in actual stats
            for result in results:
                app_name, total_photos, unique_cameras, avg_confidence = result
                overview['apps'][app_name] = {
                    'total_photos': total_photos or 0,
                    'unique_cameras': unique_cameras or 0,
                    'avg_confidence': float(avg_confidence) if avg_confidence else 0.0
                }
                overview['total_photos'] += total_photos or 0
            
            return overview
            
        except Exception as e:
            logger.error(f"❌ Error getting overview statistics: {e}")
            return {
                'total_photos': 0,
                'total_apps': len(apps),
                'apps': {app: {'total_photos': 0, 'unique_cameras': 0, 'avg_confidence': 0.0} for app in apps}
            }

    def search_telegram_photos(self, query: str = None, app_name: str = None, camera_id: str = None, 
                              days: int = None, limit: int = 100) -> List[Dict]:
        """Search telegram photos with optimized database queries"""
        try:
            cursor = self.connection.cursor()
            
            # Build WHERE clause
            conditions = []
            params = []
            
            if app_name:
                conditions.append("app_name = ?")
                params.append(app_name)
            
            if camera_id:
                conditions.append("camera_id LIKE ?")
                params.append(f"%{camera_id}%")
            
            if days:
                if self.db_type == "postgresql":
                    conditions.append("sent_at >= NOW() - INTERVAL '%s days'")
                    params.append(days)
                else:
                    conditions.append("sent_at >= datetime('now', '-{} days')".format(days))
            
            if query:
                conditions.append("(caption LIKE ? OR detection_type LIKE ? OR app_name LIKE ?)")
                params.extend([f"%{query}%", f"%{query}%", f"%{query}%"])
            
            where_clause = " AND ".join(conditions) if conditions else "1=1"
            
            # Build query
            sql = f"""
                SELECT id, app_name, camera_id, caption, telegram_message_id, 
                       chat_id, sent_at, detection_type, confidence_score, metadata,
                       CASE WHEN photo_data IS NOT NULL THEN 1 ELSE 0 END as has_image
                FROM telegram_photos 
                WHERE {where_clause}
                ORDER BY sent_at DESC 
                LIMIT ?
            """
            params.append(limit)
            
            cursor.execute(sql, params)
            columns = [desc[0] for desc in cursor.description]
            results = [dict(zip(columns, row)) for row in cursor.fetchall()]
            
            # Convert datetime objects to strings
            for result in results:
                if hasattr(result['sent_at'], 'isoformat'):
                    result['sent_at'] = result['sent_at'].isoformat()
                if result.get('metadata'):
                    try:
                        if isinstance(result['metadata'], str):
                            result['metadata'] = json.loads(result['metadata'])
                    except:
                        result['metadata'] = {}
            
            return results
            
        except Exception as e:
            logger.error(f"❌ Error searching telegram photos: {e}")
            return []
    
    def close(self):
        """Close database connection"""
        if self.connection:
            self.connection.close()
            logger.info("✅ Database connection closed")


# Convenience functions for easy integration
def get_db_instance(db_type: str = None, db_config: Optional[Dict] = None) -> CommonDatabase:
    """Get a database instance with the specified configuration"""
    if db_type is None:
        db_type = os.getenv('DB_TYPE', 'sqlite')
    return CommonDatabase(db_type, db_config)


def store_photo_and_event(app_name: str, photo_data: bytes, event_type: str, 
                         camera_id: str, **kwargs) -> Dict:
    """
    Convenience function to store both photo and event data
    
    Returns:
        Dict with photo_id and event_id
    """
    db = get_db_instance()
    try:
        # Store the photo
        photo_id = db.store_telegram_photo(app_name, photo_data, **kwargs)
        
        # Store the event based on app type
        event_id = None
        if app_name == "fire_detection":
            event_id = db.store_fire_detection(camera_id, kwargs.get('confidence_score', 0.0), photo_id)
        elif app_name == "fall_detection":
            event_id = db.store_fall_detection(camera_id, kwargs.get('confidence_score', 0.0), photo_id)
        elif app_name == "qpos_detection":
            event_id = db.store_qpos_event(camera_id, event_type, photo_id)
        elif app_name == "heatmap":
            event_id = db.store_heatmap_data(camera_id, kwargs.get('heatmap_path'), photo_id)
        elif app_name == "shoplifting_detection":
            event_id = db.store_shoplifting_event(camera_id, kwargs.get('confidence_score', 0.0), photo_id)
        
        return {'photo_id': photo_id, 'event_id': event_id}
    finally:
        db.close()


if __name__ == "__main__":
    # Test the database
    print("🧪 Testing Common Database...")
    
    # Test with SQLite
    db = get_db_instance("sqlite")
    print("✅ SQLite database initialized")
    
    # Test storing a sample photo
    sample_photo_data = b"sample_photo_data"
    photo_id = db.store_telegram_photo(
        app_name="test_app",
        photo_data=sample_photo_data,
        caption="Test photo",
        detection_type="test"
    )
    print(f"✅ Sample photo stored with ID: {photo_id}")
    
    # Test getting photos
    photos = db.get_telegram_photos("test_app")
    print(f"✅ Retrieved {len(photos)} photos")
    
    # Test statistics
    stats = db.get_app_statistics("test_app")
    print(f"✅ App statistics: {stats}")
    
    db.close()
    print("✅ Database test completed successfully")
