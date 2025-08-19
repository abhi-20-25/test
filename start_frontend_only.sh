#!/bin/bash
# Start only the frontend web interface

echo "🌐 Starting DIY Latest Frontend..."
echo "=================================="

cd /home/abhijith/diy_latest/frontend

# Check if already running
if pgrep -f "start_frontend.py" > /dev/null; then
    echo "⚠️ Frontend already running!"
    echo "To stop it, run: pkill -f start_frontend.py"
    exit 1
fi

# Start frontend
echo "🚀 Starting frontend server..."
python3 start_frontend.py &

FRONTEND_PID=$!
echo "✅ Frontend started (PID: $FRONTEND_PID)"
echo "🌐 Frontend API: http://localhost:5000"
echo "🌐 Frontend UI: http://localhost:3000"
echo ""
echo "To stop: kill $FRONTEND_PID or pkill -f start_frontend.py"
echo "To check status: ps aux | grep start_frontend.py"
