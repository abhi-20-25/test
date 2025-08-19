import requests
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from datetime import datetime, timedelta
import os
import io
import pandas as pd

# Add database integration
try:
    from people_counting_db import PeopleCountingDB
    DB_AVAILABLE = True
except ImportError:
    DB_AVAILABLE = False
    print("Warning: Database integration not available. Install people_counting_db.py")

class TelegramReporter:
    def __init__(self):
        self.bot_token = os.getenv('TELEGRAM_BOT_TOKEN')
        self.chat_id = os.getenv('TELEGRAM_CHAT_ID')
        self.base_url = f'https://api.telegram.org/bot{self.bot_token}'
        
        # Initialize database integration
        self.db = None
        if DB_AVAILABLE:
            try:
                self.db = PeopleCountingDB()
                print("✅ Database integration initialized")
            except Exception as e:
                print(f"❌ Database integration failed: {e}")
    
    def send_message(self, message, parse_mode='HTML'):
        """Send text message to Telegram"""
        try:
            url = f'{self.base_url}/sendMessage'
            data = {
                'chat_id': self.chat_id,
                'text': message,
                'parse_mode': parse_mode
            }
            response = requests.post(url, data=data)
            response.raise_for_status()
            print(f"Message sent successfully: {message[:50]}...")
            return True
        except Exception as e:
            print(f"Error sending message: {e}")
            return False
    
    def send_photo(self, photo_data, caption=""):
        """Send photo to Telegram"""
        try:
            url = f'{self.base_url}/sendPhoto'
            files = {'photo': ('chart.png', photo_data, 'image/png')}
            data = {'chat_id': self.chat_id, 'caption': caption}
            response = requests.post(url, data=data, files=files)
            response.raise_for_status()
            print("Photo sent successfully")
            return True
        except Exception as e:
            print(f"Error sending photo: {e}")
            return False
    
    def send_hourly_report(self, camera_id, in_count, out_count):
        """Send hourly report for a specific camera and store in database"""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        message = (
            f"📊 <b>Hourly People Counting Report</b>\n"
            f"<em>Camera: {camera_id}</em>\n"
            f"<em>Time: {timestamp}</em>\n\n"
            f"➡️ <b>IN:</b> <code>{in_count}</code>\n"
            f"⬅️ <b>OUT:</b> <code>{out_count}</code>\n"
            f"📈 <b>NET:</b> <code>{in_count - out_count}</code>"
        )
        
        # Send message and get response
        success = self.send_message(message)
        
        # Store in database if available
        if self.db and success:
            try:
                result = self.db.store_counting_data(
                    camera_id=camera_id,
                    in_count=in_count,
                    out_count=out_count,
                    metadata={
                        'timestamp': timestamp,
                        'report_type': 'hourly',
                        'telegram_success': True
                    }
                )
                print(f"✅ Hourly report stored in database: {result}")
            except Exception as db_error:
                print(f"❌ Failed to store in database: {db_error}")
        
        return success
    
    def generate_rush_hour_chart(self, hourly_data):
        """Generate rush hour analysis chart"""
        if not hourly_data:
            return None
        
        # Convert to DataFrame for easier manipulation
        df = pd.DataFrame(hourly_data)
        
        # Create figure with subplots
        fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(12, 10))
        
        # Plot 1: Hourly counts by camera
        cameras = df['camera_id'].unique()
        hours = sorted(df['hour'].unique())
        
        for camera in cameras:
            camera_data = df[df['camera_id'] == camera]
            ax1.plot(camera_data['hour'], camera_data['total_in'], 
                    marker='o', label=f'{camera} - IN', linewidth=2)
            ax1.plot(camera_data['hour'], camera_data['total_out'], 
                    marker='s', label=f'{camera} - OUT', linewidth=2)
        
        ax1.set_xlabel('Hour of Day')
        ax1.set_ylabel('Count')
        ax1.set_title('Hourly People Count by Camera')
        ax1.legend()
        ax1.grid(True, alpha=0.3)
        ax1.set_xticks(hours)
        
        # Plot 2: Total daily counts by camera
        daily_totals = df.groupby('camera_id').agg({
            'total_in': 'sum',
            'total_out': 'sum'
        }).reset_index()
        
        x = range(len(daily_totals))
        width = 0.35
        
        ax2.bar([i - width/2 for i in x], daily_totals['total_in'], 
               width, label='Total IN', color='green', alpha=0.7)
        ax2.bar([i + width/2 for i in x], daily_totals['total_out'], 
               width, label='Total OUT', color='red', alpha=0.7)
        
        ax2.set_xlabel('Camera')
        ax2.set_ylabel('Total Count')
        ax2.set_title('Daily Total Counts by Camera')
        ax2.set_xticks(x)
        ax2.set_xticklabels(daily_totals['camera_id'])
        ax2.legend()
        ax2.grid(True, alpha=0.3)
        
        plt.tight_layout()
        
        # Save to bytes buffer
        buffer = io.BytesIO()
        plt.savefig(buffer, format='png', dpi=300, bbox_inches='tight')
        buffer.seek(0)
        plt.close()
        
        return buffer
    
    def send_rush_hour_report(self, hourly_data):
        """Send comprehensive rush hour report with chart"""
        if not hourly_data:
            self.send_message("⚠️ No data available for rush hour report")
            return
        
        # Generate chart
        chart_buffer = self.generate_rush_hour_chart(hourly_data)
        if not chart_buffer:
            self.send_message("⚠️ Error generating chart")
            return
        
        # Calculate summary statistics
        df = pd.DataFrame(hourly_data)
        total_in = df['total_in'].sum()
        total_out = df['total_out'].sum()
        net_flow = total_in - total_out
        
        # Find peak hours
        peak_hour_in = df.loc[df['total_in'].idxmax(), 'hour'] if not df.empty else 0
        peak_hour_out = df.loc[df['total_out'].idxmax(), 'hour'] if not df.empty else 0
        
        # Generate caption
        timestamp = datetime.now().strftime("%Y-%m-%d")
        caption = (
            f"🚦 <b>Rush Hour Analysis Report</b>\n"
            f"<em>Date: {timestamp}</em>\n\n"
            f"📊 <b>Daily Summary:</b>\n"
            f"➡️ Total IN: <code>{total_in}</code>\n"
            f"⬅️ Total OUT: <code>{total_out}</code>\n"
            f"📈 Net Flow: <code>{net_flow}</code>\n\n"
            f"⏰ <b>Peak Hours:</b>\n"
            f"Peak IN: {int(peak_hour_in)}:00\n"
            f"Peak OUT: {int(peak_hour_out)}:00"
        )
        
        # Send chart with caption
        self.send_photo(chart_buffer, caption)
        
        # Send additional text report
        cameras = df['camera_id'].unique()
        camera_summary = "\n".join([
            f"📹 <b>{cam}:</b> IN={df[df['camera_id']==cam]['total_in'].sum()}, "
            f"OUT={df[df['camera_id']==cam]['total_out'].sum()}"
            for cam in cameras
        ])
        
        detailed_message = (
            f"📋 <b>Camera-wise Summary:</b>\n{camera_summary}\n\n"
            f"📈 <b>Analysis:</b>\n"
            f"{'🚶 High traffic detected' if total_in + total_out > 100 else '👥 Moderate traffic'}\n"
            f"{'✅ Positive net flow' if net_flow > 0 else '❌ Negative net flow' if net_flow < 0 else '⚖️ Balanced flow'}"
        )
        
        self.send_message(detailed_message) 