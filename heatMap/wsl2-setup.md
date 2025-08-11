# 🐧 WSL 2 Docker Setup Guide

## 🔧 Fix Docker Compose Issue

The error you're seeing indicates that Docker Desktop isn't properly integrated with your WSL 2 distribution. Here's how to fix it:

### Option 1: Enable WSL 2 Integration in Docker Desktop

1. **Open Docker Desktop**
2. **Go to Settings** (gear icon)
3. **Navigate to Resources → WSL Integration**
4. **Enable integration for your WSL distribution**
5. **Click "Apply & Restart"**

### Option 2: Install Docker Compose in WSL 2

If Docker Desktop integration doesn't work, install Docker Compose directly in WSL 2:

```bash
# Install Docker Compose
sudo curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
sudo chmod +x /usr/local/bin/docker-compose

# Verify installation
docker-compose --version
```

### Option 3: Use Docker Compose V2

```bash
# Install Docker Compose V2
sudo apt-get update
sudo apt-get install docker-compose-plugin

# Use the new syntax
docker compose build
docker compose up -d
```

## 🚀 Alternative: Local Installation

If Docker continues to cause issues, you can run the system locally:

### Quick Local Setup

```bash
# Navigate to heatMap directory
cd DIY/heatMap

# Install dependencies
pip install -r requirements.txt

# Run setup
python start.py
```

### Local Commands

```bash
# Test cameras
python test_camera.py

# Edit configuration
python edit_config.py

# Install CUDA support
python install_cuda.py

# Run heatmap detection
python heatmap_main.py
```

## 🔍 Troubleshooting WSL 2 Docker

### Check Docker Status

```bash
# Check if Docker is running
docker --version
docker ps

# Check WSL 2 integration
docker context ls
```

### Restart Docker Services

```bash
# In Windows PowerShell (as Administrator)
Restart-Service docker

# Or restart Docker Desktop completely
```

### WSL 2 Configuration

Create or edit `~/.wslconfig` in your Windows user directory:

```ini
[wsl2]
memory=8GB
processors=4
swap=2GB
localhostForwarding=true
```

### Alternative: Use Docker CLI in WSL 2

```bash
# Install Docker CLI only
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh

# Add user to docker group
sudo usermod -aG docker $USER

# Restart WSL 2
# In Windows PowerShell: wsl --shutdown
# Then restart your WSL 2 terminal
```

## 📋 Quick Commands Reference

### Docker (if working)
```bash
# Build and run
docker-compose up -d

# View logs
docker-compose logs -f

# Stop
docker-compose down
```

### Local (fallback)
```bash
# Install and run
pip install -r requirements.txt
python start.py

# Test
python test_camera.py

# Edit config
python edit_config.py
```

## 🆘 Still Having Issues?

1. **Check Docker Desktop logs** in Windows
2. **Restart Docker Desktop** completely
3. **Restart WSL 2**: `wsl --shutdown` in PowerShell
4. **Use local installation** as fallback
5. **Check Windows updates** for WSL 2 improvements

## 🎯 Recommended Approach

For WSL 2, I recommend:

1. **Try Docker Desktop integration first**
2. **If that fails, use local installation**
3. **Local installation works perfectly and is often faster**

The local installation provides the same functionality without Docker complexity.
