#!/bin/bash

# Setup GitHub Repository Script for DIY Latest

echo "🚀 Setting up GitHub Repository for DIY Latest"
echo "=============================================="

# Check if git is configured
if ! git config --global user.name > /dev/null 2>&1; then
    echo "❌ Git user.name is not configured"
    echo "💡 Run: git config --global user.name 'Your Name'"
    exit 1
fi

if ! git config --global user.email > /dev/null 2>&1; then
    echo "❌ Git user.email is not configured"
    echo "💡 Run: git config --global user.email 'your.email@example.com'"
    exit 1
fi

echo "✅ Git is properly configured"

# Check if repository is initialized
if [ ! -d ".git" ]; then
    echo "❌ Git repository not initialized"
    echo "💡 Run: git init"
    exit 1
fi

echo "✅ Git repository is initialized"

# Check if files are committed
if ! git log --oneline -1 > /dev/null 2>&1; then
    echo "❌ No commits found"
    echo "💡 Run: git add . && git commit -m 'Initial commit'"
    exit 1
fi

echo "✅ Files are committed"

echo ""
echo "📋 Manual Steps to Create GitHub Repository:"
echo "=============================================="
echo ""
echo "1. Go to https://github.com/new"
echo "2. Repository name: diy_latest"
echo "3. Description: Advanced YOLO Computer Vision Projects with CUDA Support"
echo "4. Make it Public or Private (your choice)"
echo "5. DO NOT initialize with README, .gitignore, or license (we already have them)"
echo "6. Click 'Create repository'"
echo ""
echo "7. After creating the repository, run these commands:"
echo "   git remote add origin https://github.com/YOUR_USERNAME/diy_latest.git"
echo "   git branch -M main"
echo "   git push -u origin main"
echo ""
echo "8. Replace YOUR_USERNAME with your actual GitHub username"
echo ""
echo "📊 Repository Statistics:"
echo "   - Total files: $(find . -type f | wc -l)"
echo "   - Total size: $(du -sh . | cut -f1)"
echo "   - Projects: 6 (Fire Detection, Shoplifting, People Counting, Heat Map, Fall Detection, QPOS)"
echo "   - YOLO Models: Multiple (YOLOv8, YOLOv10, YOLOv11, YOLO-Pose)"
echo ""
echo "🎯 Features included:"
echo "   - CUDA GPU acceleration"
echo "   - Multiple RTSP stream support"
echo "   - Telegram alerts"
echo "   - Docker support"
echo "   - Comprehensive documentation"
echo "   - Setup scripts"
echo ""
echo "✅ Ready to push to GitHub!"
