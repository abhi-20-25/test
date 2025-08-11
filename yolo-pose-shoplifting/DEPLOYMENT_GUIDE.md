# 🚀 TheftApp Deployment Guide

Complete guide for deploying TheftApp in various environments with step-by-step instructions.

## 📋 Table of Contents

- [Prerequisites](#prerequisites)
- [Quick Deployment](#quick-deployment)
- [Detailed Setup](#detailed-setup)
- [Environment-Specific Guides](#environment-specific-guides)
- [Configuration](#configuration)
- [Monitoring](#monitoring)
- [Troubleshooting](#troubleshooting)

## ✅ Prerequisites

### System Requirements
- **OS**: Linux (Ubuntu 20.04+), Windows 10/11, or macOS
- **Docker**: Docker Engine 20.10+
- **Docker Compose**: Version 2.0+
- **GPU**: NVIDIA GPU with CUDA 11.8+ (recommended)
- **RAM**: 8GB+ (16GB recommended)
- **Storage**: 50GB+ available space

### External Dependencies
- **PostgreSQL Database**: External or local instance
- **Telegram Bot**: Bot token and chat ID
- **RTSP Cameras**: IP cameras with RTSP streams

## 🚀 Quick Deployment

### 1. Clone Repository
```bash
git clone <repository-url>
cd yolo-pose-shoplifting
```

### 2. Configure Environment
```bash
# Copy configuration template
cp config.env.example config.env

# Edit configuration
nano config.env
```

### 3. Configure Cameras
```bash
# Edit camera configuration
nano cameras.json
```

### 4. Deploy System
```bash
# Build and run
docker-compose up --build -d

# View logs
docker-compose logs -f
```

## 🔧 Detailed Setup

### Step 1: Environment Configuration

Create `config.env` with your settings:

```bash
# Database Configuration
DB_HOST=your-database-host
DB_PORT=5432
DB_NAME=your-database-name
DB_USER=your-database-user
DB_PASSWORD=your-database-password

# Telegram Configuration
TELEGRAM_BOT_TOKEN=your-bot-token
TELEGRAM_CHAT_ID=your-chat-id

# System Settings
DAILY_REPORT_TIME=20:00
```

### Step 2: Camera Configuration

Edit `cameras.json` with your RTSP URLs:

```json
{
  "cameras": [
    {
      "id": "camera_1",
      "name": "Main Entrance",
      "location": "Front Door",
      "rtsp_url": "rtsp://username:password@192.168.1.100:554/stream1",
      "enabled": true
    }
  ],
  "settings": {
    "frame_skip": 3,
    "confidence_threshold": 0.55,
    "max_cameras": 10
  }
}
```

### Step 3: Database Setup

#### Option A: External Database
```bash
# Test database connection
docker run --rm -v "$(pwd):/app" theftapp_detector python3 setup_external_db.py
```

#### Option B: Local Database
```bash
# Start local PostgreSQL
docker-compose up postgres -d

# Wait for database to be ready
docker-compose logs postgres
```

### Step 4: Deploy Application
```bash
# Build and start the system
docker-compose up --build -d

# Monitor deployment
docker-compose logs -f theftapp_detector
```

## 🖥️ Environment-Specific Guides

### Linux Deployment

#### Ubuntu/Debian
```bash
# Install Docker
sudo apt update
sudo apt install docker.io docker-compose

# Add user to docker group
sudo usermod -aG docker $USER
newgrp docker

# Deploy TheftApp
docker-compose up --build -d
```

#### CentOS/RHEL
```bash
# Install Docker
sudo yum install -y yum-utils
sudo yum-config-manager --add-repo https://download.docker.com/linux/centos/docker-ce.repo
sudo yum install docker-ce docker-ce-cli containerd.io docker-compose-plugin

# Start Docker service
sudo systemctl start docker
sudo systemctl enable docker

# Deploy TheftApp
docker-compose up --build -d
```

### Windows Deployment

#### Windows 10/11 with Docker Desktop
```powershell
# Install Docker Desktop from Microsoft Store
# or download from https://www.docker.com/products/docker-desktop

# Open PowerShell and navigate to project
cd C:\path\to\yolo-pose-shoplifting

# Deploy system
docker-compose up --build -d
```

#### WSL2 Deployment
```bash
# Install WSL2
wsl --install

# Install Docker in WSL2
sudo apt update
sudo apt install docker.io docker-compose

# Deploy TheftApp
docker-compose up --build -d
```

### macOS Deployment

#### macOS with Docker Desktop
```bash
# Install Docker Desktop
brew install --cask docker

# Start Docker Desktop
open /Applications/Docker.app

# Deploy TheftApp
docker-compose up --build -d
```

## 🐳 Docker Configuration

### Docker Compose Overview

```yaml
version: '3.8'
services:
  theftapp_detector:
    build: .
    container_name: theftapp_detector
    restart: unless-stopped
    volumes:
      - ./logs:/app/logs
      - ./screenshots:/app/screenshots
      - ./models:/app/models
    env_file:
      - config.env
    environment:
      - NVIDIA_VISIBLE_DEVICES=all
      - NVIDIA_DRIVER_CAPABILITIES=compute,utility
    runtime: nvidia
    deploy:
      resources:
        reservations:
          devices:
            - driver: nvidia
              count: all
              capabilities: [gpu]
```

### GPU Configuration

#### NVIDIA Docker Setup
```bash
# Install NVIDIA Docker runtime
distribution=$(. /etc/os-release;echo $ID$VERSION_ID)
curl -s -L https://nvidia.github.io/nvidia-docker/gpgkey | sudo apt-key add -
curl -s -L https://nvidia.github.io/nvidia-docker/$distribution/nvidia-docker.list | sudo tee /etc/apt/sources.list.d/nvidia-docker.list

sudo apt-get update
sudo apt-get install -y nvidia-docker2
sudo systemctl restart docker
```

#### Test GPU Access
```bash
# Test NVIDIA Docker
docker run --rm --gpus all nvidia/cuda:11.8-base-ubuntu20.04 nvidia-smi

# Test TheftApp GPU
docker run --rm --gpus all -v "$(pwd):/app" theftapp_detector python3 -c "
import torch
print('CUDA Available:', torch.cuda.is_available())
print('GPU Count:', torch.cuda.device_count())
if torch.cuda.is_available():
    print('GPU Name:', torch.cuda.get_device_name(0))
"
```

## ⚙️ Configuration

### Camera Configuration Examples

#### Hikvision Cameras
```json
{
  "id": "hikvision_1",
  "name": "Hikvision Camera",
  "rtsp_url": "rtsp://admin:password@192.168.1.100:554/h264Preview_01_main",
  "enabled": true
}
```

#### Dahua Cameras
```json
{
  "id": "dahua_1",
  "name": "Dahua Camera",
  "rtsp_url": "rtsp://admin:password@192.168.1.100:554/cam/realmonitor?channel=1&subtype=0",
  "enabled": true
}
```

#### Generic IP Cameras
```json
{
  "id": "generic_1",
  "name": "Generic IP Camera",
  "rtsp_url": "rtsp://192.168.1.100:554/stream1",
  "enabled": true
}
```

### Performance Tuning

#### High-Performance Settings
```json
{
  "settings": {
    "frame_skip": 2,
    "confidence_threshold": 0.6,
    "max_cameras": 5
  }
}
```

#### Resource-Constrained Settings
```json
{
  "settings": {
    "frame_skip": 5,
    "confidence_threshold": 0.7,
    "max_cameras": 3
  }
}
```

## 📊 Monitoring

### System Health Checks

#### Container Status
```bash
# Check container status
docker-compose ps

# View real-time logs
docker-compose logs -f theftapp_detector

# Monitor resource usage
docker stats theftapp_detector
```

#### Database Monitoring
```sql
-- Check recent events
SELECT * FROM suspicious_events 
ORDER BY created_at DESC 
LIMIT 10;

-- Daily statistics
SELECT 
    camera_id,
    COUNT(*) as events,
    AVG(confidence_score) as avg_confidence
FROM suspicious_events 
WHERE DATE(created_at) = CURRENT_DATE 
GROUP BY camera_id;
```

#### Performance Monitoring
```bash
# GPU usage
nvidia-smi

# System resources
htop

# Docker resource usage
docker stats
```

### Log Analysis

#### Application Logs
```bash
# View application logs
docker-compose logs theftapp_detector

# Follow logs in real-time
docker-compose logs -f theftapp_detector

# Search for errors
docker-compose logs theftapp_detector | grep ERROR
```

#### Log File Analysis
```bash
# Check log file size
ls -lh logs/

# Search for specific events
grep "THEFT DETECTED" logs/theftapp_detector.log

# Count daily events
grep "$(date +%Y-%m-%d)" logs/theftapp_detector.log | wc -l
```

## 🔧 Troubleshooting

### Common Issues

#### 1. Docker Build Failures
```bash
# Clean Docker cache
docker system prune -a

# Rebuild without cache
docker-compose build --no-cache

# Check Docker daemon
sudo systemctl status docker
```

#### 2. GPU Issues
```bash
# Check NVIDIA drivers
nvidia-smi

# Test CUDA in container
docker run --rm --gpus all nvidia/cuda:11.8-base-ubuntu20.04 nvidia-smi

# Verify Docker GPU runtime
docker run --rm --gpus all theftapp_detector python3 -c "
import torch
print('CUDA:', torch.cuda.is_available())
"
```

#### 3. Database Connection Issues
```bash
# Test database connectivity
docker run --rm -v "$(pwd):/app" theftapp_detector python3 -c "
import psycopg2
import os
try:
    conn = psycopg2.connect(
        host=os.getenv('DB_HOST'),
        database=os.getenv('DB_NAME'),
        user=os.getenv('DB_USER'),
        password=os.getenv('DB_PASSWORD')
    )
    print('Database connection successful')
    conn.close()
except Exception as e:
    print('Database connection failed:', e)
"
```

#### 4. Camera Connection Issues
```bash
# Test RTSP connectivity
docker run --rm -v "$(pwd):/app" theftapp_detector python3 -c "
import cv2
cap = cv2.VideoCapture('your-rtsp-url')
print('Connected:', cap.isOpened())
if cap.isOpened():
    ret, frame = cap.read()
    print('Can read frames:', ret)
cap.release()
"
```

#### 5. Telegram Alert Issues
```bash
# Test Telegram configuration
docker run --rm -v "$(pwd):/app" theftapp_detector python3 -c "
import os
print('Bot Token:', 'SET' if os.getenv('TELEGRAM_BOT_TOKEN') else 'NOT SET')
print('Chat ID:', 'SET' if os.getenv('TELEGRAM_CHAT_ID') else 'NOT SET')
"
```

### Performance Optimization

#### Memory Issues
```bash
# Check memory usage
docker stats theftapp_detector

# Increase Docker memory limit
# Edit Docker Desktop settings or /etc/docker/daemon.json
{
  "default-shm-size": "2G"
}
```

#### CPU Optimization
```json
{
  "settings": {
    "frame_skip": 5,
    "max_cameras": 3
  }
}
```

#### GPU Optimization
```bash
# Monitor GPU usage
watch -n 1 nvidia-smi

# Limit GPU memory
export CUDA_VISIBLE_DEVICES=0
export CUDA_MEM_FRACTION=0.8
```

## 🔄 Maintenance

### Regular Maintenance Tasks

#### Daily
- Check system logs for errors
- Verify camera connectivity
- Monitor Telegram alerts

#### Weekly
- Review performance metrics
- Clean up old screenshots
- Update system if needed

#### Monthly
- Database backup
- Log rotation
- Performance review

### Backup Procedures

#### Database Backup
```bash
# Create database backup
docker run --rm -v "$(pwd):/backup" postgres:13 pg_dump \
  -h $DB_HOST -U $DB_USER -d $DB_NAME > backup/theftapp_backup.sql
```

#### Configuration Backup
```bash
# Backup configuration files
tar -czf config_backup_$(date +%Y%m%d).tar.gz \
  config.env cameras.json docker-compose.yml
```

## 📞 Support

### Getting Help
1. Check the troubleshooting guide
2. Review system logs
3. Test individual components
4. Contact support with error details

### Useful Commands
```bash
# System status
docker-compose ps

# View logs
docker-compose logs -f

# Restart system
docker-compose restart

# Update system
git pull
docker-compose up --build -d
```

---

**TheftApp Deployment Guide** - Complete deployment instructions for all environments 🚀 