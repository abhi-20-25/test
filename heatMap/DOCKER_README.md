# 🐳 Heatmap Detection System - Docker Deployment

This guide shows how to deploy the heatmap detection system using Docker with GPU support.

## 🚀 Quick Start

### 1. Prerequisites

- **Docker** and **Docker Compose** installed
- **NVIDIA GPU** with **NVIDIA Docker** support (optional, for GPU acceleration)
- **Linux** system (recommended for GPU support)

### 2. One-Command Deployment

```bash
# Make the script executable and run setup
chmod +x docker-run.sh
./docker-run.sh setup
./docker-run.sh build
./docker-run.sh start
```

### 3. View Logs

```bash
./docker-run.sh logs
```

## 📁 Directory Structure

```
heatMap/
├── Dockerfile                 # Docker image definition
├── docker-compose.yml         # Docker Compose configuration
├── docker-run.sh             # Easy deployment script
├── .dockerignore             # Files to exclude from build
├── camera_config.json        # Camera configuration
├── videos/                   # Video files (mounted volume)
├── heatmap_outputs/          # Generated heatmaps (mounted volume)
├── logs/                     # Log files (mounted volume)
├── config/                   # Additional configuration (mounted volume)
└── models/                   # YOLO models (mounted volume)
```

## 🔧 Manual Docker Commands

### Build the Image

```bash
docker-compose build
```

### Start the Container

```bash
# Start in background
docker-compose up -d

# Start in foreground (see logs)
docker-compose up
```

### Stop the Container

```bash
docker-compose down
```

### View Logs

```bash
# Follow logs
docker-compose logs -f

# View recent logs
docker-compose logs --tail=100
```

### Run Tests

```bash
# Test camera connections
docker-compose run --rm heatmap-detection python3 test_camera.py
```

## 🖥️ GPU Support

### NVIDIA Docker Setup

1. **Install NVIDIA Docker**:
   ```bash
   # Ubuntu/Debian
   distribution=$(. /etc/os-release;echo $ID$VERSION_ID)
   curl -s -L https://nvidia.github.io/nvidia-docker/gpgkey | sudo apt-key add -
   curl -s -L https://nvidia.github.io/nvidia-docker/$distribution/nvidia-docker.list | sudo tee /etc/apt/sources.list.d/nvidia-docker.list
   sudo apt-get update && sudo apt-get install -y nvidia-docker2
   sudo systemctl restart docker
   ```

2. **Test GPU Support**:
   ```bash
   docker run --rm --gpus all nvidia/cuda:11.8-base-ubuntu20.04 nvidia-smi
   ```

3. **Run with GPU**:
   ```bash
   ./docker-run.sh start
   ```

### CPU-Only Mode

If you don't have GPU support, the system will automatically fall back to CPU processing:

```bash
# The system will work without GPU, just slower
./docker-run.sh start
```

## ⚙️ Configuration

### Camera Configuration

Edit `camera_config.json` before starting the container:

```json
{
    "cameras": [
        {
            "name": "Main Entrance",
            "rtsp_url": "rtsp://admin:password@192.168.1.100:554/stream1",
            "fallback_video": "videos/heat.mp4",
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

### Environment Variables

You can override settings using environment variables in `docker-compose.yml`:

```yaml
environment:
  - PYTHONUNBUFFERED=1
  - TZ=UTC
  - CUDA_VISIBLE_DEVICES=0
  - NVIDIA_VISIBLE_DEVICES=all
```

## 📊 Monitoring

### Container Status

```bash
./docker-run.sh status
```

### Resource Usage

```bash
docker stats heatmap-detection
```

### Health Check

The container includes a health check that verifies CUDA availability:

```bash
docker inspect heatmap-detection | grep Health -A 10
```

## 🔄 Updates

### Update the Application

```bash
# Stop container
./docker-run.sh stop

# Rebuild with latest code
./docker-run.sh build

# Start again
./docker-run.sh start
```

### Update Configuration

```bash
# Edit camera_config.json
vim camera_config.json

# Restart container
./docker-run.sh stop
./docker-run.sh start
```

## 🛠️ Troubleshooting

### Common Issues

1. **GPU Not Detected**:
   ```bash
   # Check NVIDIA Docker
   docker run --rm --gpus all nvidia/cuda:11.8-base-ubuntu20.04 nvidia-smi
   
   # Check container logs
   ./docker-run.sh logs
   ```

2. **Permission Issues**:
   ```bash
   # Fix directory permissions
   sudo chown -R $USER:$USER videos/ heatmap_outputs/ logs/
   ```

3. **Network Issues**:
   ```bash
   # Check if container can reach RTSP cameras
   docker-compose run --rm heatmap-detection ping 192.168.1.100
   ```

4. **Memory Issues**:
   ```bash
   # Increase memory limit in docker-compose.yml
   mem_limit: 8g
   ```

### Log Analysis

```bash
# View error logs
docker-compose logs heatmap-detection | grep ERROR

# View recent activity
docker-compose logs --tail=50 heatmap-detection
```

## 🔒 Security

### Security Features

- **Non-root user**: Container runs as `heatmap` user (UID 1000)
- **Limited capabilities**: Only necessary capabilities are granted
- **Read-only mounts**: Configuration and videos are mounted read-only
- **Resource limits**: Memory and CPU limits prevent resource exhaustion

### Network Security

```bash
# Use host networking for RTSP access
network_mode: host

# Or use custom network
docker network create heatmap-network
```

## 📈 Performance

### Optimization Tips

1. **GPU Memory**: Ensure sufficient GPU memory for YOLO models
2. **CPU Cores**: Allocate appropriate CPU cores in docker-compose.yml
3. **Memory**: Adjust `mem_limit` based on your system
4. **Storage**: Use SSD for better I/O performance

### Resource Monitoring

```bash
# Monitor resource usage
watch -n 1 'docker stats --no-stream heatmap-detection'

# Monitor GPU usage
nvidia-smi -l 1
```

## 🚀 Production Deployment

### Systemd Service

Create `/etc/systemd/system/heatmap-detection.service`:

```ini
[Unit]
Description=Heatmap Detection System
Requires=docker.service
After=docker.service

[Service]
Type=oneshot
RemainAfterExit=yes
WorkingDirectory=/path/to/heatMap
ExecStart=/path/to/heatMap/docker-run.sh start
ExecStop=/path/to/heatMap/docker-run.sh stop
TimeoutStartSec=0

[Install]
WantedBy=multi-user.target
```

Enable and start:
```bash
sudo systemctl enable heatmap-detection
sudo systemctl start heatmap-detection
```

### Docker Swarm

```bash
# Initialize swarm
docker swarm init

# Deploy stack
docker stack deploy -c docker-compose.yml heatmap
```

## 📝 Logs and Outputs

### Log Locations

- **Container logs**: `docker-compose logs heatmap-detection`
- **Application logs**: `./logs/heatmap_YYYYMMDD.log`
- **Heatmap outputs**: `./heatmap_outputs/`

### Log Rotation

Logs are automatically rotated by Docker:
- Max size: 10MB
- Max files: 3

## 🆘 Support

### Getting Help

1. **Check logs**: `./docker-run.sh logs`
2. **Test cameras**: `./docker-run.sh test`
3. **Check status**: `./docker-run.sh status`
4. **View documentation**: `README.md`

### Debug Mode

```bash
# Run in debug mode
docker-compose run --rm heatmap-detection python3 -u heatmap_main.py
```

---

**🎉 Your heatmap detection system is now running in Docker with GPU support!**
