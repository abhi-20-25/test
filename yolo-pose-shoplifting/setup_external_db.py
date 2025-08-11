#!/usr/bin/env python3

import psycopg2
import os
import sys
import logging

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

def setup_external_database():
    """Set up database tables on external PostgreSQL server"""
    
    # Database connection parameters
    db_config = {
        'host': '13.203.174.188',
        'port': '5432',
        'database': 'sales_purchase_db',
        'user': 'postgres',
        'password': 'Tneural01'
    }
    
    # SQL to create tables
    create_tables_sql = """
    -- Create suspicious_events table
    CREATE TABLE IF NOT EXISTS suspicious_events (
        id SERIAL PRIMARY KEY,
        camera_id VARCHAR(50) NOT NULL,
        confidence_score DECIMAL(5,4) NOT NULL,
        recording_path TEXT,
        screenshot_path TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );

    -- Create daily_counts table
    CREATE TABLE IF NOT EXISTS daily_counts (
        id SERIAL PRIMARY KEY,
        date DATE NOT NULL,
        camera_id VARCHAR(50) NOT NULL,
        suspicious_count INTEGER DEFAULT 0,
        total_detections INTEGER DEFAULT 0,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        UNIQUE(date, camera_id)
    );

    -- Create telegram_alerts table
    CREATE TABLE IF NOT EXISTS telegram_alerts (
        id SERIAL PRIMARY KEY,
        event_id INTEGER REFERENCES suspicious_events(id),
        message_sent TEXT,
        success BOOLEAN DEFAULT TRUE,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );

    -- Create indexes for better performance
    CREATE INDEX IF NOT EXISTS idx_suspicious_events_camera_id ON suspicious_events(camera_id);
    CREATE INDEX IF NOT EXISTS idx_suspicious_events_created_at ON suspicious_events(created_at);
    CREATE INDEX IF NOT EXISTS idx_daily_counts_date ON daily_counts(date);
    CREATE INDEX IF NOT EXISTS idx_daily_counts_camera_id ON daily_counts(camera_id);

    -- Insert initial data if needed
    INSERT INTO daily_counts (date, camera_id, suspicious_count, total_detections) 
    VALUES (CURRENT_DATE, 'main_camera', 0, 0)
    ON CONFLICT (date, camera_id) DO NOTHING;
    """
    
    try:
        logging.info("Connecting to external database...")
        conn = psycopg2.connect(**db_config)
        conn.autocommit = True
        
        cursor = conn.cursor()
        
        # Test connection
        cursor.execute("SELECT version();")
        version = cursor.fetchone()
        logging.info(f"Connected to: {version[0] if version else 'Unknown'}")
        
        # Create tables
        logging.info("Creating database tables...")
        cursor.execute(create_tables_sql)
        
        # Verify tables were created
        cursor.execute("""
            SELECT table_name 
            FROM information_schema.tables 
            WHERE table_schema = 'public' 
            AND table_name IN ('suspicious_events', 'daily_counts', 'telegram_alerts')
        """)
        
        tables = cursor.fetchall()
        table_names = [table[0] for table in tables]
        
        logging.info(f"Created tables: {', '.join(table_names)}")
        
        cursor.close()
        conn.close()
        
        logging.info("✅ Database setup completed successfully!")
        return True
        
    except Exception as e:
        logging.error(f"❌ Database setup failed: {e}")
        return False

if __name__ == "__main__":
    success = setup_external_database()
    sys.exit(0 if success else 1) 