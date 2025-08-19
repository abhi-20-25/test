#!/usr/bin/env python3
"""
Setup script for PostgreSQL database
"""

import psycopg2
import os
import sys

# Add parent directory to path for database import
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from common_database import get_db_instance

def setup_postgresql():
    """Set up PostgreSQL database and tables"""
    try:
        # First connect to postgres database to create our database
        conn = psycopg2.connect(
            host='13.203.174.188',
            port='5432',
            database='postgres',
            user='postgres',
            password='Tneural01'
        )
        conn.autocommit = True  # Required for CREATE DATABASE
        cursor = conn.cursor()
        
        # Check if database exists
        cursor.execute("SELECT 1 FROM pg_database WHERE datname='diy_common_db'")
        exists = cursor.fetchone()
        
        if not exists:
            print("Creating database diy_common_db...")
            cursor.execute('CREATE DATABASE diy_common_db')
            print("✅ Database created successfully")
        else:
            print("✅ Database already exists")
        
        conn.close()
        
        # Now connect to our database and create tables
        print("Setting up database tables...")
        db = get_db_instance("postgresql")
        print("✅ Database setup completed successfully")
        db.close()
        
    except Exception as e:
        print(f"❌ Error setting up PostgreSQL: {e}")
        return False
    
    return True

if __name__ == "__main__":
    setup_postgresql()
