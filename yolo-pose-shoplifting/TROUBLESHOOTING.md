# TheftApp Troubleshooting Guide

This guide helps you diagnose and fix common issues with the TheftApp system.

## 🔍 Quick Diagnostic Tests

### 1. Basic Configuration Test (No Dependencies)
```bash
python3 test_basic.py
```
This tests environment variables, required files, and camera configuration without requiring psycopg2.

### 2. Full System Test
```bash
# Option 1: Install psycopg2 locally
pip install psycopg2-binary
python3 test_debug.py

# Option 2: Run inside Docker (recommended)
docker run --rm theftapp_detector python3 test_debug.py
```
This tests database connectivity, Telegram configuration, and camera setup.

### 3. Docker Test
```bash
docker-compose up --build
```
This runs the complete system in Docker containers.

## 🚨 Common Issues and Solutions

### 1. Telegram Notifications Not Being Sent

**Symptoms:**
- No Telegram messages received
- Logs show "Telegram not configured"

**Solutions:**

#### Check Telegram Configuration
```bash
# Verify environment variables
echo $TELEGRAM_BOT_TOKEN
echo $TELEGRAM_CHAT_ID
```

#### Test Telegram Bot
```bash
# Test bot token validity
curl "https://api.telegram.org/bot$TELEGRAM_BOT_TOKEN/getMe"
```

#### Verify Chat ID
1. Send a message to your bot
2. Check the chat ID: `https://api.telegram.org/bot$TELEGRAM_BOT_TOKEN/getUpdates`

#### Fix Configuration
```bash
# Update config.env
TELEGRAM_BOT_TOKEN=your_bot_token_here
TELEGRAM_CHAT_ID=your_chat_id_here
```

### 2. Database Entries Not Being Created

**Symptoms:**
- No entries in `suspicious_events` table
- Logs show database connection errors

**Solutions:**

#### Check Database Connection
```bash
# Test database connection
python3 setup_external_db.py
```

#### Verify Database Schema
```sql
-- Check if screenshot_path column exists
SELECT column_name 
FROM information_schema.columns 
WHERE table_name = 'suspicious_events' 
AND column_name = 'screenshot_path';
```

#### Fix Missing Column
```sql
-- Add screenshot_path column if missing
ALTER TABLE suspicious_events ADD COLUMN screenshot_path TEXT;
```

### 3. Screenshots Not Being Saved

**Symptoms:**
- No screenshot files in `screenshots/` directory
- Logs show "Failed to save screenshot"

**Solutions:**

#### Check Directory Permissions
```bash
# Ensure screenshots directory exists and is writable
mkdir -p screenshots
chmod 755 screenshots
```

#### Verify OpenCV Installation
```bash
# Test OpenCV
python3 -c "import cv2; print('OpenCV version:', cv2.__version__)"
```

### 4. ModuleNotFoundError: No module named 'psycopg2'

**Symptoms:**
- Error when running `python3 test_debug.py` locally
- Error when running `python3 setup_external_db.py` locally

**Solutions:**

#### Install psycopg2 Locally
```bash
# Install the PostgreSQL adapter
pip install psycopg2-binary

# Or if you're using Python 3.9+
pip install psycopg2-binary==2.9.5
```

#### Run Inside Docker (Recommended)
```bash
# Test database setup
docker run --rm theftapp_detector python3 setup_external_db.py

# Run diagnostic tests
docker run --rm theftapp_detector python3 test_debug.py
```

#### Alternative: Use Basic Test
```bash
# Run basic test without psycopg2
python3 test_basic.py
```

#### Check Disk Space
```bash
# Ensure sufficient disk space
df -h
```

### 4. Duplicate Detection Not Working

**Symptoms:**
- Multiple alerts for the same person
- No "DUPLICATE" annotations

**Solutions:**

#### Check Person ID Generation
```python
# Test person ID generation
import hashlib
keypoints = [[0.1, 0.2], [0.3, 0.4]]  # Sample keypoints
keypoints_str = str(sorted(keypoints))
person_id = hashlib.md5(keypoints_str.encode()).hexdigest()[:8]
print(f"Person ID: {person_id}")
```

#### Verify Duplicate Detection Logic
- Check logs for "Duplicate theft detection ignored" messages
- Ensure `detected_person_ids` set is being maintained

### 5. Camera Stream Issues

**Symptoms:**
- "Could not open RTSP stream" errors
- No video processing

**Solutions:**

#### Test RTSP URLs
```bash
# Test RTSP stream with ffmpeg
ffmpeg -i "rtsp://your_camera_url" -t 5 -f null -
```

#### Check Network Connectivity
```bash
# Test network connection to camera
ping camera_ip_address
```

#### Verify Camera Configuration
```bash
# Check cameras.json format
cat cameras.json
```

### 6. GPU/CUDA Issues

**Symptoms:**
- "CUDA not available" messages
- Slow processing

**Solutions:**

#### Check CUDA Installation
```bash
# Verify CUDA installation
nvcc --version
nvidia-smi
```

#### Test PyTorch CUDA
```python
import torch
print(f"CUDA available: {torch.cuda.is_available()}")
print(f"CUDA device count: {torch.cuda.device_count()}")
```

#### Fix CUDA Version Mismatch
```bash
# Reinstall PyTorch with correct CUDA version
pip install torch torchvision --index-url https://download.pytorch.org/whl/cu124
```

### 7. Docker Issues

**Symptoms:**
- Docker build failures
- Container startup errors

**Solutions:**

#### Check Docker Installation
```bash
# Verify Docker
docker --version
docker-compose --version
```

#### Clean Docker Cache
```bash
# Clean build cache
docker system prune -a
docker-compose build --no-cache
```

#### Check Docker Logs
```bash
# View container logs
docker-compose logs theftapp_detector
```

## 🔧 Advanced Debugging

### Enable Verbose Logging

Edit `main_docker.py` to increase log level:

```python
logging.basicConfig(
    level=logging.DEBUG,  # Change from INFO to DEBUG
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/theftapp_detector.log'),
        logging.StreamHandler()
    ]
)
```

### Test Individual Components

#### Test Database Only
```bash
python3 setup_external_db.py
```

#### Test Telegram Only
```python
import asyncio
from telegram import Bot

async def test_telegram():
    bot = Bot(token='your_bot_token')
    await bot.send_message(chat_id='your_chat_id', text='Test message')

asyncio.run(test_telegram())
```

#### Test Camera Only
```python
import cv2

cap = cv2.VideoCapture('your_rtsp_url')
if cap.isOpened():
    ret, frame = cap.read()
    if ret:
        print("Camera working")
    cap.release()
```

## 📊 Monitoring and Logs

### Check Application Logs
```bash
# View real-time logs
tail -f logs/theftapp_detector.log
```

### Monitor Database
```sql
-- Check recent events
SELECT * FROM suspicious_events ORDER BY created_at DESC LIMIT 10;

-- Check daily counts
SELECT * FROM daily_counts ORDER BY date DESC LIMIT 5;
```

### Monitor Telegram Alerts
```sql
-- Check Telegram alert history
SELECT * FROM telegram_alerts ORDER BY created_at DESC LIMIT 10;
```

## 🚀 Performance Optimization

### Reduce Frame Processing
Edit `cameras.json`:
```json
{
  "settings": {
    "frame_skip": 5,  // Process every 5th frame
    "confidence_threshold": 0.6  // Higher threshold
  }
}
```

### Optimize Database
```sql
-- Add indexes for better performance
CREATE INDEX IF NOT EXISTS idx_suspicious_events_camera_date 
ON suspicious_events(camera_id, created_at);
```

## 🆘 Emergency Procedures

### Reset Database
```sql
-- Clear all data (use with caution)
TRUNCATE TABLE suspicious_events;
TRUNCATE TABLE daily_counts;
TRUNCATE TABLE telegram_alerts;
```

### Restart Application
```bash
# Stop and restart
docker-compose down
docker-compose up --build
```

### Clear Logs
```bash
# Clear log files
rm -f logs/*.log
```

## 📞 Support

If issues persist:

1. **Collect Information:**
   - Application logs (`logs/theftapp_detector.log`)
   - Database connection test results
   - System information (`docker-compose logs`)

2. **Check Configuration:**
   - `config.env` file
   - `cameras.json` file
   - Docker environment

3. **Verify Prerequisites:**
   - CUDA installation
   - Docker installation
   - Network connectivity

4. **Run Diagnostic:**
   ```bash
   python3 test_debug.py
   ```

## 🔄 Recovery Steps

### Complete Reset
```bash
# Stop all containers
docker-compose down

# Remove all data
docker system prune -a

# Rebuild and restart
docker-compose up --build
```

### Database Reset
```bash
# Run database setup
python3 setup_external_db.py
```

### Configuration Reset
```bash
# Backup current config
cp config.env config.env.backup

# Create fresh config
cp config.env.example config.env
# Edit config.env with your settings
```

---

**Note:** Always backup your configuration files before making changes. Test changes in a development environment first. 