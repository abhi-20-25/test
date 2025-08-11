# 🔥 People Heatmap Detection System

A modular heatmap detection system that tracks people movement across multiple cameras and sends daily reports to Telegram.

## ✨ Features

- **Multiple Camera Support**: Configure multiple RTSP cameras with fallback videos
- **CUDA Acceleration**: GPU-powered processing for faster detection
- **Automatic Fallback**: Uses video files when RTSP is unavailable
- **Daily Reports**: Automated Telegram notifications at 8 PM daily
- **Modular Design**: Easy to configure and extend
- **Real-time Processing**: Live heatmap generation and display

## 🚀 Quick Start

### Option 1: Docker Deployment (Recommended)

**One-command setup with GPU support:**
```bash
chmod +x docker-run.sh
./docker-run.sh setup
./docker-run.sh build
./docker-run.sh start
```

**View logs:**
```bash
./docker-run.sh logs
```

📖 **See [DOCKER_README.md](DOCKER_README.md) for detailed Docker instructions**

### Option 2: Local Installation

#### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

#### 2. Configure Cameras

Edit `camera_config.json` to add your RTSP cameras:

```json
{
    "cameras": [
        {
            "name": "Main Entrance",
            "rtsp_url": "rtsp://admin:password@192.168.1.100:554/stream1",
            "fallback_video": "heat.mp4",
            "enabled": true
        }
    ]
}
```

#### 3. Test Camera Connections

```bash
python test_camera.py
```

#### 4. Run Heatmap Detection

**Option A: Auto Startup (Recommended)**
```bash
python start.py
```

**Option B: Interactive Launcher**
```bash
python run_heatmap.py
```

**Option C: Direct Run**
```bash
python heatmap_main.py
```

## 📁 File Structure

```
heatMap/
├── Dockerfile                 # Docker image definition
├── docker-compose.yml         # Docker Compose configuration
├── docker-run.sh             # Easy Docker deployment script
├── .dockerignore             # Docker build exclusions
├── DOCKER_README.md          # Docker deployment guide
├── heatmap_main.py           # Main heatmap detection system
├── test_camera.py            # Camera connection testing
├── edit_config.py            # Configuration editor
├── install_cuda.py           # CUDA installation helper
├── run_heatmap.py            # Interactive launcher
├── start.py                  # Auto startup script
├── camera_config.json        # Camera configuration
├── requirements.txt          # Python dependencies
├── README.md                 # This file
├── SETUP_GUIDE.md           # Quick setup guide
├── videos/                   # Video files directory
├── heatmap_outputs/          # Generated heatmaps (auto-created)
├── logs/                     # Log files (auto-created)
├── config/                   # Additional configuration
├── models/                   # YOLO models directory
├── heat.mp4                  # Fallback video file
├── fall5.mp4                 # Additional fallback video
└── yolov8n.pt                # YOLO model file
```

## ⚙️ Configuration

### Camera Configuration (`camera_config.json`)

```json
{
    "cameras": [
        {
            "name": "Camera Name",
            "rtsp_url": "rtsp://username:password@ip:port/stream",
            "fallback_video": "video_file.mp4",
            "enabled": true
        }
    ],
    "settings": {
        "telegram_daily_time": "20:00",
        "heatmap_quality": "high",
        "processing_interval": 2,
        "max_dimension": 640
    }
}
```

### Camera Parameters

- **name**: Display name for the camera
- **rtsp_url**: RTSP stream URL (optional)
- **fallback_video**: Video file to use if RTSP fails
- **enabled**: Enable/disable camera processing

### Settings Parameters

- **telegram_daily_time**: Time for daily reports (24-hour format)
- **heatmap_quality**: Processing quality ("high", "medium", "low")
- **processing_interval**: Frame processing interval
- **max_dimension**: Maximum frame dimension for processing

## 🔧 Telegram Setup

1. Create a Telegram bot using [@BotFather](https://t.me/botfather)
2. Get your bot token
3. Add the bot to a group or get your chat ID
4. Update the Telegram credentials in `heatmap_main.py`:

```python
self.TELEGRAM_BOT_TOKEN = 'YOUR_BOT_TOKEN'
self.TELEGRAM_CHAT_ID = 'YOUR_CHAT_ID'
```

## 🎯 Usage Examples

### Basic Usage

```bash
# Run with default configuration
python heatmap_main.py
```

### Test Individual Cameras

```bash
# Test all camera connections
python test_camera.py
```

### Edit Configuration

```bash
# Interactive configuration editor
python edit_config.py
```

### Install CUDA Support

```bash
# CUDA installation helper
python install_cuda.py
```

### Custom Configuration

```python
from heatmap_main import HeatmapDetector

# Use custom config file
detector = HeatmapDetector("my_cameras.json")
detector.run()
```

## 🖥️ CUDA Support

The system automatically detects and uses CUDA if available:

- **With CUDA**: GPU acceleration for faster processing
- **Without CUDA**: CPU processing (slower but functional)

To check CUDA availability:
```python
import torch
print(f"CUDA available: {torch.cuda.is_available()}")
```

## 📊 Output

### Heatmap Files

Generated heatmaps are saved in `heatmap_outputs/` with timestamps:
- `heatmap_CameraName_YYYYMMDD_HHMMSS.jpg`

### Telegram Reports

Daily reports include:
- Heatmap images for each camera
- Timestamp and camera information
- Automatic cleanup after sending

## 🔍 Troubleshooting

### RTSP Connection Issues

1. Verify camera IP and credentials
2. Check network connectivity
3. Test with `test_camera.py`
4. Use fallback videos for testing

### CUDA Issues

1. Install CUDA-compatible PyTorch:
   ```bash
   pip install torch torchvision --index-url https://download.pytorch.org/whl/cu118
   ```

2. Verify CUDA installation:
   ```bash
   nvidia-smi
   ```

### Telegram Issues

1. Verify bot token and chat ID
2. Ensure bot has permission to send messages
3. Check internet connectivity

## 📝 Logs

The system provides detailed logging:
- ✅ Success messages
- ❌ Error messages  
- ⚠️ Warning messages
- 📊 Progress updates

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## 📄 License

This project is open source and available under the MIT License.

## 🆘 Support

For issues and questions:
1. Check the troubleshooting section
2. Review the logs for error messages
3. Test individual components
4. Create an issue with detailed information
