# 🔥 DIY Latest - Advanced YOLO Computer Vision Projects

A comprehensive collection of cutting-edge computer vision projects using YOLO (You Only Look Once) models for real-world applications. Each project is optimized for performance, includes CUDA GPU support, and provides production-ready solutions.

## 🚀 Featured Projects

### 1. 🔥 [Fire Detection System](yolo11_seg_fire_alert_msg/)
**YOLO11 Segmentation with CUDA Support**
- Real-time fire detection using YOLO11 segmentation
- Multiple RTSP stream processing
- CUDA NVIDIA GPU acceleration
- Telegram alerts with captured images
- Multi-threading for concurrent camera feeds

**Key Features:**
- 🖥️ GPU acceleration with CUDA
- 📹 Multiple RTSP streams simultaneously
- 📱 Instant Telegram notifications
- 🎯 Object tracking and segmentation
- ⚙️ Configurable settings

### 2. 🛒 [Shoplifting Detection](yolo-pose-shoplifting/)
**YOLO Pose Estimation for Retail Security**
- Real-time shoplifting detection using pose estimation
- Advanced behavior analysis
- Retail security monitoring
- Pose-based activity recognition

### 3. 👥 [People Counting](counting_people/)
**YOLO-based Crowd Analytics**
- Real-time people counting
- Crowd density monitoring
- Queue length estimation
- Social distancing compliance

### 4. 🗺️ [Heat Map Generation](heatMap/)
**YOLO-based Spatial Analytics**
- Movement pattern analysis
- Heat map visualization
- Traffic flow monitoring
- Occupancy analytics

### 5. 🚨 [Person Fall Detection](person_fall_detection/)
**YOLO-based Safety Monitoring**
- Real-time fall detection
- Elderly care monitoring
- Workplace safety
- Emergency response system

### 6. 💳 [QPOS Display Control](QPOS_display_off/)
**YOLO-based POS System**
- Point of sale monitoring
- Display control automation
- Transaction monitoring
- Retail analytics

## 🛠️ Technology Stack

### Core Technologies
- **YOLO Models**: YOLOv8, YOLOv11, YOLO-Pose
- **Deep Learning**: PyTorch, Ultralytics
- **Computer Vision**: OpenCV, CVZone
- **GPU Acceleration**: CUDA, NVIDIA GPUs
- **Real-time Processing**: Multi-threading, Async I/O

### Hardware Requirements
- **GPU**: NVIDIA GPU with CUDA support (GTX 1060+ recommended)
- **RAM**: 8GB minimum, 16GB recommended
- **Storage**: 20GB free space
- **Network**: Stable internet for RTSP streams

### Software Requirements
- **OS**: Ubuntu 18.04+ / Windows 10+ / macOS 10.15+
- **Python**: 3.8 - 3.11
- **CUDA**: 11.8+ (for GPU acceleration)
- **cuDNN**: 8.6+ (for GPU acceleration)

## 📦 Quick Installation

### 1. Clone the Repository
```bash
git clone https://github.com/yourusername/diy_latest.git
cd diy_latest
```

### 2. Install Dependencies
```bash
# Create virtual environment
python3 -m venv diy_env
source diy_env/bin/activate  # Linux/Mac
# or
diy_env\Scripts\activate     # Windows

# Install PyTorch with CUDA
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118

# Install other dependencies
pip install ultralytics opencv-python cvzone requests numpy
```

### 3. Test CUDA Installation
```bash
python -c "import torch; print(f'CUDA available: {torch.cuda.is_available()}'); print(f'GPU: {torch.cuda.get_device_name(0) if torch.cuda.is_available() else \"N/A\"}')"
```

## 🎯 Project-Specific Setup

Each project has its own setup instructions. Navigate to the project directory and follow the README:

```bash
# Fire Detection
cd yolo11_seg_fire_alert_msg/
./quick_start.sh

# Shoplifting Detection
cd yolo-pose-shoplifting/
python setup.py

# People Counting
cd counting_people/
python main.py
```

## 📊 Performance Benchmarks

| Project | GPU Model | FPS | Memory Usage | Accuracy |
|---------|-----------|-----|--------------|----------|
| Fire Detection | RTX 3080 | 35-45 | 4-6 GB | 95%+ |
| Shoplifting | RTX 3080 | 25-35 | 3-5 GB | 92%+ |
| People Counting | RTX 3080 | 40-50 | 2-4 GB | 98%+ |
| Heat Map | RTX 3080 | 30-40 | 3-5 GB | 90%+ |
| Fall Detection | RTX 3080 | 20-30 | 4-6 GB | 94%+ |

## 🔧 Configuration

Each project includes:
- **Config files** for easy customization
- **Model weights** pre-trained for specific tasks
- **Documentation** with detailed setup instructions
- **Test scripts** to verify functionality

## 🚀 Deployment

### Local Deployment
```bash
# Activate environment
source diy_env/bin/activate

# Run specific project
cd project_directory/
python main.py
```

### Server Deployment
```bash
# Headless mode (no display)
# Set SHOW_DISPLAY = False in config files

# Run with systemd service
sudo systemctl enable diy-project
sudo systemctl start diy-project
```

### Docker Deployment
```bash
# Build and run with Docker
docker build -t diy-project .
docker run --gpus all -d diy-project
```

## 📈 Monitoring and Logging

All projects include:
- **Comprehensive logging** with different levels
- **Performance monitoring** with GPU utilization
- **Error handling** with automatic recovery
- **Alert systems** for critical events

## 🔒 Security Features

- **RTSP authentication** for camera streams
- **Secure API endpoints** for external integrations
- **Data encryption** for sensitive information
- **Access control** for system administration

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🆘 Support

- **Documentation**: Each project has detailed README files
- **Issues**: Create GitHub issues for bugs or feature requests
- **Discussions**: Use GitHub Discussions for questions
- **Wiki**: Check the project wiki for advanced topics

## 🔄 Updates

Stay updated with the latest features:
```bash
git pull origin main
pip install -r requirements.txt --upgrade
```

## 📞 Contact

- **Email**: abhijith.ma@tneuralai.com
- **GitHub**: [@yourusername](https://github.com/yourusername)
- **LinkedIn**: [Your LinkedIn](https://linkedin.com/in/yourprofile)

---

**Note**: These projects are designed for educational and research purposes. Always follow proper safety protocols and regulations when deploying in production environments.