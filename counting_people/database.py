import psycopg2
import psycopg2.extras
from datetime import datetime, timedelta
import os

class DatabaseManager:
    def __init__(self):
        self.conn = None
        self.connect()
        self.create_table()
    
    def connect(self):
        """Establish database connection"""
        try:
            self.conn = psycopg2.connect(
                host="13.203.174.188",
                database="sales_purchase_db",
                user="postgres",
                password="Tneural01",
                port=5432
            )
            print("PostgreSQL database connected successfully")
        except Exception as e:
            print(f"Database connection error: {e}")
            raise
    
    def create_table(self):
        """Create the people_counts table if it doesn't exist"""
        try:
            with self.conn.cursor() as cursor:
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS people_counts (
                        id SERIAL PRIMARY KEY,
                        camera_id TEXT NOT NULL,
                        timestamp TIMESTAMP NOT NULL,
                        in_count INTEGER NOT NULL,
                        out_count INTEGER NOT NULL
                    )
                """)
                self.conn.commit()
                print("Table created/verified successfully")
        except Exception as e:
            print(f"Table creation error: {e}")
            raise
    
    def store_hourly_counts(self, camera_id, in_count, out_count):
        """Store hourly counts for a camera"""
        try:
            with self.conn.cursor() as cursor:
                cursor.execute("""
                    INSERT INTO people_counts (camera_id, timestamp, in_count, out_count)
                    VALUES (%s, %s, %s, %s)
                """, (camera_id, datetime.now(), in_count, out_count))
                self.conn.commit()
                print(f"Stored counts for {camera_id}: IN={in_count}, OUT={out_count}")
        except Exception as e:
            print(f"Error storing counts: {e}")
            self.conn.rollback()
    
    def get_daily_data(self, date=None):
        """Get all data for a specific date (default: today)"""
        if date is None:
            date = datetime.now().date()
        
        try:
            with self.conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor) as cursor:
                cursor.execute("""
                    SELECT camera_id, timestamp, in_count, out_count
                    FROM people_counts
                    WHERE DATE(timestamp) = %s
                    ORDER BY timestamp
                """, (date,))
                return cursor.fetchall()
        except Exception as e:
            print(f"Error retrieving daily data: {e}")
            return []
    
    def get_hourly_summary(self, date=None):
        """Get hourly summary for a specific date"""
        if date is None:
            date = datetime.now().date()
        
        try:
            with self.conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor) as cursor:
                cursor.execute("""
                    SELECT 
                        camera_id,
                        EXTRACT(HOUR FROM timestamp) as hour,
                        SUM(in_count) as total_in,
                        SUM(out_count) as total_out
                    FROM people_counts
                    WHERE DATE(timestamp) = %s
                    GROUP BY camera_id, EXTRACT(HOUR FROM timestamp)
                    ORDER BY camera_id, hour
                """, (date,))
                return cursor.fetchall()
        except Exception as e:
            print(f"Error retrieving hourly summary: {e}")
            return []
    
    def close(self):
        """Close database connection"""
        if self.conn:
            self.conn.close()
            print("Database connection closed") 