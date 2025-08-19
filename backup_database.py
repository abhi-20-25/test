#!/usr/bin/env python3
"""
Database Backup System for DIY Latest
Automated backup and restore functionality for all databases
"""

import os
import sys
import shutil
import subprocess
import time
import json
import gzip
from datetime import datetime, timedelta
from pathlib import Path

class DatabaseBackup:
    def __init__(self):
        self.backup_dir = Path("backups")
        self.backup_dir.mkdir(exist_ok=True)
        
        # Database configurations
        self.databases = {
            'sqlite_common': {
                'type': 'sqlite',
                'source': 'diy_common.db',
                'description': 'Common database for all apps'
            },
            'postgresql_common': {
                'type': 'postgresql',
                'host': '13.203.174.188',
                'port': '5432',
                'database': 'diy_common_db',
                'user': 'postgres',
                'password': 'Tneural01',
                'description': 'PostgreSQL common database'
            }
        }
        
        # Retention policy (days)
        self.retention_days = 30

    def log(self, message):
        """Log with timestamp"""
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        print(f"[{timestamp}] {message}")

    def backup_sqlite(self, db_config, backup_name):
        """Backup SQLite database"""
        source_file = db_config['source']
        
        if not os.path.exists(source_file):
            self.log(f"⚠️ SQLite database not found: {source_file}")
            return False
        
        try:
            # Create backup filename
            backup_file = self.backup_dir / f"{backup_name}.db"
            compressed_file = self.backup_dir / f"{backup_name}.db.gz"
            
            # Copy database file
            shutil.copy2(source_file, backup_file)
            
            # Compress backup
            with open(backup_file, 'rb') as f_in:
                with gzip.open(compressed_file, 'wb') as f_out:
                    shutil.copyfileobj(f_in, f_out)
            
            # Remove uncompressed file
            backup_file.unlink()
            
            # Get file size
            size_mb = compressed_file.stat().st_size / (1024 * 1024)
            
            self.log(f"✅ SQLite backup created: {compressed_file} ({size_mb:.1f} MB)")
            return str(compressed_file)
            
        except Exception as e:
            self.log(f"❌ SQLite backup failed: {e}")
            return False

    def backup_postgresql(self, db_config, backup_name):
        """Backup PostgreSQL database"""
        try:
            # Create backup filename
            backup_file = self.backup_dir / f"{backup_name}.sql"
            compressed_file = self.backup_dir / f"{backup_name}.sql.gz"
            
            # Set environment for pg_dump
            env = os.environ.copy()
            env['PGPASSWORD'] = db_config['password']
            
            # Run pg_dump
            cmd = [
                'pg_dump',
                '-h', db_config['host'],
                '-p', db_config['port'],
                '-U', db_config['user'],
                '-d', db_config['database'],
                '--verbose',
                '--no-password',
                '-f', str(backup_file)
            ]
            
            result = subprocess.run(cmd, env=env, capture_output=True, text=True)
            
            if result.returncode != 0:
                self.log(f"❌ pg_dump failed: {result.stderr}")
                return False
            
            # Compress backup
            with open(backup_file, 'rb') as f_in:
                with gzip.open(compressed_file, 'wb') as f_out:
                    shutil.copyfileobj(f_in, f_out)
            
            # Remove uncompressed file
            backup_file.unlink()
            
            # Get file size
            size_mb = compressed_file.stat().st_size / (1024 * 1024)
            
            self.log(f"✅ PostgreSQL backup created: {compressed_file} ({size_mb:.1f} MB)")
            return str(compressed_file)
            
        except Exception as e:
            self.log(f"❌ PostgreSQL backup failed: {e}")
            return False

    def create_backup(self, db_names=None):
        """Create backup for specified databases"""
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        
        if db_names is None:
            db_names = list(self.databases.keys())
        
        backup_info = {
            'timestamp': timestamp,
            'created_at': datetime.now().isoformat(),
            'databases': {},
            'success': True
        }
        
        self.log("💾 Starting database backup...")
        
        for db_name in db_names:
            if db_name not in self.databases:
                self.log(f"⚠️ Unknown database: {db_name}")
                continue
            
            db_config = self.databases[db_name]
            backup_name = f"{db_name}_{timestamp}"
            
            self.log(f"📦 Backing up {db_name} ({db_config['description']})...")
            
            if db_config['type'] == 'sqlite':
                result = self.backup_sqlite(db_config, backup_name)
            elif db_config['type'] == 'postgresql':
                result = self.backup_postgresql(db_config, backup_name)
            else:
                self.log(f"❌ Unknown database type: {db_config['type']}")
                result = False
            
            backup_info['databases'][db_name] = {
                'type': db_config['type'],
                'description': db_config['description'],
                'backup_file': result if result else None,
                'success': bool(result)
            }
            
            if not result:
                backup_info['success'] = False
        
        # Save backup metadata
        metadata_file = self.backup_dir / f"backup_info_{timestamp}.json"
        try:
            with open(metadata_file, 'w') as f:
                json.dump(backup_info, f, indent=2)
            self.log(f"📄 Backup metadata saved: {metadata_file}")
        except Exception as e:
            self.log(f"⚠️ Failed to save metadata: {e}")
        
        # Cleanup old backups
        self.cleanup_old_backups()
        
        return backup_info

    def restore_sqlite(self, backup_file, target_file):
        """Restore SQLite database"""
        try:
            # Decompress if needed
            if backup_file.endswith('.gz'):
                temp_file = backup_file[:-3]  # Remove .gz extension
                with gzip.open(backup_file, 'rb') as f_in:
                    with open(temp_file, 'wb') as f_out:
                        shutil.copyfileobj(f_in, f_out)
                source_file = temp_file
            else:
                source_file = backup_file
            
            # Copy to target location
            shutil.copy2(source_file, target_file)
            
            # Clean up temp file
            if backup_file.endswith('.gz') and os.path.exists(temp_file):
                os.remove(temp_file)
            
            self.log(f"✅ SQLite database restored: {target_file}")
            return True
            
        except Exception as e:
            self.log(f"❌ SQLite restore failed: {e}")
            return False

    def restore_postgresql(self, backup_file, db_config):
        """Restore PostgreSQL database"""
        try:
            # Decompress if needed
            if backup_file.endswith('.gz'):
                temp_file = backup_file[:-3]  # Remove .gz extension
                with gzip.open(backup_file, 'rb') as f_in:
                    with open(temp_file, 'wb') as f_out:
                        shutil.copyfileobj(f_in, f_out)
                source_file = temp_file
            else:
                source_file = backup_file
            
            # Set environment for psql
            env = os.environ.copy()
            env['PGPASSWORD'] = db_config['password']
            
            # Drop and recreate database
            drop_cmd = [
                'psql',
                '-h', db_config['host'],
                '-p', db_config['port'],
                '-U', db_config['user'],
                '-d', 'postgres',  # Connect to default database
                '-c', f"DROP DATABASE IF EXISTS {db_config['database']}"
            ]
            
            create_cmd = [
                'psql',
                '-h', db_config['host'],
                '-p', db_config['port'],
                '-U', db_config['user'],
                '-d', 'postgres',  # Connect to default database
                '-c', f"CREATE DATABASE {db_config['database']}"
            ]
            
            restore_cmd = [
                'psql',
                '-h', db_config['host'],
                '-p', db_config['port'],
                '-U', db_config['user'],
                '-d', db_config['database'],
                '-f', source_file
            ]
            
            # Execute commands
            for cmd in [drop_cmd, create_cmd, restore_cmd]:
                result = subprocess.run(cmd, env=env, capture_output=True, text=True)
                if result.returncode != 0:
                    self.log(f"❌ Command failed: {' '.join(cmd)}")
                    self.log(f"Error: {result.stderr}")
                    return False
            
            # Clean up temp file
            if backup_file.endswith('.gz') and os.path.exists(temp_file):
                os.remove(temp_file)
            
            self.log(f"✅ PostgreSQL database restored")
            return True
            
        except Exception as e:
            self.log(f"❌ PostgreSQL restore failed: {e}")
            return False

    def list_backups(self):
        """List available backups"""
        self.log("📋 Available backups:")
        
        backup_files = {}
        
        # Find all backup files
        for file in self.backup_dir.glob("*.db.gz"):
            timestamp = file.stem.split('_')[-2] + '_' + file.stem.split('_')[-1]
            if timestamp not in backup_files:
                backup_files[timestamp] = {}
            backup_files[timestamp]['sqlite'] = file
        
        for file in self.backup_dir.glob("*.sql.gz"):
            timestamp = file.stem.split('_')[-2] + '_' + file.stem.split('_')[-1]
            if timestamp not in backup_files:
                backup_files[timestamp] = {}
            backup_files[timestamp]['postgresql'] = file
        
        # Display backups
        for timestamp in sorted(backup_files.keys(), reverse=True):
            self.log(f"  📅 {timestamp}:")
            for db_type, file in backup_files[timestamp].items():
                size_mb = file.stat().st_size / (1024 * 1024)
                self.log(f"    - {db_type}: {file.name} ({size_mb:.1f} MB)")
        
        return backup_files

    def cleanup_old_backups(self):
        """Remove backups older than retention period"""
        self.log(f"🧹 Cleaning up backups older than {self.retention_days} days...")
        
        cutoff_date = datetime.now() - timedelta(days=self.retention_days)
        removed_count = 0
        
        for file in self.backup_dir.glob("*"):
            if file.is_file() and file.stat().st_mtime < cutoff_date.timestamp():
                try:
                    file.unlink()
                    removed_count += 1
                    self.log(f"🗑️ Removed old backup: {file.name}")
                except Exception as e:
                    self.log(f"⚠️ Failed to remove {file.name}: {e}")
        
        if removed_count == 0:
            self.log("✅ No old backups to clean up")
        else:
            self.log(f"✅ Cleaned up {removed_count} old backup files")

    def automated_backup(self):
        """Run automated backup with error handling"""
        try:
            self.log("🤖 Starting automated backup...")
            backup_info = self.create_backup()
            
            if backup_info['success']:
                self.log("✅ Automated backup completed successfully")
            else:
                self.log("⚠️ Automated backup completed with some failures")
            
            return backup_info['success']
            
        except Exception as e:
            self.log(f"❌ Automated backup failed: {e}")
            return False

def main():
    """Main function"""
    import argparse
    
    parser = argparse.ArgumentParser(description='DIY Latest Database Backup System')
    parser.add_argument('action', choices=['backup', 'restore', 'list', 'cleanup', 'auto'],
                       help='Action to perform')
    parser.add_argument('--databases', '-d', nargs='+', 
                       choices=['sqlite_common', 'postgresql_common'],
                       help='Specific databases to backup')
    parser.add_argument('--timestamp', '-t', 
                       help='Timestamp for restore operation')
    parser.add_argument('--retention-days', type=int, default=30,
                       help='Retention period in days for cleanup')
    
    args = parser.parse_args()
    
    backup_system = DatabaseBackup()
    backup_system.retention_days = args.retention_days
    
    if args.action == 'backup':
        print("💾 DIY Latest Database Backup")
        print("=" * 40)
        result = backup_system.create_backup(args.databases)
        sys.exit(0 if result['success'] else 1)
    
    elif args.action == 'list':
        backup_system.list_backups()
    
    elif args.action == 'cleanup':
        backup_system.cleanup_old_backups()
    
    elif args.action == 'auto':
        success = backup_system.automated_backup()
        sys.exit(0 if success else 1)
    
    elif args.action == 'restore':
        if not args.timestamp:
            print("❌ Timestamp required for restore operation")
            print("Use --list to see available backups")
            sys.exit(1)
        
        print("🔄 Database restore not yet implemented")
        print("Please restore manually using the backup files")
        sys.exit(1)

if __name__ == "__main__":
    main()
