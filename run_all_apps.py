#!/usr/bin/env python3
"""
DIY Latest - Run All Apps with Auto-Shutdown
Runs all detection applications and automatically stops them after specified time
"""

import subprocess
import time
import signal
import sys
import os
import threading
from datetime import datetime, timedelta
import psutil
import json

class AppRunner:
    def __init__(self, runtime_minutes=2):
        self.runtime_minutes = runtime_minutes
        self.processes = []
        self.running = True
        self.start_time = datetime.now()
        self.log_file = f"app_runner_log_{self.start_time.strftime('%Y%m%d_%H%M%S')}.txt"
        
        # App configurations
        self.apps = {
            'frontend': {
                'name': 'Frontend Web Interface',
                'command': ['python3', 'frontend/start_frontend.py'],
                'cwd': '/home/abhijith/diy_latest',
                'essential': True
            },
            'fire_detection': {
                'name': 'Fire Detection System',
                'command': ['python3', 'yolo11seg-track-with-db.py'],
                'cwd': '/home/abhijith/diy_latest/yolo11_seg_fire_alert_msg',
                'essential': False
            },
            'people_counting': {
                'name': 'People Counting System',
                'command': ['python3', 'main.py'],
                'cwd': '/home/abhijith/diy_latest/counting_people',
                'essential': False
            },
            'fall_detection': {
                'name': 'Fall Detection System',
                'command': ['python3', 'fall_det.py'],
                'cwd': '/home/abhijith/diy_latest/person_fall_detection',
                'essential': False
            },
            'shoplifting_detection': {
                'name': 'Shoplifting Detection System',
                'command': ['python3', 'main.py'],
                'cwd': '/home/abhijith/diy_latest/yolo-pose-shoplifting',
                'essential': False
            },
            'heatmap': {
                'name': 'Heatmap Generation System',
                'command': ['python3', 'start.py'],
                'cwd': '/home/abhijith/diy_latest/heatMap',
                'essential': False
            },
            'qpos': {
                'name': 'QPOS Display Control',
                'command': ['bash', 'run_qpos.sh'],
                'cwd': '/home/abhijith/diy_latest/QPOS_display_off',
                'essential': False
            }
        }
        
        # Setup signal handlers
        signal.signal(signal.SIGINT, self.signal_handler)
        signal.signal(signal.SIGTERM, self.signal_handler)

    def log(self, message):
        """Log message with timestamp"""
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        log_msg = f"[{timestamp}] {message}"
        print(log_msg)
        
        # Write to log file
        try:
            with open(self.log_file, 'a') as f:
                f.write(log_msg + '\n')
        except:
            pass

    def check_dependencies(self):
        """Check if required files exist"""
        self.log("🔍 Checking dependencies...")
        
        missing_files = []
        for app_id, app_info in self.apps.items():
            app_dir = app_info['cwd']
            if app_info['command'][1].endswith('.py'):
                script_path = os.path.join(app_dir, app_info['command'][1])
            else:
                script_path = os.path.join(app_dir, app_info['command'][1])
            
            if not os.path.exists(script_path):
                missing_files.append(f"{app_id}: {script_path}")
        
        if missing_files:
            self.log("❌ Missing files:")
            for file in missing_files:
                self.log(f"   - {file}")
            return False
        
        self.log("✅ All required files found")
        return True

    def backup_database(self):
        """Create database backup before starting"""
        self.log("💾 Creating database backup...")
        
        try:
            # Create backup directory
            backup_dir = "backups"
            os.makedirs(backup_dir, exist_ok=True)
            
            # Backup SQLite database
            sqlite_backup = f"{backup_dir}/diy_common_backup_{self.start_time.strftime('%Y%m%d_%H%M%S')}.db"
            if os.path.exists("diy_common.db"):
                subprocess.run(['cp', 'diy_common.db', sqlite_backup], 
                             cwd='/home/abhijith/diy_latest', check=True)
                self.log(f"✅ SQLite backup created: {sqlite_backup}")
            
            # Backup PostgreSQL database (if configured)
            try:
                import psycopg2
                pg_backup = f"{backup_dir}/postgresql_backup_{self.start_time.strftime('%Y%m%d_%H%M%S')}.sql"
                subprocess.run([
                    'pg_dump', 
                    '-h', '13.203.174.188',
                    '-U', 'postgres',
                    '-d', 'diy_common_db',
                    '-f', pg_backup
                ], cwd='/home/abhijith/diy_latest', check=True, 
                env={**os.environ, 'PGPASSWORD': 'Tneural01'})
                self.log(f"✅ PostgreSQL backup created: {pg_backup}")
            except:
                self.log("⚠️ PostgreSQL backup skipped (not available)")
            
            return True
        except Exception as e:
            self.log(f"❌ Backup failed: {e}")
            return False

    def start_app(self, app_id, app_info):
        """Start individual application"""
        try:
            self.log(f"🚀 Starting {app_info['name']}...")
            
            # Set environment variables for better error handling
            env = os.environ.copy()
            env['PYTHONUNBUFFERED'] = '1'
            env['PYTHONPATH'] = '/home/abhijith/diy_latest'
            
            # Start process
            process = subprocess.Popen(
                app_info['command'],
                cwd=app_info['cwd'],
                env=env,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                universal_newlines=True,
                bufsize=1
            )
            
            self.processes.append({
                'id': app_id,
                'name': app_info['name'],
                'process': process,
                'essential': app_info['essential'],
                'start_time': datetime.now()
            })
            
            self.log(f"✅ {app_info['name']} started (PID: {process.pid})")
            
            # Start log monitoring thread
            threading.Thread(
                target=self.monitor_app_logs,
                args=(app_id, process),
                daemon=True
            ).start()
            
            return True
            
        except Exception as e:
            self.log(f"❌ Failed to start {app_info['name']}: {e}")
            return False

    def monitor_app_logs(self, app_id, process):
        """Monitor application logs"""
        try:
            for line in iter(process.stdout.readline, ''):
                if line and self.running:
                    # Filter important messages
                    if any(keyword in line.lower() for keyword in 
                          ['error', 'failed', 'exception', 'warning', 'started', 'running']):
                        self.log(f"[{app_id}] {line.strip()}")
        except:
            pass

    def start_all_apps(self):
        """Start all applications"""
        self.log("🎯 Starting all applications...")
        self.log(f"⏱️ Runtime: {self.runtime_minutes} minutes")
        
        # Start frontend first (essential)
        if 'frontend' in self.apps:
            if self.start_app('frontend', self.apps['frontend']):
                time.sleep(3)  # Wait for frontend to initialize
            else:
                self.log("❌ Failed to start frontend - aborting")
                return False
        
        # Start detection apps
        for app_id, app_info in self.apps.items():
            if app_id != 'frontend' and self.running:
                self.start_app(app_id, app_info)
                time.sleep(2)  # Small delay between starts
        
        self.log(f"🎉 Started {len(self.processes)} applications")
        return True

    def check_app_status(self):
        """Check status of all running apps"""
        active_count = 0
        for app in self.processes:
            if app['process'].poll() is None:
                active_count += 1
            else:
                self.log(f"⚠️ {app['name']} has stopped")
        
        return active_count

    def stop_all_apps(self):
        """Stop all applications gracefully"""
        self.log("🛑 Stopping all applications...")
        
        for app in self.processes:
            try:
                if app['process'].poll() is None:
                    self.log(f"⏹️ Stopping {app['name']}...")
                    
                    # Send SIGTERM first
                    app['process'].terminate()
                    
                    # Wait for graceful shutdown
                    try:
                        app['process'].wait(timeout=10)
                        self.log(f"✅ {app['name']} stopped gracefully")
                    except subprocess.TimeoutExpired:
                        # Force kill if needed
                        app['process'].kill()
                        app['process'].wait()
                        self.log(f"🔨 {app['name']} force stopped")
                        
            except Exception as e:
                self.log(f"❌ Error stopping {app['name']}: {e}")
        
        self.log("✅ All applications stopped")

    def monitor_runtime(self):
        """Monitor runtime and auto-shutdown"""
        end_time = self.start_time + timedelta(minutes=self.runtime_minutes)
        
        while self.running and datetime.now() < end_time:
            remaining = end_time - datetime.now()
            if remaining.total_seconds() > 60:
                minutes_left = int(remaining.total_seconds() / 60)
                self.log(f"⏰ {minutes_left} minutes remaining...")
            elif remaining.total_seconds() > 0:
                seconds_left = int(remaining.total_seconds())
                self.log(f"⏰ {seconds_left} seconds remaining...")
            
            # Check app status
            active_count = self.check_app_status()
            if active_count == 0:
                self.log("⚠️ All apps have stopped - exiting early")
                break
            
            time.sleep(30)  # Check every 30 seconds
        
        if self.running:
            self.log(f"⏰ Runtime limit ({self.runtime_minutes} minutes) reached")
            self.running = False

    def generate_report(self):
        """Generate session report"""
        self.log("📊 Generating session report...")
        
        runtime = datetime.now() - self.start_time
        
        report = {
            'session_start': self.start_time.isoformat(),
            'session_end': datetime.now().isoformat(),
            'runtime_minutes': runtime.total_seconds() / 60,
            'target_runtime': self.runtime_minutes,
            'apps_started': len(self.processes),
            'apps': []
        }
        
        for app in self.processes:
            app_runtime = datetime.now() - app['start_time']
            report['apps'].append({
                'id': app['id'],
                'name': app['name'],
                'essential': app['essential'],
                'pid': app['process'].pid,
                'runtime_minutes': app_runtime.total_seconds() / 60,
                'exit_code': app['process'].returncode
            })
        
        # Save report
        report_file = f"session_report_{self.start_time.strftime('%Y%m%d_%H%M%S')}.json"
        try:
            with open(report_file, 'w') as f:
                json.dump(report, f, indent=2)
            self.log(f"📄 Report saved: {report_file}")
        except Exception as e:
            self.log(f"❌ Failed to save report: {e}")
        
        # Print summary
        self.log("=" * 60)
        self.log("📊 SESSION SUMMARY")
        self.log("=" * 60)
        self.log(f"⏱️ Total Runtime: {runtime.total_seconds()/60:.1f} minutes")
        self.log(f"🚀 Apps Started: {len(self.processes)}")
        self.log(f"📄 Log File: {self.log_file}")
        self.log(f"📊 Report File: {report_file}")
        self.log("=" * 60)

    def signal_handler(self, signum, frame):
        """Handle shutdown signals"""
        self.log(f"🛑 Received signal {signum} - shutting down...")
        self.running = False

    def run(self):
        """Main execution function"""
        try:
            self.log("🎯 DIY Latest App Runner Starting...")
            self.log("=" * 60)
            
            # Check dependencies
            if not self.check_dependencies():
                self.log("❌ Dependency check failed - aborting")
                return False
            
            # Create backup
            if not self.backup_database():
                self.log("⚠️ Backup failed but continuing...")
            
            # Start all apps
            if not self.start_all_apps():
                self.log("❌ Failed to start apps - aborting")
                return False
            
            self.log("✅ All systems started successfully!")
            self.log(f"🌐 Frontend: http://localhost:5000")
            self.log(f"🌐 Frontend UI: http://localhost:3000")
            self.log(f"⏰ Will auto-shutdown after {self.runtime_minutes} minutes")
            
            # Monitor runtime
            monitor_thread = threading.Thread(target=self.monitor_runtime, daemon=True)
            monitor_thread.start()
            
            # Keep running until time limit or signal
            monitor_thread.join()
            
            return True
            
        except Exception as e:
            self.log(f"❌ Critical error: {e}")
            return False
        
        finally:
            # Always cleanup
            self.stop_all_apps()
            self.generate_report()

def main():
    """Main function"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Run all DIY Latest apps with auto-shutdown')
    parser.add_argument('--runtime', '-t', type=int, default=2,
                       help='Runtime in minutes (default: 2)')
    parser.add_argument('--no-backup', action='store_true',
                       help='Skip database backup')
    
    args = parser.parse_args()
    
    print("🔥 DIY Latest - App Runner")
    print("=" * 40)
    print(f"⏱️ Runtime: {args.runtime} minutes")
    print(f"💾 Backup: {'Disabled' if args.no_backup else 'Enabled'}")
    print("=" * 40)
    
    runner = AppRunner(runtime_minutes=args.runtime)
    if args.no_backup:
        runner.backup_database = lambda: True  # Skip backup
    
    try:
        success = runner.run()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n🛑 Interrupted by user")
        sys.exit(1)

if __name__ == "__main__":
    main()
