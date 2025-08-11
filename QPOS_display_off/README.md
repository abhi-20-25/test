# QPOS Display Off Detection System

A real-time QPOS (Point of Sale) display monitoring system with NVIDIA CUDA acceleration, RTSP camera support, and Telegram notifications.

## Features

- 🚀 **NVIDIA CUDA Acceleration**: GPU-accelerated inference for real-time performance
- 📹 **RTSP Camera Support**: Monitor multiple cameras simultaneously
- 🔄 **Parallel Processing**: Multi-threaded processing for multiple camera streams
- 📱 **Telegram Notifications**: OFF detection alerts with screenshots and logs
- ⚙️ **Configurable**: Easy setup and configuration via JSON or interactive mode
- 📊 **Logging**: Comprehensive logging with file and console output
- 🎯 **Smart Detection**: OFF-only detection with 10-second cooldown per camera

## System Requirements

### Hardware
- NVIDIA GPU with CUDA support (recommended)
- Minimum 4GB RAM
- Network connection for RTSP cameras

### Software
- Python 3.8+
- CUDA Toolkit 11.0+ (for GPU acceleration)
- NVIDIA drivers

## Installation

1. **Clone or navigate to the QPOS directory:**
   ```bash
   cd DIY/QPOS_display_off
   ```

2. **Install Python dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Install CUDA Toolkit (for GPU acceleration):**
   ```bash
   # Ubuntu/Debian
   sudo apt-get update
   sudo apt-get install nvidia-cuda-toolkit
   
   # Or download from NVIDIA website
   # https://developer.nvidia.com/cuda-downloads
   ```

4. **Verify CUDA installation:**
   ```bash
   nvidia-smi
   python -c "import torch; print(f'CUDA available: {torch.cuda.is_available()}')"
   ```

## Configuration

### Quick Setup (Interactive)
```bash
# Run interactive setup
python qpos_detection.py --setup

# Setup cameras only
python qpos_detection.py --cameras

# Setup Telegram only
python qpos_detection.py --telegram
```

### Manual Configuration
Edit `config.json` to configure:

```json
{
    "model_path": "best.pt",
    "save_dir": "detections",
    "telegram": {
        "bot_token": "YOUR_BOT_TOKEN",
        "chat_id": "YOUR_CHAT_ID",
        "enabled": true
    },
    "nvidia_cuda": {
        "enabled": true,
        "device": 0,
        "memory_fraction": 0.8
    },
    "detection": {
        "confidence_threshold": 0.3,
        "frame_skip": 1,
        "immediate_notification": true,
        "followup_delay": 3,
        "notification_limit": 2,
        "ignore_duration": 15
    },
    "cameras": [
        {
            "name": "QPOS Camera 1",
            "rtsp_url": "rtsp://username:password@ip:port/stream",
            "enabled": true
        }
    ],
    "fallback_video": "issue.mp4",
    "display": false
}
```

## Usage

### Basic Usage
```bash
# Run with default settings
python qpos_detection.py

# Run with CUDA acceleration
python qpos_detection.py --cuda

# Run with display enabled
python qpos_detection.py --display

# Run with specific CUDA device
python qpos_detection.py --cuda --device 1
```

### Command Line Options
- `--setup`: Run interactive setup
- `--cameras`: Setup cameras only
- `--telegram`: Setup Telegram only
- `--display`: Display video streams
- `--cuda`: Enable NVIDIA CUDA acceleration
- `--device`: Specify CUDA device ID

## RTSP Camera Setup

### Supported RTSP URLs
- **Generic IP Camera**: `rtsp://username:password@ip:port/stream`
- **Hikvision**: `rtsp://username:password@ip:554/Streaming/Channels/101`
- **Dahua**: `rtsp://username:password@ip:554/cam/realmonitor?channel=1&subtype=0`
- **Axis**: `rtsp://username:password@ip:554/axis-media/media.amp`

### Example Configurations
```json
{
    "cameras": [
        {
            "name": "Main Counter",
            "rtsp_url": "rtsp://admin:admin123@192.168.1.100:554/stream1",
            "enabled": true
        },
        {
            "name": "Side Counter",
            "rtsp_url": "rtsp://admin:admin123@192.168.1.101:554/stream1",
            "enabled": true
        }
    ]
}
```

## Telegram Bot Setup

1. **Create a Telegram Bot:**
   - Message @BotFather on Telegram
   - Send `/newbot` and follow instructions
   - Save the bot token

2. **Get Chat ID:**
   - Message your bot
   - Visit: `https://api.telegram.org/bot<YOUR_BOT_TOKEN>/getUpdates`
   - Find your chat ID in the response

3. **Configure in system:**
   ```bash
   python qpos_detection.py --telegram
   ```

## Performance Optimization

### CUDA Settings
- **Memory Fraction**: Adjust based on GPU memory (0.8 = 80% of GPU memory)
- **Device Selection**: Use specific GPU if multiple available
- **Batch Processing**: Adjust frame_skip for performance vs accuracy

### Network Optimization
- **RTSP Buffering**: Adjust camera buffer settings
- **Frame Skip**: Set to 1 for normal speed processing
- **Resolution**: Lower resolution for faster processing

### Detection Settings
- **OFF Only**: System only detects and notifies for display OFF events
- **Immediate Notification**: Sends notification instantly when monitor goes OFF
- **Follow-up Notification**: Sends second notification after 3 seconds of OFF state
- **Smart Cooldown**: After 2 notifications, ignores next detections for 15 seconds
- **Anti-Spam**: Prevents notification spam while maintaining detection

## Monitoring and Logs

### Log Files
- `qpos_detection.log`: Main application log
- `logs/qpos_log_<camera>_<date>.txt`: Per-camera logs
- `detections/`: Screenshots of detected events

### Log Levels
- **INFO**: General information
- **WARNING**: Non-critical issues
- **ERROR**: Critical errors

## Troubleshooting

### Common Issues

1. **CUDA not available:**
   ```bash
   # Check CUDA installation
   nvidia-smi
   python -c "import torch; print(torch.cuda.is_available())"
   ```

2. **RTSP connection failed:**
   - Verify camera IP and credentials
   - Check network connectivity
   - Test RTSP URL with VLC player

3. **Telegram notifications not working:**
   - Verify bot token and chat ID
   - Check internet connectivity
   - Ensure bot has permission to send messages

4. **High CPU usage:**
   - Enable CUDA acceleration
   - Increase frame_skip value
   - Reduce resolution

### Performance Tuning
```bash
# For high-performance systems
python qpos_detection.py --cuda --device 0

# For low-resource systems
# Edit config.json: increase frame_skip, reduce resolution
```

## Security Considerations

- Use strong passwords for RTSP cameras
- Keep bot tokens secure
- Use VPN for remote camera access
- Regular security updates

## Support

For issues and questions:
1. Check the logs in `qpos_detection.log`
2. Verify CUDA installation
3. Test RTSP URLs independently
4. Check Telegram bot permissions

## License

This project is part of the DIY computer vision toolkit.
