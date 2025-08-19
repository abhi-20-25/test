#!/usr/bin/env python3
"""
DIY Latest - Run All Apps Continuously
Runs all detection applications continuously without auto-shutdown
"""

import subprocess
import time
import signal
import sys
import os
import threading
from datetime import datetime
import json

try:
    import psutil
    PSUTIL_AVAILABLE = True
except ImportError:
    PSUTIL_AVAILABLE = False

class ContinuousAppRunner:
    def __init__(self):
        self.processes = []
        self.running = True
        self.start_time = datetime.now()
        self.log_file = f"continuous_runner_log_{self.start_time.strftime('%Y%m%d_%H%M%S')}.txt"
        
        # App configurations
        self.apps = {
            'frontend': {
                'name': 'Frontend Web Interface',
                'command': ['python3', 'frontend/start_frontend.py'],
                'cwd': '/home/abhijith/diy_latest',
                'essential': True,
                'restart_on_failure': True
            },
            'fire_detection': {
                'name': 'Fire Detection System',
                'command': ['python3', 'yolo11seg-track-with-db.py'],
                'cwd': '/home/abhijith/diy_latest/yolo11_seg_fire_alert_msg',
                'essential': False,
                'restart_on_failure': True
            },
            'people_counting': {
                'name': 'People Counting System',
                'command': ['python3', 'main.py'],
                'cwd': '/home/abhijith/diy_latest/counting_people',
                'essential': False,
                'restart_on_failure': True
            },
            'fall_detection': {
                'name': 'Fall Detection System',
                'command': ['python3', 'fall_det.py'],
                'cwd': '/home/abhijith/diy_latest/person_fall_detection',
                'essential': False,
                'restart_on_failure': True
            },
            'shoplifting_detection': {
                'name': 'Shoplifting Detection System',
                'command': ['python3', 'main.py'],
                'cwd': '/home/abhijith/diy_latest/yolo-pose-shoplifting',
                'essential': False,
                'restart_on_failure': True
            },
            'heatmap': {
                'name': 'Heatmap Generation System',
                'command': ['python3', 'start.py'],
                'cwd': '/home/abhijith/diy_latest/heatMap',
                'essential': False,
                'restart_on_failure': True
            },
            'qpos': {
                'name': 'QPOS Display Control',
                'command': ['bash', 'run_qpos.sh'],
                'cwd': '/home/abhijith/diy_latest/QPOS_display_off',
                'essential': False,
                'restart_on_failure': True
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
            
            app_entry = {
                'id': app_id,
                'name': app_info['name'],
                'process': process,
                'essential': app_info['essential'],
                'restart_on_failure': app_info['restart_on_failure'],
                'start_time': datetime.now(),
                'restart_count': 0
            }
            
            self.processes.append(app_entry)
            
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
        
        # Start frontend first (essential)
        if 'frontend' in self.apps:
            if self.start_app('frontend', self.apps['frontend']):
                time.sleep(5)  # Wait for frontend to initialize
            else:
                self.log("❌ Failed to start frontend - aborting")
                return False
        
        # Start detection apps
        for app_id, app_info in self.apps.items():
            if app_id != 'frontend' and self.running:
                self.start_app(app_id, app_info)
                time.sleep(3)  # Small delay between starts
        
        self.log(f"🎉 Started {len(self.processes)} applications")
        return True

    def check_app_status(self):
        """Check status of all running apps and restart if needed"""
        for app in self.processes[:]:  # Create a copy to avoid modification during iteration
            if app['process'].poll() is not None:  # Process has terminated
                self.log(f"⚠️ {app['name']} has stopped (exit code: {app['process'].returncode})")
                
                if app['restart_on_failure'] and self.running:
                    app['restart_count'] += 1
                    if app['restart_count'] <= 3:  # Max 3 restart attempts
                        self.log(f"🔄 Restarting {app['name']} (attempt {app['restart_count']}/3)...")
                        
                        # Remove old process from list
                        self.processes.remove(app)
                        
                        # Wait a bit before restarting
                        time.sleep(5)
                        
                        # Restart the app
                        if app['id'] in self.apps:
                            self.start_app(app['id'], self.apps[app['id']])
                    else:
                        self.log(f"❌ {app['name']} failed too many times - giving up")
                        if app['essential']:
                            self.log("💥 Essential app failed - shutting down system")
                            self.running = False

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

    def monitor_continuously(self):
        """Monitor apps continuously"""
        self.log("🔄 Starting continuous monitoring...")
        
        while self.running:
            try:
                # Check app status
                self.check_app_status()
                
                # Log status every 5 minutes
                runtime = datetime.now() - self.start_time
                if int(runtime.total_seconds()) % 300 == 0:  # Every 5 minutes
                    active_count = sum(1 for app in self.processes if app['process'].poll() is None)
                    self.log(f"📊 Status: {active_count}/{len(self.processes)} apps running (runtime: {runtime.total_seconds()/60:.1f} min)")
                
                # Sleep for 30 seconds before next check
                time.sleep(30)
                
            except Exception as e:
                self.log(f"❌ Monitor error: {e}")
                time.sleep(30)

    def generate_status_report(self):
        """Generate current status report"""
        runtime = datetime.now() - self.start_time
        
        report = {
            'session_start': self.start_time.isoformat(),
            'current_time': datetime.now().isoformat(),
            'runtime_minutes': runtime.total_seconds() / 60,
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
                'running': app['process'].poll() is None,
                'runtime_minutes': app_runtime.total_seconds() / 60,
                'restart_count': app['restart_count'],
                'exit_code': app['process'].returncode
            })
        
        return report

    def signal_handler(self, signum, frame):
        """Handle shutdown signals"""
        self.log(f"🛑 Received signal {signum} - shutting down...")
        self.running = False

    def run(self):
        """Main execution function"""
        try:
            self.log("🎯 DIY Latest Continuous App Runner Starting...")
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
            self.log("⏰ Running continuously - Press Ctrl+C to stop")
            
            # Monitor continuously
            self.monitor_continuously()
            
            return True
            
        except Exception as e:
            self.log(f"❌ Critical error: {e}")
            return False
        
        finally:
            # Always cleanup
            self.stop_all_apps()
            
            # Generate final report
            report = self.generate_status_report()
            report_file = f"continuous_session_report_{self.start_time.strftime('%Y%m%d_%H%M%S')}.json"
            try:
                with open(report_file, 'w') as f:
                    json.dump(report, f, indent=2)
                self.log(f"📄 Final report saved: {report_file}")
            except Exception as e:
                self.log(f"❌ Failed to save report: {e}")

def main():
    """Main function"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Run all DIY Latest apps continuously')
    parser.add_argument('--no-backup', action='store_true',
                       help='Skip database backup')
    parser.add_argument('--status', action='store_true',
                       help='Show status of running apps')
    
    args = parser.parse_args()
    
    if args.status:
        # Show status of running processes
        print("🔍 Checking status of DIY Latest apps...")
        
        if PSUTIL_AVAILABLE:
            running_processes = []
            for proc in psutil.process_iter(['pid', 'name', 'cmdline']):
                try:
                    cmdline = ' '.join(proc.info['cmdline'] or [])
                    if any(app in cmdline for app in ['run_apps_continuous.py', 'start_frontend.py', 'yolo11seg-track', 'main.py', 'fall_det.py']):
                        running_processes.append(f"PID {proc.info['pid']}: {cmdline}")
                except:
                    pass
            
            if running_processes:
                print(f"✅ Found {len(running_processes)} running processes:")
                for proc in running_processes:
                    print(f"  - {proc}")
            else:
                print("❌ No DIY Latest processes found running")
        else:
            print("⚠️ psutil not available - showing basic process list:")
            os.system("ps aux | grep -E '(start_frontend|yolo11seg|main.py|fall_det)' | grep -v grep")
        return
    
    print("🔥 DIY Latest - Continuous App Runner")
    print("=" * 50)
    print("⏰ Mode: Continuous operation")
    print(f"💾 Backup: {'Disabled' if args.no_backup else 'Enabled'}")
    print("🛑 Stop: Press Ctrl+C")
    print("=" * 50)
    
    runner = ContinuousAppRunner()
    if args.no_backup:
        runner.backup_database = lambda: True  # Skip backup
    
    try:
        success = runner.run()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n🛑 Interrupted by user")
        sys.exit(0)

if __name__ == "__main__":
    main()
