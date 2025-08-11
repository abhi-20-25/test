# Person Fall Detection System with NVIDIA CUDA

All-in-one solution for real-time person fall detection using multiple RTSP cameras with NVIDIA CUDA acceleration and Telegram notifications.

## Features

- 🎥 **Multiple RTSP Camera Support** - Process multiple camera streams simultaneously
- 🚀 **NVIDIA CUDA Acceleration** - GPU-accelerated inference for faster processing
- 📱 **Telegram Notifications** - Instant alerts with screenshots when falls detected
- 🎬 **Video Fallback** - Uses fall5.mp4 if no RTSP cameras available
- 🔧 **Interactive Setup** - Easy camera and Telegram configuration
- 📊 **Comprehensive Logging** - Detailed logs for monitoring

## Quick Start

### 1. Install Dependencies

```bash
# Basic installation
pip install -r requirements.txt

# For NVIDIA CUDA support (if you have CUDA)
pip install torch torchvision --index-url https://download.pytorch.org/whl/cu118
```

### 2. Setup Configuration

```bash
# Interactive setup for cameras and Telegram
python fall_detection.py --setup

# Setup cameras only
python fall_detection.py --cameras

# Setup Telegram only
python fall_detection.py --telegram
```

### 3. Run the System

```bash
# Basic run (uses fallback video)
python fall_detection.py

# With video display
python fall_detection.py --display

# With NVIDIA CUDA acceleration
python fall_detection.py --cuda

# With both display and CUDA
python fall_detection.py --display --cuda

# Specify CUDA device
python fall_detection.py --cuda --device 1
```

## Configuration

The system automatically creates `config.json` with your settings:

```json
{
  "nvidia_cuda": {
    "enabled": true,
    "device": 0,
    "memory_fraction": 0.8
  },
  "telegram": {
    "bot_token": "YOUR_BOT_TOKEN",
    "chat_id": "YOUR_CHAT_ID",
    "enabled": true
  },
  "cameras": [
    {
      "name": "Camera 1",
      "rtsp_url": "rtsp://username:password@ip:port/stream",
      "enabled": true
    }
  ]
}
```

## RTSP Camera URLs

Common patterns:
- `rtsp://username:password@ip:port/stream`
- `rtsp://username:password@ip:port/h264Preview_01_main`
- `rtsp://username:password@ip:port/cam/realmonitor?channel=1&subtype=0`

## Telegram Setup

1. Message [@BotFather](https://t.me/botfather) on Telegram
2. Send `/newbot` and follow instructions
3. Copy the bot token
4. Add bot to a group or start a chat
5. Get chat ID from: `https://api.telegram.org/bot<TOKEN>/getUpdates`

## NVIDIA CUDA Support

The system automatically detects and uses NVIDIA GPUs:

- **Automatic Detection**: Finds available CUDA devices
- **Memory Management**: Configurable memory usage
- **Device Selection**: Choose specific GPU
- **Optimization**: Model fusion for faster inference

## Usage Examples

### Multiple Cameras
```bash
# Configure multiple cameras in setup
python fall_detection.py --setup
```

### High Performance
```bash
# Use CUDA with display
python fall_detection.py --cuda --display
```

### Custom Configuration
```bash
# Edit config.json manually, then run
python fall_detection.py --cuda --device 1
```

## Files

- `fall_detection.py` - Main system (all-in-one)
- `config.json` - Configuration file
- `requirements.txt` - Dependencies
- `yolov10s.pt` - YOLO model
- `coco.txt` - Class labels
- `fall5.mp4` - Fallback video

## Troubleshooting

### CUDA Issues
```bash
# Check CUDA availability
python -c "import torch; print(torch.cuda.is_available())"
```

### RTSP Issues
- Test with VLC first
- Check IP, port, and credentials
- Verify camera supports RTSP

### Telegram Issues
- Verify bot token and chat ID
- Check internet connection
- Ensure bot has permissions

## Performance Tips

- Enable CUDA for 5-10x speed improvement
- Adjust `frame_skip` in config for performance vs accuracy
- Use multiple GPUs by specifying different device IDs
- Monitor GPU memory usage in logs

---

**Note**: Ensure compliance with local privacy laws when deploying surveillance systems.
