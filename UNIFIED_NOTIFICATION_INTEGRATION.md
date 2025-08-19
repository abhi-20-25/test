# 🚀 Unified Notification System Integration

## 📋 Overview

The **Unified Notification System** is now fully integrated across all your detection applications. This system provides:

- ✅ **Telegram notifications** with photos
- ✅ **PostgreSQL database storage** for all detections
- ✅ **Real-time frontend updates** via WebSocket
- ✅ **Automatic synchronization** between all components
- ✅ **Retry mechanisms** for reliability
- ✅ **Queue-based processing** for performance

## 🏗️ Architecture

```
┌─────────────────┐    ┌──────────────────────┐    ┌─────────────────┐
│  Detection Apps │ ── │ Unified Notification │ ── │    Telegram     │
│                 │    │      Service         │    │                 │
│ • Fire          │    │                      │    └─────────────────┘
│ • Fall          │    │ ┌──────────────────┐ │    
│ • QPOS          │    │ │   Queue Worker   │ │    ┌─────────────────┐
│ • Heatmap       │ ── │ │    Thread        │ │ ── │   PostgreSQL    │
│ • Shoplifting   │    │ └──────────────────┘ │    │    Database     │
│ • People Count  │    │                      │    └─────────────────┘
└─────────────────┘    │ ┌──────────────────┐ │    
                       │ │  WebSocket/HTTP  │ │    ┌─────────────────┐
                       │ │   Frontend API   │ │ ── │  Frontend UI    │
                       └─────────────────────┘    │  (Real-time)    │
                                                  └─────────────────┘
```

## 🔧 Quick Setup

1. **Install Dependencies**:
   ```bash
   python3 setup_unified_notifications.py
   ```

2. **Start Frontend**:
   ```bash
   cd frontend
   python3 start_frontend.py
   ```

3. **Run Detection Apps**:
   ```bash
   python3 run_all_apps.py
   ```

4. **View Frontend**: Open http://localhost:5000

## 📱 What You'll See

### Real-time Notifications
When any detection app finds something:

1. **🔥 Fire Detection**: Instant alerts with fire location and confidence
2. **🚨 Fall Detection**: Emergency notifications for person falls
3. **💳 QPOS Events**: Display status alerts (ON/OFF)
4. **🗺️ Heatmap**: Daily people density reports
5. **🛒 Shoplifting**: Theft detection alerts
6. **👥 People Counting**: Entry/exit statistics

### Frontend Features
- **📊 Real-time Dashboard**: Live updates as detections happen
- **📸 Photo Gallery**: All detection images organized by app
- **📈 Statistics**: Detection counts, confidence scores, trends
- **🔍 Search**: Find specific detections by date, camera, or type
- **📱 Responsive**: Works on desktop, tablet, and mobile

### Telegram Integration
- **📱 Instant Messages**: Immediate alerts in your Telegram chat
- **🖼️ Photos**: High-quality detection screenshots
- **📍 Location Info**: Camera/stream identification
- **⏰ Timestamps**: Precise detection timing
- **🎯 Confidence Scores**: AI model confidence levels

### Database Storage
- **🗄️ Centralized**: All apps store in the same database
- **🔍 Searchable**: Query by app, camera, date, confidence
- **📊 Analytics**: Historical trends and patterns
- **💾 Persistent**: Data survives app restarts
- **🔄 Synchronized**: Real-time updates to frontend

## 🎛️ Configuration

### Environment Variables (.env)
```bash
# Database
DB_TYPE=postgresql
DB_HOST=13.203.174.188
DB_PORT=5432
DB_NAME=diy_common_db
DB_USER=postgres
DB_PASSWORD=Tneural01

# Telegram
TELEGRAM_BOT_TOKEN=your_bot_token
TELEGRAM_CHAT_ID=your_chat_id

# Frontend
FRONTEND_WS_URL=http://localhost:5000
```

### App-Specific Settings
Each detection app maintains its own configuration but now uses the unified service for notifications.

## 🚨 Updated Detection Apps

### 1. Fire Detection (`yolo11_seg_fire_alert_msg/`)
- **✅ Updated**: `yolo11seg-track-with-db.py`
- **🔥 Trigger**: Fire detected in video stream
- **📊 Data**: Confidence score, stream name, detection area

### 2. Fall Detection (`person_fall_detection/`)
- **✅ Updated**: `fall_detection.py`
- **🚨 Trigger**: Person fall detected
- **📊 Data**: Fall type, confidence, camera location

### 3. QPOS Detection (`QPOS_display_off/`)
- **✅ Updated**: `qpos_detection.py`
- **💳 Trigger**: Display ON/OFF state changes
- **📊 Data**: Status duration, immediate/confirmed alerts

### 4. Heatmap (`heatMap/`)
- **✅ Updated**: `heatmap_main.py`
- **🗺️ Trigger**: Daily heatmap generation
- **📊 Data**: People count, density score, area coverage

### 5. Shoplifting Detection (`yolo-pose-shoplifting/`)
- **✅ Ready**: Uses existing database integration
- **🛒 Trigger**: Suspicious behavior detected
- **📊 Data**: Confidence score, behavior type

### 6. People Counting (`counting_people/`)
- **✅ Ready**: Uses existing database integration
- **👥 Trigger**: People entry/exit events
- **📊 Data**: In/out counts, total occupancy

## 🔄 How It Works

### Detection Flow
```
1. Detection App runs inference
2. Detection found → Create notification data
3. Send to Unified Notification Service
4. Service processes in background queue:
   ├── Store photo in database
   ├── Send Telegram message + photo
   └── Update frontend via WebSocket
5. Frontend shows real-time update
6. User sees notification instantly
```

### Error Handling
- **🔄 Retry Logic**: Failed operations retry automatically
- **📊 Fallback**: HTTP API if WebSocket fails
- **💾 Persistence**: Database stores even if Telegram fails
- **🔍 Logging**: Detailed logs for debugging

## 📊 Database Schema

### Main Tables
- **`telegram_photos`**: All detection photos with metadata
- **`fire_detections`**: Fire-specific detection data
- **`fall_detections`**: Fall-specific detection data
- **`qpos_events`**: QPOS display events
- **`heatmap_data`**: Heatmap generation data
- **`shoplifting_events`**: Shoplifting detection events
- **`people_counts`**: People counting statistics

### Relationships
- Each detection links to a photo in `telegram_photos`
- App-specific tables store specialized data
- Frontend queries across all tables for unified view

## 🎯 Benefits

### For Users
- **📱 Instant Alerts**: Know immediately when something happens
- **👀 Visual Confirmation**: See exactly what was detected
- **📊 Historical Data**: Track patterns and trends over time
- **🔍 Easy Search**: Find specific events quickly
- **📱 Mobile Access**: Check from anywhere

### For Developers
- **🏗️ Unified Architecture**: Single notification system
- **🔧 Easy Integration**: Simple API for new apps
- **📈 Scalable**: Handles multiple concurrent detections
- **🛠️ Maintainable**: Centralized configuration and logic
- **🧪 Testable**: Comprehensive logging and error handling

## 🚀 Running the System

### Start Everything
```bash
# Option 1: Run all apps together
python3 run_all_apps.py

# Option 2: Start components individually
cd frontend && python3 start_frontend.py &
python3 start_detection_apps.sh
```

### Monitor Status
```bash
# Check running processes
ps aux | grep python3

# Check logs
tail -f frontend/app.log
tail -f */app.log
```

### Stop Everything
```bash
python3 stop_all_apps.sh
```

## 🔧 Troubleshooting

### Common Issues

1. **No Telegram notifications**:
   - Check `TELEGRAM_BOT_TOKEN` and `TELEGRAM_CHAT_ID`
   - Verify bot has permission to send messages

2. **Database connection failed**:
   - Check PostgreSQL server is running
   - Verify database credentials
   - Falls back to SQLite automatically

3. **Frontend not updating**:
   - Check WebSocket connection in browser console
   - Verify frontend is running on port 5000

4. **Detection apps not sending notifications**:
   - Check app logs for errors
   - Verify unified service is running
   - Check queue status

### Debug Commands
```bash
# Test notification service
python3 -c "from unified_notification_service import get_notification_service; s=get_notification_service(); print(s.get_stats())"

# Check database connection
python3 -c "from common_database import get_db_instance; db=get_db_instance(); print('DB connected')"

# Test frontend API
curl http://localhost:5000/api/health
```

## 📈 Next Steps

The system is now fully integrated and ready for production use. You can:

1. **Monitor Performance**: Watch the frontend dashboard for real-time activity
2. **Analyze Patterns**: Use the search and statistics features
3. **Customize Alerts**: Modify notification messages in the unified service
4. **Scale Up**: Add more cameras or detection types easily
5. **Mobile Access**: Access the frontend from any device

## 🎉 Success!

Your DIY Latest detection system now has:
- ✅ **Unified notifications** across all apps
- ✅ **Real-time frontend** with live updates
- ✅ **Centralized database** storage
- ✅ **Telegram integration** with photos
- ✅ **Automatic synchronization** between all components

**The system is now production-ready and will automatically handle all detections with instant notifications, database storage, and frontend updates!** 🚀
