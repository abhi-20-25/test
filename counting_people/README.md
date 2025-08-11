# People Counter System (people_counter_docker)

A real-time multi-camera people counting system using YOLO object detection, OpenCV, PostgreSQL database, and Telegram reporting. Supports multiple RTSP streams and video files simultaneously with automated reporting and analytics.

## 📊 System Architecture

### High-Level Flow Diagram
```mermaid
graph TB
    subgraph "📹 Input Sources"
        A1[RTSP Camera 1]
        A2[RTSP Camera 2]
        A3[Video File]
    end
    
    subgraph "⚙️ Processing Layer"
        B1[People Counter 1]
        B2[People Counter 2]
        B3[People Counter 3]
        B4[YOLO Model]
        B5[Object Detection]
        B6[Tracking Algorithm]
    end
    
    subgraph "💾 Data Storage"
        C1[PostgreSQL Database]
        C2[People Counts Table]
        C3[Hourly Summaries]
    end
    
    subgraph "📊 Reporting System"
        D1[Telegram Bot]
        D2[Hourly Reports]
        D3[Rush Hour Reports]
        D4[Charts & Analytics]
    end
    
    A1 --> B1
    A2 --> B2
    A3 --> B3
    
    B1 --> B4
    B2 --> B4
    B3 --> B4
    
    B4 --> B5
    B5 --> B6
    
    B1 --> C1
    B2 --> C1
    B3 --> C1
    
    C1 --> C2
    C2 --> C3
    
    C3 --> D1
    D1 --> D2
    D1 --> D3
    D3 --> D4
    
    style A1 fill:#4fc3f7,stroke:#0277bd,stroke-width:2px,color:#fff
    style A2 fill:#4fc3f7,stroke:#0277bd,stroke-width:2px,color:#fff
    style A3 fill:#4fc3f7,stroke:#0277bd,stroke-width:2px,color:#fff
    style B1 fill:#81c784,stroke:#2e7d32,stroke-width:2px,color:#fff
    style B2 fill:#81c784,stroke:#2e7d32,stroke-width:2px,color:#fff
    style B3 fill:#81c784,stroke:#2e7d32,stroke-width:2px,color:#fff
    style B4 fill:#ffb74d,stroke:#f57c00,stroke-width:2px,color:#fff
    style B5 fill:#ffb74d,stroke:#f57c00,stroke-width:2px,color:#fff
    style B6 fill:#ffb74d,stroke:#f57c00,stroke-width:2px,color:#fff
    style C1 fill:#ba68c8,stroke:#7b1fa2,stroke-width:2px,color:#fff
    style C2 fill:#ba68c8,stroke:#7b1fa2,stroke-width:2px,color:#fff
    style C3 fill:#ba68c8,stroke:#7b1fa2,stroke-width:2px,color:#fff
    style D1 fill:#4db6ac,stroke:#00695c,stroke-width:2px,color:#fff
    style D2 fill:#4db6ac,stroke:#00695c,stroke-width:2px,color:#fff
    style D3 fill:#4db6ac,stroke:#00695c,stroke-width:2px,color:#fff
    style D4 fill:#4db6ac,stroke:#00695c,stroke-width:2px,color:#fff
```

### Detailed Data Flow
```mermaid
sequenceDiagram
    participant RTSP as 📹 RTSP Camera
    participant Video as 🎬 Video File
    participant Counter as ⚙️ People Counter
    participant YOLO as 🤖 YOLO Model
    participant DB as 💾 PostgreSQL
    participant Telegram as 📱 Telegram Bot
    participant Scheduler as ⏰ Report Scheduler
    
    Note over RTSP,Video: 🎯 Input Sources
    RTSP->>Counter: Stream Video Feed
    Video->>Counter: Load Video File
    
    Note over Counter,YOLO: 🔄 Processing
    Counter->>YOLO: Frame Analysis
    YOLO->>Counter: Person Detection
    Counter->>Counter: Track Movement
    Counter->>Counter: Count Entry/Exit
    
    Note over Counter,DB: 💾 Data Storage
    Counter->>DB: Store Count Data
    DB->>DB: Update Hourly Summary
    
    Note over Scheduler,Telegram: 📊 Reporting
    Scheduler->>DB: Request Hourly Data
    DB->>Scheduler: Return Summary
    Scheduler->>Telegram: Send Hourly Report
    
    Note over Scheduler,Telegram: 🌅 Rush Hour Report (8 PM)
    Scheduler->>DB: Request Daily Data
    DB->>Scheduler: Return Daily Summary
    Scheduler->>Telegram: Generate Charts
    Scheduler->>Telegram: Send Rush Hour Report
```

### Multi-Threading Architecture
```mermaid
graph LR
    subgraph "🎯 Main Thread"
        A[Main Application]
        B[Signal Handler]
        C[Report Scheduler]
    end
    
    subgraph "📹 Camera Threads"
        D[RTSP Camera 1 Thread]
        E[RTSP Camera 2 Thread]
        F[Video File Thread]
    end
    
    subgraph "🔧 Shared Resources"
        G[Database Manager]
        H[Telegram Reporter]
        I[YOLO Model]
    end
    
    A --> B
    A --> C
    A --> D
    A --> E
    A --> F
    
    D --> G
    E --> G
    F --> G
    
    D --> H
    E --> H
    F --> H
    
    D --> I
    E --> I
    F --> I
    
    C --> G
    C --> H
    
    style A fill:#ff5722,stroke:#d84315,stroke-width:2px,color:#fff
    style B fill:#ff5722,stroke:#d84315,stroke-width:2px,color:#fff
    style C fill:#ff5722,stroke:#d84315,stroke-width:2px,color:#fff
    style D fill:#2196f3,stroke:#1565c0,stroke-width:2px,color:#fff
    style E fill:#2196f3,stroke:#1565c0,stroke-width:2px,color:#fff
    style F fill:#2196f3,stroke:#1565c0,stroke-width:2px,color:#fff
    style G fill:#9c27b0,stroke:#6a1b9a,stroke-width:2px,color:#fff
    style H fill:#4caf50,stroke:#2e7d32,stroke-width:2px,color:#fff
    style I fill:#ff9800,stroke:#e65100,stroke-width:2px,color:#fff
```

### Deployment Architecture
```mermaid
graph TB
    subgraph "🐳 Docker Environment"
        A[Docker Compose]
        B[PostgreSQL Container]
        C[People Counter Container]
    end
    
    subgraph "🌐 External Services"
        D[RTSP Cameras]
        E[Telegram API]
        F[Video Files]
    end
    
    subgraph "💻 Local Environment"
        G[Python Environment]
        H[Local PostgreSQL]
        I[Direct File Access]
    end
    
    A --> B
    A --> C
    C --> D
    C --> E
    C --> F
    
    G --> H
    G --> I
    G --> D
    G --> E
    
    style A fill:#00bcd4,stroke:#00838f,stroke-width:2px,color:#fff
    style B fill:#3f51b5,stroke:#283593,stroke-width:2px,color:#fff
    style C fill:#ff9800,stroke:#e65100,stroke-width:2px,color:#fff
    style D fill:#4caf50,stroke:#2e7d32,stroke-width:2px,color:#fff
    style E fill:#e91e63,stroke:#c2185b,stroke-width:2px,color:#fff
    style F fill:#9c27b0,stroke:#6a1b9a,stroke-width:2px,color:#fff
    style G fill:#607d8b,stroke:#37474f,stroke-width:2px,color:#fff
    style H fill:#795548,stroke:#4e342e,stroke-width:2px,color:#fff
    style I fill:#ff5722,stroke:#d84315,stroke-width:2px,color:#fff
```

### Component Interaction Flow
```mermaid
flowchart TD
    A[🚀 Start Application] --> B{🔍 Environment Check}
    B -->|🐳 Docker| C[Start PostgreSQL Container]
    B -->|💻 Local| D[Connect to Local DB]
    
    C --> E[💾 Initialize Database]
    D --> E
    
    E --> F[🤖 Load YOLO Model]
    F --> G[📱 Setup Telegram Bot]
    G --> H[⏰ Start Report Scheduler]
    
    H --> I[📹 Process RTSP URLs]
    H --> J[🎬 Process Video Files]
    
    I --> K[🔄 Create Camera Threads]
    J --> L[🔄 Create Video Threads]
    
    K --> M[👥 Start People Counting]
    L --> M
    
    M --> N{👤 Person Detected?}
    N -->|✅ Yes| O[📊 Track Movement]
    N -->|❌ No| P[👀 Continue Monitoring]
    
    O --> Q[🔢 Count Entry/Exit]
    Q --> R[💾 Store in Database]
    R --> S[📊 Send Hourly Report]
    
    P --> T{⏰ Time for Rush Hour Report?}
    T -->|✅ Yes| U[📈 Generate Daily Report]
    T -->|❌ No| M
    
    U --> V[📱 Send Rush Hour Report]
    V --> M
    
    S --> M
    
    style A fill:#4caf50,stroke:#2e7d32,stroke-width:3px,color:#fff
    style B fill:#ff9800,stroke:#e65100,stroke-width:2px,color:#fff
    style C fill:#2196f3,stroke:#1565c0,stroke-width:2px,color:#fff
    style D fill:#2196f3,stroke:#1565c0,stroke-width:2px,color:#fff
    style E fill:#9c27b0,stroke:#6a1b9a,stroke-width:2px,color:#fff
    style F fill:#ff5722,stroke:#d84315,stroke-width:2px,color:#fff
    style G fill:#00bcd4,stroke:#00838f,stroke-width:2px,color:#fff
    style H fill:#795548,stroke:#4e342e,stroke-width:2px,color:#fff
    style I fill:#607d8b,stroke:#37474f,stroke-width:2px,color:#fff
    style J fill:#607d8b,stroke:#37474f,stroke-width:2px,color:#fff
    style K fill:#e91e63,stroke:#c2185b,stroke-width:2px,color:#fff
    style L fill:#e91e63,stroke:#c2185b,stroke-width:2px,color:#fff
    style M fill:#3f51b5,stroke:#283593,stroke-width:2px,color:#fff
    style N fill:#ff9800,stroke:#e65100,stroke-width:2px,color:#fff
    style O fill:#4caf50,stroke:#2e7d32,stroke-width:2px,color:#fff
    style P fill:#9e9e9e,stroke:#616161,stroke-width:2px,color:#fff
    style Q fill:#ff5722,stroke:#d84315,stroke-width:2px,color:#fff
    style R fill:#9c27b0,stroke:#6a1b9a,stroke-width:2px,color:#fff
    style S fill:#00bcd4,stroke:#00838f,stroke-width:2px,color:#fff
    style T fill:#ff9800,stroke:#e65100,stroke-width:2px,color:#fff
    style U fill:#e91e63,stroke:#c2185b,stroke-width:2px,color:#fff
    style V fill:#00bcd4,stroke:#00838f,stroke-width:2px,color:#fff
```

## 🚀 Quick Start

### Prerequisites
- Python 3.8+ or Docker & Docker Compose
- PostgreSQL database (included in Docker setup)
- Telegram bot token and chat ID
- YOLO model file (automatically downloaded)

### 1. Clone and Setup
```bash
git clone <repository-url>
cd people_counter_docker
```

### 2. Environment Configuration
```bash
# Copy environment template
cp env_example.txt .env

# Edit .env with your actual values
nano .env
```

### 3. Run with Docker (Recommended)
```bash
# Start PostgreSQL database
docker-compose up -d postgres

# Start the application
docker-compose up -d people-counter
```

### 4. Run Locally (Alternative)
```bash
# Install dependencies
pip install -r requirements.txt

# Run the application
python main.py
```

## 📋 Current Configuration

### Application Details
- **Project Name**: People Counter System
- **Folder Name**: `people_counter_docker`
- **Version**: 1.0.0
- **Language**: Python 3.8+
- **Framework**: OpenCV + YOLO + PostgreSQL

### Current Environment Variables
```env
# RTSP Camera URLs (comma-separated)
RTSP_URLS=rtsp://user:pass@192.168.1.100:554/stream,rtsp://user:pass@192.168.1.101:554/stream

# Video Files (comma-separated paths)
VIDEO_FILES=we.mp4

# Database Configuration
DB_HOST=127.0.0.1
DB_PORT=5432
DB_NAME=people_counter
DB_USER=postgres
DB_PASSWORD=yourpassword

# Telegram Bot Configuration
TELEGRAM_BOT_TOKEN=your_bot_token_here
TELEGRAM_CHAT_ID=your_chat_id_here

# Rush Hour Report Time (24-hour format, default: 20 for 8 PM)
REPORT_HOUR=20
```

### Current Sources
- **RTSP Cameras**: 2 (placeholder URLs)
- **Video Files**: 1 (we.mp4)
- **Total Sources**: 3

## 🔧 Configuration Guide

### 1. RTSP Camera Setup
Replace the placeholder URLs in `.env` with your actual camera URLs:

```env
# Single camera
RTSP_URLS=rtsp://admin:password@192.168.1.10:554/h264

# Multiple cameras
RTSP_URLS=rtsp://admin:password@192.168.1.10:554/h264,rtsp://admin:password@192.168.1.11:554/h264,rtsp://admin:password@192.168.1.12:554/h264
```

### 2. Video File Setup
Add video files for processing:

```env
# Single video
VIDEO_FILES=we.mp4

# Multiple videos
VIDEO_FILES=we.mp4,another_video.mp4,test_video.mp4
```

### 3. Database Configuration
For local PostgreSQL:
```env
DB_HOST=127.0.0.1
DB_PORT=5432
DB_NAME=people_counter
DB_USER=postgres
DB_PASSWORD=your_actual_password
```

For Docker PostgreSQL:
```env
DB_HOST=postgres
DB_PORT=5432
DB_NAME=people_counter
DB_USER=postgres
DB_PASSWORD=yourpassword
```

### 4. Telegram Bot Setup
1. Create a bot with @BotFather on Telegram
2. Get your bot token
3. Get your chat ID (use @userinfobot)
4. Update `.env`:
```env
TELEGRAM_BOT_TOKEN=1234567890:ABCdefGHIjklMNOpqrsTUVwxyz
TELEGRAM_CHAT_ID=123456789
```

## 🏗️ Project Structure

```
people_counter_docker/
├── 📁 __pycache__/           # Python cache files
├── 📁 yolo12n.pt/            # YOLO model directory
├── 📄 main.py                # Main application entry point
├── 📄 people_counter.py      # YOLO detection & counting logic
├── 📄 database.py            # PostgreSQL database operations
├── 📄 telegram_utils.py      # Telegram reporting & chart generation
├── 📄 test_system.py         # System verification script
├── 📄 requirements.txt       # Python dependencies
├── 📄 Dockerfile             # Container definition
├── 📄 docker-compose.yml     # Multi-container setup
├── 📄 env_example.txt        # Environment template
├── 📄 .env                   # Environment configuration (create from template)
├── 📄 README.md              # This documentation
├── 📄 25-july-2025.pt        # YOLO model file (5.3MB)
└── 📄 we.mp4                 # Sample video file (5.9MB)
```

## 🎯 Features

### Core Functionality
- ✅ **Multi-camera support**: Monitor unlimited RTSP streams
- ✅ **Video file processing**: Process local video files
- ✅ **Real-time counting**: Track entry/exit counts using YOLO
- ✅ **Multi-threaded**: Each source runs independently
- ✅ **Automatic reconnection**: Handles connection failures
- ✅ **Database storage**: PostgreSQL for data persistence

### Reporting & Analytics
- ✅ **Hourly reports**: Automatic reports for each source
- ✅ **Daily rush hour analysis**: Comprehensive 8 PM reports
- ✅ **Telegram integration**: Real-time notifications
- ✅ **Charts & graphs**: Visual data representation
- ✅ **Source-wise tracking**: Individual camera statistics

### Technical Features
- ✅ **Docker support**: Easy deployment with containers
- ✅ **Environment configuration**: Flexible setup via .env
- ✅ **Error handling**: Robust error recovery
- ✅ **Performance optimized**: Efficient YOLO inference
- ✅ **Scalable architecture**: Add sources without restart

## 📊 Database Schema

```sql
CREATE TABLE people_counts (
    id SERIAL PRIMARY KEY,
    camera_id TEXT NOT NULL,
    timestamp TIMESTAMP NOT NULL,
    in_count INTEGER NOT NULL,
    out_count INTEGER NOT NULL
);
```

### Sample Data
```sql
INSERT INTO people_counts (camera_id, timestamp, in_count, out_count) VALUES
('rtsp_camera_1', '2025-07-26 14:30:00', 5, 3),
('video_file_1', '2025-07-26 14:30:00', 2, 1),
('rtsp_camera_2', '2025-07-26 14:30:00', 8, 4);
```

## 🔍 Monitoring & Logs

### Docker Logs
```bash
# Application logs
docker-compose logs people-counter

# Database logs
docker-compose logs postgres

# Real-time logs
docker-compose logs -f people-counter

# All services
docker-compose logs
```

### System Status
```bash
# Test system components
python test_system.py

# Check running containers
docker ps

# Check database connection
docker exec -it people_counter_docker-postgres-1 psql -U postgres -d people_counter
```

## 🛠️ Troubleshooting

### Common Issues & Solutions

#### 1. Database Connection Failed
**Error**: `FATAL: password authentication failed for user "postgres"`

**Solutions**:
```bash
# For Docker setup
docker-compose up -d postgres
# Wait 30 seconds for database to initialize

# For local setup
sudo -u postgres psql
CREATE USER postgres WITH PASSWORD 'yourpassword';
GRANT ALL PRIVILEGES ON DATABASE people_counter TO postgres;
```

#### 2. YOLO Model Issues
**Error**: `PermissionError: [Errno 13] Permission denied: 'yolo12n.pt'`

**Solution**:
```bash
# Remove corrupted model
rm -rf yolo12n.pt

# Download fresh model
python -c "from ultralytics import YOLO; model = YOLO('yolo12n')"
```

#### 3. RTSP Connection Timeout
**Error**: `Stream timeout triggered after 30088ms`

**Solutions**:
- Verify RTSP URL format
- Check network connectivity
- Ensure camera credentials are correct
- Test with VLC player first

#### 4. Telegram Bot Issues
**Error**: `404 Client Error: Not Found for url: https://api.telegram.org/bot`

**Solutions**:
- Verify bot token is correct
- Ensure bot is not blocked
- Check chat ID format
- Test with curl:
```bash
curl "https://api.telegram.org/bot<YOUR_BOT_TOKEN>/getMe"
```

### Performance Optimization

#### For Multiple Cameras
```env
# Optimize for 5+ cameras
REPORT_HOUR=20
# Consider increasing database connections
```

#### For High Traffic
```python
# In people_counter.py, adjust:
CONFIDENCE_THRESHOLD = 0.5  # Lower for more detections
TRACKING_HISTORY = 30       # Reduce for memory efficiency
```

## 🚀 Deployment Options

### 1. Docker Deployment (Recommended)
```bash
# Full stack deployment
docker-compose up -d

# Database only
docker-compose up -d postgres

# Application only (with existing database)
docker-compose up -d people-counter
```

### 2. Local Development
```bash
# Install dependencies
pip install -r requirements.txt

# Setup database manually
createdb people_counter

# Run application
python main.py
```

### 3. Production Deployment
```bash
# Build production image
docker build -t people-counter:latest .

# Run with custom environment
docker run -d \
  --name people-counter \
  --env-file .env \
  -v $(pwd)/videos:/app/videos \
  people-counter:latest
```

## 📈 Usage Examples

### Basic Setup
```bash
# 1. Configure environment
cp env_example.txt .env
# Edit .env with your camera URLs

# 2. Start system
docker-compose up -d

# 3. Monitor logs
docker-compose logs -f people-counter
```

### Adding New Cameras
```bash
# 1. Edit .env file
echo "RTSP_URLS=rtsp://admin:pass@192.168.1.10:554/stream,rtsp://admin:pass@192.168.1.11:554/stream" >> .env

# 2. Restart application
docker-compose restart people-counter
```

### Custom Reports
```python
# Modify telegram_utils.py for custom report formats
# Add new report types in rush_hour_scheduler()
```

## 🔧 Development

### Adding Features
1. **New source types**: Modify `people_counter.py`
2. **Additional reports**: Extend `telegram_utils.py`
3. **Database queries**: Add methods to `database.py`
4. **UI improvements**: Create web interface

### Testing
```bash
# Test all components
python test_system.py

# Test database
python -c "from database import DatabaseManager; db = DatabaseManager()"

# Test Telegram
python -c "from telegram_utils import TelegramReporter; tg = TelegramReporter()"
```

## 📝 Changelog

### Version 1.0.0 (Current)
- ✅ Multi-camera RTSP support
- ✅ Video file processing
- ✅ PostgreSQL database integration
- ✅ Telegram reporting system
- ✅ Docker containerization
- ✅ Real-time people counting
- ✅ Hourly and daily reports
- ✅ Automatic reconnection
- ✅ Multi-threading support

## 📄 License

This project is based on the original people counting logic and is provided as-is for educational and commercial use.

## 🤝 Support

For issues and questions:
1. Check the troubleshooting section above
2. Review the logs: `docker-compose logs people-counter`
3. Test system components: `python test_system.py`
4. Verify environment configuration

---

**Project**: People Counter System  
**Folder**: `people_counter_docker`  
**Status**: ✅ Production Ready  
**Last Updated**: July 26, 2025 