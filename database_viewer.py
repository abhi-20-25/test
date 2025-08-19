#!/usr/bin/env python3
"""
Database Viewer and Manager
Interactive tool to view and manage stored photos and data from all applications
"""

import sys
import os
import json
from datetime import datetime, timedelta
from typing import Dict, List, Any
import argparse

# Add current directory to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from common_database import get_db_instance, CommonDatabase

class DatabaseViewer:
    """Interactive database viewer and manager"""
    
    def __init__(self, db_type: str = "sqlite", db_config: Dict = None):
        """Initialize database viewer"""
        self.db = get_db_instance(db_type, db_config)
        self.apps = [
            "fire_detection",
            "fall_detection", 
            "qpos_detection",
            "heatmap",
            "shoplifting_detection",
            "people_counting"
        ]
    
    def show_main_menu(self):
        """Display main menu"""
        print("\n" + "="*60)
        print("🗄️  DIY Latest Database Viewer & Manager")
        print("="*60)
        print("1. 📸 View Telegram Photos")
        print("2. 🔥 Fire Detection Data")
        print("3. 🚨 Fall Detection Data")
        print("4. 💳 QPOS Events Data")
        print("5. 🗺️ Heatmap Data")
        print("6. 🛒 Shoplifting Events Data")
        print("7. 👥 People Counting Data")
        print("8. 📊 Application Statistics")
        print("9. 🔍 Search Photos")
        print("10. 🗑️ Cleanup Old Data")
        print("0. ❌ Exit")
        print("="*60)
    
    def view_telegram_photos(self):
        """View stored Telegram photos"""
        print("\n📸 Telegram Photos Viewer")
        print("-" * 40)
        
        # Get app selection
        print("Select application to view photos:")
        for i, app in enumerate(self.apps, 1):
            print(f"{i}. {app}")
        print("0. All applications")
        
        try:
            choice = int(input("\nEnter choice: "))
            if choice == 0:
                app_name = None
            elif 1 <= choice <= len(self.apps):
                app_name = self.apps[choice - 1]
            else:
                print("❌ Invalid choice")
                return
        except ValueError:
            print("❌ Invalid input")
            return
        
        # Get limit
        try:
            limit = int(input("Number of photos to display (default 10): ") or "10")
        except ValueError:
            limit = 10
        
        # Get photos
        photos = self.db.get_telegram_photos(app_name, limit)
        
        if not photos:
            print("📭 No photos found")
            return
        
        print(f"\n📸 Found {len(photos)} photos:")
        print("-" * 80)
        
        for i, photo in enumerate(photos, 1):
            print(f"{i}. App: {photo['app_name']}")
            print(f"   Camera: {photo['camera_id'] or 'N/A'}")
            print(f"   Caption: {photo['caption'] or 'N/A'}")
            print(f"   Sent: {photo['sent_at']}")
            print(f"   Detection Type: {photo['detection_type'] or 'N/A'}")
            print(f"   Confidence: {photo['confidence_score'] or 'N/A'}")
            print(f"   Photo Size: {len(photo['photo_data']) if photo['photo_data'] else 0} bytes")
            print("-" * 40)
    
    def view_app_data(self, app_name: str, table_name: str):
        """View data for a specific application"""
        print(f"\n📊 {app_name.replace('_', ' ').title()} Data")
        print("-" * 50)
        
        try:
            cursor = self.db.connection.cursor()
            
            # Get total count
            if self.db.db_type == "postgresql":
                cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
            else:
                cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
            
            total_count = cursor.fetchone()[0]
            print(f"📈 Total records: {total_count}")
            
            if total_count == 0:
                print("📭 No data found")
                return
            
            # Get recent records
            limit = min(10, total_count)
            if self.db.db_type == "postgresql":
                cursor.execute(f"SELECT * FROM {table_name} ORDER BY id DESC LIMIT %s", (limit,))
            else:
                cursor.execute(f"SELECT * FROM {table_name} ORDER BY id DESC LIMIT ?", (limit,))
            
            columns = [desc[0] for desc in cursor.description]
            records = [dict(zip(columns, row)) for row in cursor.fetchall()]
            
            print(f"\n📋 Recent {limit} records:")
            print("-" * 60)
            
            for i, record in enumerate(records, 1):
                print(f"{i}. ID: {record['id']}")
                print(f"   Camera: {record.get('camera_id', 'N/A')}")
                print(f"   Time: {record.get('detection_time', record.get('event_time', record.get('count_time', 'N/A')))}")
                if 'confidence_score' in record:
                    print(f"   Confidence: {record['confidence_score']}")
                if 'in_count' in record and 'out_count' in record:
                    print(f"   Counts: In={record['in_count']}, Out={record['out_count']}")
                print("-" * 30)
                
        except Exception as e:
            print(f"❌ Error viewing data: {e}")
    
    def show_statistics(self):
        """Show application statistics"""
        print("\n📊 Application Statistics")
        print("-" * 50)
        
        try:
            days = int(input("Number of days to analyze (default 7): ") or "7")
        except ValueError:
            days = 7
        
        for app in self.apps:
            stats = self.db.get_app_statistics(app, days)
            if stats:
                print(f"\n📈 {app.replace('_', ' ').title()}:")
                print(f"   📸 Total Photos: {stats['total_photos']}")
                print(f"   📹 Unique Cameras: {stats['unique_cameras']}")
                print(f"   🎯 Avg Confidence: {stats['avg_confidence']:.2f}")
            else:
                print(f"\n📈 {app.replace('_', ' ').title()}: No data")
    
    def search_photos(self):
        """Search photos by criteria"""
        print("\n🔍 Photo Search")
        print("-" * 30)
        
        print("Search criteria:")
        print("1. By app name")
        print("2. By camera ID")
        print("3. By date range")
        print("4. By detection type")
        
        try:
            choice = int(input("\nEnter choice: "))
        except ValueError:
            print("❌ Invalid input")
            return
        
        try:
            cursor = self.db.connection.cursor()
            
            if choice == 1:
                app_name = input("Enter app name: ").strip()
                if self.db.db_type == "postgresql":
                    cursor.execute("""
                        SELECT * FROM telegram_photos 
                        WHERE app_name ILIKE %s 
                        ORDER BY sent_at DESC 
                        LIMIT 20
                    """, (f"%{app_name}%",))
                else:
                    cursor.execute("""
                        SELECT * FROM telegram_photos 
                        WHERE app_name LIKE ? 
                        ORDER BY sent_at DESC 
                        LIMIT 20
                    """, (f"%{app_name}%",))
            
            elif choice == 2:
                camera_id = input("Enter camera ID: ").strip()
                if self.db.db_type == "postgresql":
                    cursor.execute("""
                        SELECT * FROM telegram_photos 
                        WHERE camera_id ILIKE %s 
                        ORDER BY sent_at DESC 
                        LIMIT 20
                    """, (f"%{camera_id}%",))
                else:
                    cursor.execute("""
                        SELECT * FROM telegram_photos 
                        WHERE camera_id LIKE ? 
                        ORDER BY sent_at DESC 
                        LIMIT 20
                    """, (f"%{camera_id}%",))
            
            elif choice == 3:
                days = int(input("Number of days back: "))
                if self.db.db_type == "postgresql":
                    cursor.execute("""
                        SELECT * FROM telegram_photos 
                        WHERE sent_at >= CURRENT_DATE - INTERVAL '%s days'
                        ORDER BY sent_at DESC 
                        LIMIT 20
                    """, (days,))
                else:
                    cursor.execute(f"""
                        SELECT * FROM telegram_photos 
                        WHERE sent_at >= datetime('now', '-{days} days')
                        ORDER BY sent_at DESC 
                        LIMIT 20
                    """)
            
            elif choice == 4:
                detection_type = input("Enter detection type: ").strip()
                if self.db.db_type == "postgresql":
                    cursor.execute("""
                        SELECT * FROM telegram_photos 
                        WHERE detection_type ILIKE %s 
                        ORDER BY sent_at DESC 
                        LIMIT 20
                    """, (f"%{detection_type}%",))
                else:
                    cursor.execute("""
                        SELECT * FROM telegram_photos 
                        WHERE detection_type LIKE ? 
                        ORDER BY sent_at DESC 
                        LIMIT 20
                    """, (f"%{detection_type}%",))
            
            else:
                print("❌ Invalid choice")
                return
            
            columns = [desc[0] for desc in cursor.description]
            photos = [dict(zip(columns, row)) for row in cursor.fetchall()]
            
            if not photos:
                print("📭 No photos found")
                return
            
            print(f"\n🔍 Found {len(photos)} photos:")
            print("-" * 60)
            
            for i, photo in enumerate(photos, 1):
                print(f"{i}. {photo['app_name']} - {photo['camera_id'] or 'N/A'}")
                print(f"   {photo['sent_at']} - {photo['caption'] or 'N/A'}")
                print("-" * 30)
                
        except Exception as e:
            print(f"❌ Error searching photos: {e}")
    
    def cleanup_old_data(self):
        """Clean up old data"""
        print("\n🗑️ Data Cleanup")
        print("-" * 30)
        
        try:
            days = int(input("Delete data older than (days): "))
            confirm = input(f"⚠️ This will delete data older than {days} days. Continue? (y/N): ")
            
            if confirm.lower() != 'y':
                print("❌ Cleanup cancelled")
                return
            
            cursor = self.db.connection.cursor()
            
            # Delete old telegram photos
            if self.db.db_type == "postgresql":
                cursor.execute("""
                    DELETE FROM telegram_photos 
                    WHERE sent_at < CURRENT_DATE - INTERVAL '%s days'
                """, (days,))
            else:
                cursor.execute("""
                    DELETE FROM telegram_photos 
                    WHERE sent_at < datetime('now', '-{} days')
                """.format(days))
            
            photos_deleted = cursor.rowcount
            
            # Delete old data from other tables
            tables = ['fire_detections', 'fall_detections', 'qpos_events', 
                     'heatmap_data', 'shoplifting_events', 'people_counts']
            
            total_deleted = photos_deleted
            
            for table in tables:
                try:
                    if self.db.db_type == "postgresql":
                        time_column = 'detection_time' if table != 'people_counts' else 'count_time'
                        if table == 'qpos_events':
                            time_column = 'event_time'
                        elif table == 'heatmap_data':
                            time_column = 'generated_time'
                        
                        cursor.execute(f"""
                            DELETE FROM {table} 
                            WHERE {time_column} < CURRENT_DATE - INTERVAL '%s days'
                        """, (days,))
                    else:
                        time_column = 'detection_time' if table != 'people_counts' else 'count_time'
                        if table == 'qpos_events':
                            time_column = 'event_time'
                        elif table == 'heatmap_data':
                            time_column = 'generated_time'
                        
                        cursor.execute(f"""
                            DELETE FROM {table} 
                            WHERE {time_column} < datetime('now', '-{days} days')
                        """)
                    
                    total_deleted += cursor.rowcount
                    
                except Exception as e:
                    print(f"⚠️ Warning: Could not clean {table}: {e}")
            
            self.db.connection.commit()
            print(f"✅ Cleanup completed: {total_deleted} records deleted")
            
        except Exception as e:
            print(f"❌ Error during cleanup: {e}")
    
    def run(self):
        """Run the interactive viewer"""
        while True:
            self.show_main_menu()
            
            try:
                choice = int(input("\nEnter your choice: "))
            except ValueError:
                print("❌ Invalid input")
                continue
            
            if choice == 0:
                print("👋 Goodbye!")
                break
            elif choice == 1:
                self.view_telegram_photos()
            elif choice == 2:
                self.view_app_data("fire_detection", "fire_detections")
            elif choice == 3:
                self.view_app_data("fall_detection", "fall_detections")
            elif choice == 4:
                self.view_app_data("qpos_detection", "qpos_events")
            elif choice == 5:
                self.view_app_data("heatmap", "heatmap_data")
            elif choice == 6:
                self.view_app_data("shoplifting_detection", "shoplifting_events")
            elif choice == 7:
                self.view_app_data("people_counting", "people_counts")
            elif choice == 8:
                self.show_statistics()
            elif choice == 9:
                self.search_photos()
            elif choice == 10:
                self.cleanup_old_data()
            else:
                print("❌ Invalid choice")
            
            input("\nPress Enter to continue...")


def main():
    """Main function"""
    parser = argparse.ArgumentParser(description="Database Viewer and Manager")
    parser.add_argument("--db-type", choices=["sqlite", "postgresql"], default="sqlite",
                       help="Database type (default: sqlite)")
    parser.add_argument("--db-host", help="Database host (for PostgreSQL)")
    parser.add_argument("--db-port", help="Database port (for PostgreSQL)")
    parser.add_argument("--db-name", help="Database name (for PostgreSQL)")
    parser.add_argument("--db-user", help="Database user (for PostgreSQL)")
    parser.add_argument("--db-password", help="Database password (for PostgreSQL)")
    
    args = parser.parse_args()
    
    # Prepare database config
    db_config = None
    if args.db_type == "postgresql":
        db_config = {
            'host': args.db_host or os.getenv('DB_HOST', '13.203.174.188'),
            'port': args.db_port or os.getenv('DB_PORT', '5432'),
            'database': args.db_name or os.getenv('DB_NAME', 'diy_common_db'),
            'user': args.db_user or os.getenv('DB_USER', 'postgres'),
            'password': args.db_password or os.getenv('DB_PASSWORD', 'Tneural01')
        }
    
    try:
        viewer = DatabaseViewer(args.db_type, db_config)
        viewer.run()
    except KeyboardInterrupt:
        print("\n👋 Goodbye!")
    except Exception as e:
        print(f"❌ Error: {e}")


if __name__ == "__main__":
    main()
