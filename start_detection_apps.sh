#!/bin/bash
# Start all detection applications

echo "🎯 Starting DIY Latest Detection Apps..."
echo "========================================"

cd /home/abhijith/diy_latest

# Array of apps to start
declare -A APPS=(
    ["fire_detection"]="yolo11_seg_fire_alert_msg/yolo11seg-track-with-db.py"
    ["people_counting"]="counting_people/main.py"
    ["fall_detection"]="person_fall_detection/fall_det.py"
    ["shoplifting_detection"]="yolo-pose-shoplifting/main.py"
    ["heatmap"]="heatMap/start.py"
)

# Start each app
for app_name in "${!APPS[@]}"; do
    app_script="${APPS[$app_name]}"
    app_dir=$(dirname "$app_script")
    script_name=$(basename "$app_script")
    
    echo "🚀 Starting $app_name..."
    
    # Check if script exists
    if [[ ! -f "$app_script" ]]; then
        echo "❌ Script not found: $app_script"
        continue
    fi
    
    # Check if already running
    if pgrep -f "$script_name" > /dev/null; then
        echo "⚠️ $app_name already running!"
        continue
    fi
    
    # Start the app
    cd "$app_dir"
    python3 "$script_name" &
    APP_PID=$!
    echo "✅ $app_name started (PID: $APP_PID)"
    cd - > /dev/null
    
    # Small delay between starts
    sleep 2
done

# Start QPOS separately (bash script)
echo "🚀 Starting QPOS..."
cd QPOS_display_off
if [[ -f "run_qpos.sh" ]]; then
    if ! pgrep -f "run_qpos.sh" > /dev/null; then
        bash run_qpos.sh &
        echo "✅ QPOS started"
    else
        echo "⚠️ QPOS already running!"
    fi
else
    echo "❌ QPOS script not found"
fi
cd - > /dev/null

echo ""
echo "✅ All detection apps started!"
echo "To check status: ps aux | grep python3"
echo "To stop all: pkill -f 'python3.*main.py|python3.*yolo|python3.*fall_det'"
