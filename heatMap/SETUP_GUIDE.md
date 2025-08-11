# 🚀 Quick Setup Guide

## ⚡ Get Started in 3 Steps

### 1. One-Click Setup
```bash
python start.py
```
This will automatically:
- ✅ Check and install dependencies
- ✅ Verify CUDA support
- ✅ Create default configuration
- ✅ Start heatmap detection

### 2. Configure Your Cameras
```bash
python edit_config.py
```
Add your RTSP cameras or video files:
- 📹 RTSP URLs: `rtsp://username:password@ip:port/stream`
- 🎬 Video files: `your_video.mp4`
- ⚙️ Enable/disable cameras

### 3. Test Everything
```bash
python test_camera.py
```
Verify all cameras work before running detection.

## 🎯 What You Get

- **Multiple Cameras**: Add unlimited RTSP cameras
- **Auto Fallback**: Uses videos when RTSP fails
- **GPU Acceleration**: CUDA support for faster processing
- **Daily Reports**: Telegram notifications at 8 PM
- **Real-time Heatmaps**: Live people tracking
- **Easy Management**: Interactive tools for everything

## 🔧 Quick Commands

| Command | Purpose |
|---------|---------|
| `python start.py` | Auto setup and run |
| `python run_heatmap.py` | Interactive menu |
| `python edit_config.py` | Edit camera settings |
| `python test_camera.py` | Test connections |
| `python install_cuda.py` | Install GPU support |

## 📱 Telegram Setup

1. Create bot: Message [@BotFather](https://t.me/botfather)
2. Get token: `/newbot` → Copy token
3. Get chat ID: Add bot to group or use [@userinfobot](https://t.me/userinfobot)
4. Update in `heatmap_main.py`:
   ```python
   TELEGRAM_BOT_TOKEN = 'YOUR_TOKEN'
   TELEGRAM_CHAT_ID = 'YOUR_CHAT_ID'
   ```

## 🖥️ CUDA Installation

```bash
python install_cuda.py
```
Automatically detects and installs the right PyTorch version.

## 📁 File Locations

- **Config**: `camera_config.json`
- **Outputs**: `heatmap_outputs/`
- **Logs**: Console output with emojis
- **Videos**: Place `.mp4` files in the same folder

## 🆘 Need Help?

1. **Check logs**: Look for ✅ ❌ ⚠️ symbols
2. **Test cameras**: `python test_camera.py`
3. **Read README**: Detailed documentation
4. **Check files**: Ensure all files are present

## 🎉 You're Ready!

Your heatmap system will:
- 🔍 Track people across all cameras
- 🗺️ Generate beautiful heatmaps
- 📊 Send daily reports to Telegram
- ⚡ Use GPU acceleration if available
- 🔄 Auto-fallback to videos if RTSP fails

**Start now**: `python start.py`
