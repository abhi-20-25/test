# 🗄️ DIY Latest Common Database System

A centralized database system for storing and managing photos sent to Telegram from all DIY Latest computer vision applications. This system provides a unified way to collect, store, and analyze data from multiple applications with different tables for different apps.

## 📋 Overview

### Current Database Usage Analysis

**Projects with existing databases:**
- ✅ `counting_people` - Uses PostgreSQL
- ✅ `yolo-pose-shoplifting` - Uses PostgreSQL

**Projects sending photos to Telegram (no database):**
- ❌ `yolo11_seg_fire_alert_msg` - Sends photos to Telegram
- ❌ `person_fall_detection` - Sends photos to Telegram  
- ❌ `heatMap` - Sends photos to Telegram
- ❌ `QPOS_display_off` - Sends photos to Telegram

### Solution Implemented

The common database system provides:
- 🗄️ **Centralized storage** for all applications
- 📸 **Photo collection** from Telegram alerts
- 📊 **Separate tables** for different applications
- 🔍 **Search and analytics** capabilities
- 🧹 **Data management** tools

## 🏗️ Database Schema

### Common Tables

#### `telegram_photos` (Main Photo Storage)
```sql
CREATE TABLE telegram_photos (
    id SERIAL PRIMARY KEY,
    app_name VARCHAR(50) NOT NULL,           -- Application name
    camera_id VARCHAR(100),                  -- Camera/stream identifier
    photo_data BYTEA,                        -- Raw photo data
    photo_path TEXT,                         -- File path (optional)
    caption TEXT,                            -- Telegram caption
    telegram_message_id BIGINT,              -- Telegram message ID
    chat_id VARCHAR(50),                     -- Telegram chat ID
    sent_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    detection_type VARCHAR(50),              -- Type of detection
    confidence_score DECIMAL(5,4),           -- Detection confidence
    metadata JSONB                           -- Additional metadata
);
```

### Application-Specific Tables

#### `fire_detections`
```sql
CREATE TABLE fire_detections (
    id SERIAL PRIMARY KEY,
    camera_id VARCHAR(100) NOT NULL,
    detection_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    confidence_score DECIMAL(5,4),
    photo_id INTEGER REFERENCES telegram_photos(id),
    stream_name VARCHAR(100),
    alert_sent BOOLEAN DEFAULT FALSE,
    metadata JSONB
);
```

#### `fall_detections`
```sql
CREATE TABLE fall_detections (
    id SERIAL PRIMARY KEY,
    camera_id VARCHAR(100) NOT NULL,
    detection_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    confidence_score DECIMAL(5,4),
    photo_id INTEGER REFERENCES telegram_photos(id),
    fall_type VARCHAR(50),
    alert_sent BOOLEAN DEFAULT FALSE,
    metadata JSONB
);
```

#### `qpos_events`
```sql
CREATE TABLE qpos_events (
    id SERIAL PRIMARY KEY,
    camera_id VARCHAR(100) NOT NULL,
    event_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    event_type VARCHAR(50),
    photo_id INTEGER REFERENCES telegram_photos(id),
    alert_sent BOOLEAN DEFAULT FALSE,
    metadata JSONB
);
```

#### `heatmap_data`
```sql
CREATE TABLE heatmap_data (
    id SERIAL PRIMARY KEY,
    camera_id VARCHAR(100) NOT NULL,
    generated_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    heatmap_path TEXT,
    photo_id INTEGER REFERENCES telegram_photos(id),
    people_count INTEGER,
    density_score DECIMAL(5,4),
    metadata JSONB
);
```

#### `shoplifting_events`
```sql
CREATE TABLE shoplifting_events (
    id SERIAL PRIMARY KEY,
    camera_id VARCHAR(100) NOT NULL,
    detection_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    confidence_score DECIMAL(5,4),
    photo_id INTEGER REFERENCES telegram_photos(id),
    event_type VARCHAR(50),
    alert_sent BOOLEAN DEFAULT FALSE,
    metadata JSONB
);
```

#### `people_counts`
```sql
CREATE TABLE people_counts (
    id SERIAL PRIMARY KEY,
    camera_id VARCHAR(100) NOT NULL,
    count_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    in_count INTEGER DEFAULT 0,
    out_count INTEGER DEFAULT 0,
    total_count INTEGER DEFAULT 0,
    metadata JSONB
);
```

## 🚀 Quick Start

### 1. Setup Database

```bash
# Test database connection and create tables
python setup_database.py

# Create sample data for testing
python setup_database.py --create-sample-data

# Show database information
python setup_database.py --show-info
```

### 2. View and Manage Data

```bash
# Interactive database viewer
python database_viewer.py

# PostgreSQL version
python database_viewer.py --db-type postgresql
```

### 3. Test the System

```bash
# Test the common database module
python common_database.py

# Test fire detection integration
python yolo11_seg_fire_alert_msg/fire_detection_db.py
```

## 🔧 Configuration

### Environment Variables

```bash
# SQLite (default)
export DB_PATH="diy_common.db"

# PostgreSQL
export DB_HOST="13.203.174.188"
export DB_PORT="5432"
export DB_NAME="diy_common_db"
export DB_USER="postgres"
export DB_PASSWORD="Tneural01"
```

### Database Types

#### SQLite (Default)
- ✅ **Pros**: No setup required, portable, good for development
- ❌ **Cons**: Limited concurrent access, no network access
- 📁 **File**: `diy_common.db` in project root

#### PostgreSQL
- ✅ **Pros**: Scalable, concurrent access, network accessible
- ❌ **Cons**: Requires server setup
- 🌐 **Server**: `13.203.174.188:5432`

## 📱 Integration Examples

### Fire Detection Integration

```python
from fire_detection_db import FireDetectionDB

# Initialize database
fire_db = FireDetectionDB()

# Store fire detection with photo
result = fire_db.store_fire_alert(
    frame=detected_frame,
    stream_name="warehouse_camera",
    confidence_score=0.95,
    telegram_message_id=12345,
    chat_id="-4835836048"
)

print(f"Stored: Photo ID {result['photo_id']}, Event ID {result['event_id']}")
```

### Generic Integration

```python
from common_database import store_photo_and_event

# Store any type of detection
result = store_photo_and_event(
    app_name="fall_detection",
    photo_data=photo_bytes,
    event_type="person_fall",
    camera_id="hallway_camera",
    caption="Person fall detected!",
    confidence_score=0.87
)
```

### Direct Database Access

```python
from common_database import get_db_instance

# Get database instance
db = get_db_instance("sqlite")  # or "postgresql"

# Store photo
photo_id = db.store_telegram_photo(
    app_name="heatmap",
    photo_data=photo_bytes,
    caption="Daily heatmap report"
)

# Store event
event_id = db.store_heatmap_data(
    camera_id="main_camera",
    heatmap_path="/heatmaps/daily.jpg",
    photo_id=photo_id,
    people_count=25,
    density_score=0.78
)
```

## 📊 Data Analysis

### Get Statistics

```python
# Get app statistics
stats = db.get_app_statistics("fire_detection", days=7)
print(f"Fire detections in 7 days: {stats['total_photos']}")

# Get recent photos
photos = db.get_telegram_photos("fire_detection", limit=10)
for photo in photos:
    print(f"Photo: {photo['caption']} at {photo['sent_at']}")
```

### Search and Filter

```python
# Search by camera
photos = db.get_telegram_photos()
camera_photos = [p for p in photos if p['camera_id'] == 'warehouse_camera']

# Filter by date
from datetime import datetime, timedelta
recent_photos = [p for p in photos if p['sent_at'] > datetime.now() - timedelta(days=1)]
```

## 🛠️ Database Management

### Using the Database Viewer

```bash
python database_viewer.py
```

**Features:**
- 📸 View all stored photos
- 📊 Browse application-specific data
- 🔍 Search by various criteria
- 📈 View statistics
- 🗑️ Clean up old data

### Manual Database Operations

```python
# Clean up old data (older than 30 days)
cursor = db.connection.cursor()
cursor.execute("""
    DELETE FROM telegram_photos 
    WHERE sent_at < datetime('now', '-30 days')
""")
db.connection.commit()

# Export data
import json
photos = db.get_telegram_photos()
with open('export.json', 'w') as f:
    json.dump(photos, f, default=str)
```

## 🔄 Migration from Existing Systems

### For Projects with Existing Databases

1. **Keep existing databases** for backward compatibility
2. **Add common database** for new features
3. **Gradually migrate** data as needed

### For Projects without Databases

1. **Add database integration** using the provided modules
2. **Modify Telegram functions** to store photos
3. **Test thoroughly** before deployment

## 📁 File Structure

```
diy_latest/
├── common_database.py              # Main database module
├── database_viewer.py              # Interactive viewer
├── setup_database.py               # Setup and test script
├── DATABASE_README.md              # This file
├── diy_common.db                   # SQLite database file
├── yolo11_seg_fire_alert_msg/
│   ├── fire_detection_db.py        # Fire detection integration
│   └── yolo11seg-track-with-db.py  # Modified fire detection script
├── counting_people/
│   └── database.py                 # Existing database (keep)
└── yolo-pose-shoplifting/
    └── setup_external_db.py        # Existing database (keep)
```

## 🧪 Testing

### Run All Tests

```bash
# Test database functionality
python setup_database.py --test-only

# Test with sample data
python setup_database.py --create-sample-data

# Test viewer
python database_viewer.py
```

### Test Individual Components

```bash
# Test common database
python -c "from common_database import get_db_instance; db = get_db_instance(); print('✅ Database works')"

# Test fire detection integration
python yolo11_seg_fire_alert_msg/fire_detection_db.py
```

## 🔒 Security Considerations

### Data Protection
- 🔐 **Encrypt sensitive data** in metadata fields
- 🗑️ **Regular cleanup** of old data
- 🔒 **Access control** for database connections

### Best Practices
- 📝 **Log all operations** for audit trails
- 🔄 **Backup regularly** before cleanup operations
- 🧪 **Test thoroughly** before production deployment

## 🆘 Troubleshooting

### Common Issues

**Database connection failed:**
```bash
# Check environment variables
echo $DB_HOST $DB_PORT $DB_NAME

# Test connection manually
python -c "import psycopg2; psycopg2.connect(host='13.203.174.188', database='diy_common_db', user='postgres', password='Tneural01')"
```

**Permission denied:**
```bash
# Check file permissions
ls -la diy_common.db

# Fix permissions
chmod 644 diy_common.db
```

**Import errors:**
```bash
# Check Python path
python -c "import sys; print(sys.path)"

# Add current directory to path
export PYTHONPATH="${PYTHONPATH}:$(pwd)"
```

## 📞 Support

- 📧 **Email**: abhijith.ma@tneuralai.com
- 🐛 **Issues**: Create GitHub issues for bugs
- 💬 **Discussions**: Use GitHub Discussions for questions

## 🔄 Updates

Stay updated with the latest features:
```bash
git pull origin main
python setup_database.py --test-only
```

---

**Note**: This database system is designed to work alongside existing databases. It provides a unified way to collect and analyze data from all applications while maintaining backward compatibility.
