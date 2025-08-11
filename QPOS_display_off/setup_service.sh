#!/bin/bash

# QPOS Detection System Service Setup Script

echo "🔧 QPOS Detection System Service Setup"
echo "======================================"

# Get current user and path
CURRENT_USER=$(whoami)
CURRENT_PATH=$(pwd)

echo "Current user: $CURRENT_USER"
echo "Current path: $CURRENT_PATH"

# Check if running as root
if [ "$EUID" -eq 0 ]; then
    echo "❌ Please don't run this script as root"
    exit 1
fi

# Create service file with correct paths
echo "📝 Creating systemd service file..."

SERVICE_CONTENT="[Unit]
Description=QPOS Display Off Detection System
After=network.target
Wants=network.target

[Service]
Type=simple
User=$CURRENT_USER
WorkingDirectory=$CURRENT_PATH
ExecStart=/usr/bin/python3 $CURRENT_PATH/qpos_detection.py --cuda
Restart=always
RestartSec=10
StandardOutput=journal
StandardError=journal

# Environment variables
Environment=PYTHONPATH=$CURRENT_PATH
Environment=DISPLAY=:0

# Security settings
NoNewPrivileges=true
PrivateTmp=true
ProtectSystem=strict
ProtectHome=true
ReadWritePaths=$CURRENT_PATH

[Install]
WantedBy=multi-user.target"

# Write service file
echo "$SERVICE_CONTENT" > qpos-detection.service

echo "✅ Service file created: qpos-detection.service"

# Copy service file to systemd directory
echo "📋 Installing service..."
sudo cp qpos-detection.service /etc/systemd/system/

# Reload systemd
echo "🔄 Reloading systemd..."
sudo systemctl daemon-reload

# Enable service
echo "✅ Enabling service..."
sudo systemctl enable qpos-detection.service

echo ""
echo "🎉 Service setup complete!"
echo ""
echo "Service commands:"
echo "  Start:   sudo systemctl start qpos-detection"
echo "  Stop:    sudo systemctl stop qpos-detection"
echo "  Status:  sudo systemctl status qpos-detection"
echo "  Logs:    sudo journalctl -u qpos-detection -f"
echo ""
echo "To start the service now:"
echo "  sudo systemctl start qpos-detection"
echo ""
echo "To check status:"
echo "  sudo systemctl status qpos-detection"
