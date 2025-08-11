# 🚨 TheftApp - AI-Powered Theft Detection System

A real-time theft detection system using YOLO pose estimation and XGBoost classification with Telegram alerts and PostgreSQL database integration.

## 📋 Table of Contents

- [System Overview](#system-overview)
- [Architecture](#architecture)
- [Features](#features)
- [Quick Start](#quick-start)
- [Configuration](#configuration)
- [Deployment](#deployment)
- [Monitoring](#monitoring)
- [Troubleshooting](#troubleshooting)

## 🎯 System Overview

TheftApp is an intelligent surveillance system that:
- **Detects suspicious activities** using YOLO pose estimation
- **Classifies behavior** using XGBoost machine learning
- **Sends real-time alerts** via Telegram with screenshots
- **Stores events** in PostgreSQL database
- **Supports multiple RTSP cameras** simultaneously
- **Runs on GPU/CPU** with CUDA acceleration

## 🏗️ Architecture

```mermaid
graph TB
    subgraph "Input Sources"
        A[RTSP Cameras] --> B[Video Processing]
        C[Video Files] --> B
        D[Live Camera] --> B
    end
    
    subgraph "AI Processing Pipeline"
        B --> E[YOLO Pose Detection]
        E --> F[Keypoint Extraction]
        F --> G[XGBoost Classification]
        G --> H{Theft Detected?}
    end
    
    subgraph "Alert System"
        H -->|Yes| I[Save Screenshot]
        I --> J[Database Storage]
        J --> K[Telegram Alert]
        K --> L[Daily Reports]
    end
    
    subgraph "Storage & Monitoring"
        M[(PostgreSQL Database)]
        N[Telegram Bot]
        O[Log Files]
        
        J --> M
        K --> N
        I --> O
    end
    
    subgraph "Hardware"
        P[GPU/CUDA]
        Q[CPU Fallback]
        
        E --> P
        E --> Q
    end
```

## 🔄 System Workflow

```mermaid
sequenceDiagram
    participant Camera as RTSP Camera
    participant YOLO as YOLO Model
    participant XGB as XGBoost Classifier
    participant DB as Database
    participant TG as Telegram Bot
    participant User as Security Team
    
    Camera->>YOLO: Video Stream
    YOLO->>YOLO: Detect Human Poses
    YOLO->>XGB: Extract Keypoints
    XGB->>XGB: Classify Behavior
    
    alt Theft Detected
        XGB->>DB: Save Event
        XGB->>TG: Send Screenshot
        TG->>User: Alert Message
        DB->>User: Daily Report
    else Normal Behavior
        XGB->>YOLO: Continue Monitoring
    end
```

## ✨ Features

### 🎯 Core Features
- **Real-time Detection**: Processes video streams at 30+ FPS
- **Multi-Camera Support**: Handle multiple RTSP cameras simultaneously
- **AI-Powered**: YOLO pose estimation + XGBoost classification
- **Screenshot Alerts**: Automatic screenshots with Telegram notifications
- **Duplicate Prevention**: Prevents multiple alerts for same person
- **Database Storage**: PostgreSQL for event tracking and analytics

### 🔧 Technical Features
- **GPU Acceleration**: CUDA support for faster processing
- **Headless Operation**: Runs without display (server-ready)
- **Docker Containerized**: Easy deployment and scaling
- **Configurable**: JSON-based camera and settings configuration
- **Robust Logging**: Comprehensive error tracking and monitoring

### 📊 Analytics & Reporting
- **Daily Reports**: Automated Telegram reports at 8 PM
- **Event Tracking**: Complete audit trail of all detections
- **Performance Metrics**: Frame processing and detection statistics
- **Database Analytics**: Query capabilities for historical data

## 🚀 Quick Start

### Prerequisites
- Docker and Docker Compose
- PostgreSQL database (external or local)
- Telegram bot token and chat ID
- RTSP camera URLs

### 1. Clone and Setup
```bash
git clone <repository-url>
cd yolo-pose-shoplifting
```

### 2. Configure Environment
```bash
# Copy and edit configuration
cp config.env.example config.env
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
docker-compose up --build
```

## ⚙️ Configuration

### Environment Variables (`config.env`)
```bash
# Database Configuration
DB_HOST=your-db-host
DB_NAME=your-db-name
DB_USER=your-db-user
DB_PASSWORD=your-db-password

# Telegram Configuration
TELEGRAM_BOT_TOKEN=your-bot-token
TELEGRAM_CHAT_ID=your-chat-id

# System Settings
DAILY_REPORT_TIME=20:00
```

### Camera Configuration (`cameras.json`)
```json
{
  "cameras": [
    {
      "id": "camera_1",
      "name": "Main Entrance",
      "location": "Front Door",
      "rtsp_url": "rtsp://user:pass@192.168.1.100:554/stream1",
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

## 🐳 Deployment

### Docker Deployment
```bash
# Build and run
docker-compose up --build -d

# View logs
docker-compose logs -f

# Stop system
docker-compose down
```

### Production Deployment
```bash
# With GPU support
docker-compose -f docker-compose.yml up --build -d

# Monitor performance
docker stats
```

## 📈 Monitoring

### System Health Checks
```bash
# Check container status
docker-compose ps

# View real-time logs
docker-compose logs -f theftapp_detector

# Monitor resource usage
docker stats theftapp_detector
```

### Database Monitoring
```sql
-- Check recent events
SELECT * FROM suspicious_events ORDER BY created_at DESC LIMIT 10;

-- Daily statistics
SELECT camera_id, COUNT(*) as events 
FROM suspicious_events 
WHERE DATE(created_at) = CURRENT_DATE 
GROUP BY camera_id;
```

### Telegram Monitoring
- Check bot status: Send `/start` to your bot
- Verify chat ID: Add bot to group and check chat ID
- Test alerts: Trigger test detection

## 🔧 Troubleshooting

### Common Issues

#### 1. Camera Connection Issues
```bash
# Test RTSP connectivity
docker run --rm -v "$(pwd):/app" theftapp_detector python3 -c "
import cv2
cap = cv2.VideoCapture('your-rtsp-url')
print('Connected:', cap.isOpened())
cap.release()
"
```

#### 2. Database Connection Issues
```bash
# Test database connection
docker run --rm -v "$(pwd):/app" theftapp_detector python3 setup_external_db.py
```

#### 3. Telegram Alert Issues
```bash
# Check bot configuration
docker run --rm -v "$(pwd):/app" theftapp_detector python3 -c "
import os
print('Bot Token:', 'SET' if os.getenv('TELEGRAM_BOT_TOKEN') else 'NOT SET')
print('Chat ID:', 'SET' if os.getenv('TELEGRAM_CHAT_ID') else 'NOT SET')
"
```

### Performance Optimization

#### GPU Usage
```bash
# Check CUDA availability
docker run --rm --gpus all theftapp_detector python3 -c "
import torch
print('CUDA Available:', torch.cuda.is_available())
print('GPU Count:', torch.cuda.device_count())
"
```

#### Memory Optimization
```json
{
  "settings": {
    "frame_skip": 5,        // Process every 5th frame
    "confidence_threshold": 0.6,  // Higher threshold
    "max_cameras": 5        // Limit camera count
  }
}
```

## 📁 File Structure

```
yolo-pose-shoplifting/
├── main_docker.py          # Main application
├── cameras.json            # Camera configuration
├── config.env              # Environment variables
├── docker-compose.yml      # Docker orchestration
├── Dockerfile              # Container definition
├── requirements_docker.txt  # Python dependencies
├── init.sql               # Database schema
├── setup_external_db.py   # Database setup script
├── TROUBLESHOOTING.md     # Troubleshooting guide
├── DEPLOYMENT_GUIDE.md    # Deployment instructions
├── architecture.md        # Sales team documentation
├── README.md             # This file
├── models/               # AI models directory
├── logs/                 # Application logs
├── screenshots/          # Detection screenshots
└── recordings/           # Video files (optional)
```

## 🤝 Support

### Documentation
- [Architecture Guide](architecture.md) - Technical overview for sales team
- [Deployment Guide](DEPLOYMENT_GUIDE.md) - Detailed deployment instructions
- [Troubleshooting Guide](TROUBLESHOOTING.md) - Common issues and solutions

### Getting Help
1. Check the troubleshooting guide first
2. Review system logs: `docker-compose logs theftapp_detector`
3. Test individual components using provided scripts
4. Verify configuration files are properly formatted

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

---

**TheftApp** - Intelligent surveillance for modern security needs 🚨 