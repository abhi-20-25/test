# QPOS Display Off Detection - Quick Start Guide

## 🚀 Get Started in 5 Minutes

### 1. Install Dependencies
```bash
cd DIY/QPOS_display_off
pip install -r requirements.txt
```

### 2. Verify Files
```bash
ls -la
# Should show: qpos_detection.py, config.json, best.pt, requirements.txt
```

### 3. Setup (Choose One)

#### Option A: Interactive Setup
```bash
python qpos_detection.py --setup
```

#### Option B: Manual Setup
Edit `config.json` with your settings:
- Add your RTSP camera URLs
- Configure Telegram bot token and chat ID
- Adjust detection parameters

### 4. Run the System

#### With CUDA (Recommended)
```bash
python qpos_detection.py --cuda
```

#### With Display
```bash
python qpos_detection.py --cuda --display
```

#### Using the Launcher Script
```bash
./run_qpos.sh start
```

## 📋 Configuration Examples

### RTSP Camera URLs
```json
{
    "cameras": [
        {
            "name": "Main Counter",
            "rtsp_url": "rtsp://admin:password@192.168.1.100:554/stream1",
            "enabled": true
        }
    ]
}
```

### Telegram Setup
```json
{
    "telegram": {
        "bot_token": "YOUR_BOT_TOKEN",
        "chat_id": "YOUR_CHAT_ID",
        "enabled": true
    }
}
```

## 🔧 Common Commands

| Command | Description |
|---------|-------------|
| `python qpos_detection.py --cuda` | Start with CUDA acceleration |
| `python qpos_detection.py --cuda --debug` | Start with debug logging |
| `python qpos_detection.py --setup` | Interactive setup |
| `python qpos_detection.py --cameras` | Setup cameras only |
| `python qpos_detection.py --telegram` | Setup Telegram only |
| `python qpos_detection.py --display` | Show video streams |
| `./run_qpos.sh start` | Quick start with launcher |
| `./run_qpos.sh debug` | Start with debug logging |

## 🆘 Troubleshooting

### CUDA Issues
```bash
# Check CUDA installation
nvidia-smi
python -c "import torch; print(torch.cuda.is_available())"
```

### RTSP Issues
```bash
# Test RTSP URL with VLC
vlc rtsp://username:password@ip:port/stream
```

### Telegram Issues
- Verify bot token and chat ID
- Check internet connectivity
- Ensure bot has permission to send messages

## 📞 Support

1. Run the test script: `python test_installation.py`
2. Check logs: `tail -f qpos_detection.log`
3. Verify configuration: `cat config.json`

## 🎯 Next Steps

1. Configure your RTSP cameras
2. Setup Telegram notifications
3. Monitor OFF detection events
4. Check logs for performance
5. Scale to multiple cameras

## ⚙️ Detection Behavior

- **OFF Detection Only**: System only sends notifications when displays go OFF
- **Immediate Alert**: Sends notification instantly when monitor goes OFF
- **Follow-up Alert**: Sends second notification after 3 seconds of OFF state
- **Brightness Analysis**: Uses advanced brightness detection for reliable ON/OFF detection
- **Real-time Processing**: Frame skip set to 1 for immediate response
