#!/bin/bash
# Stop all DIY Latest applications

echo "🛑 Stopping DIY Latest Apps..."
echo "=============================="

# Function to stop processes gracefully
stop_process() {
    local pattern="$1"
    local name="$2"
    
    if pgrep -f "$pattern" > /dev/null; then
        echo "⏹️ Stopping $name..."
        pkill -TERM -f "$pattern"
        sleep 3
        
        # Check if still running and force kill if necessary
        if pgrep -f "$pattern" > /dev/null; then
            echo "🔨 Force stopping $name..."
            pkill -KILL -f "$pattern"
        fi
        echo "✅ $name stopped"
    else
        echo "ℹ️ $name not running"
    fi
}

# Stop frontend
stop_process "start_frontend.py" "Frontend"

# Stop detection apps
stop_process "yolo11seg-track-with-db.py" "Fire Detection"
stop_process "counting_people.*main.py" "People Counting"
stop_process "fall_det.py" "Fall Detection"
stop_process "yolo-pose-shoplifting.*main.py" "Shoplifting Detection"
stop_process "heatMap.*start.py" "Heatmap"
stop_process "run_qpos.sh" "QPOS"

# Stop continuous runner if running
stop_process "run_apps_continuous.py" "Continuous Runner"

echo ""
echo "✅ All apps stopped!"

# Show any remaining python processes
remaining=$(pgrep -f "python3.*diy_latest" | wc -l)
if [[ $remaining -gt 0 ]]; then
    echo "⚠️ Some processes may still be running:"
    ps aux | grep -E "python3.*(yolo|main|fall|frontend|start)" | grep -v grep
fi
