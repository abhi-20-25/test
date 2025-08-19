# Configuration file for YOLO11 Fire Detection System

# RTSP Links Configuration
# Add your RTSP URLs here in the format: 'rtsp://username:password@ip:port/stream'
# For testing, using video file
RTSP_LINKS = [
    # Example RTSP links - replace with your actual RTSP URLs
    # 'rtsp://admin:password@192.168.1.100:554/stream1',
    # 'rtsp://admin:password@192.168.1.101:554/stream1',
    # 'rtsp://admin:password@192.168.1.102:554/stream1',
    # Add more RTSP links as needed
    
    # For testing - using video file
    'vid.mp4',
]

# Telegram Configuration
TELEGRAM_BOT_TOKEN = '7843300957:AAGVv866cPiDPVD0Wrk_wwEEHDSD64Pgaqs'  # Replace with your bot token
TELEGRAM_CHAT_ID = '-4835836048'  # Replace with your chat ID

# System Configuration
ALERT_COOLDOWN = 30  # Send alert only once every 30 seconds per stream
FRAME_SKIP = 2  # Process every nth frame (higher = faster but less accurate)
MAX_WORKERS = 4  # Maximum number of concurrent threads for stream processing
FRAME_QUEUE_SIZE = 10  # Queue size for frame processing

# Model Configuration
MODEL_PATH = "best.pt"  # Path to your YOLO model
CONFIDENCE_THRESHOLD = 0.5  # Minimum confidence for detection
IOU_THRESHOLD = 0.45  # Intersection over Union threshold

# Display Configuration
SHOW_DISPLAY = True  # Set to False for headless operation
FRAME_WIDTH = 1020  # Display frame width
FRAME_HEIGHT = 500  # Display frame height

# Network Configuration
RTSP_TIMEOUT = 5000  # RTSP connection timeout in milliseconds
RTSP_BUFFER_SIZE = 1  # RTSP buffer size

# Logging Configuration
LOG_LEVEL = "INFO"  # DEBUG, INFO, WARNING, ERROR
LOG_FILE = "fire_detection.log"  # Log file path (optional)

# GPU Configuration
USE_GPU = True  # Set to False to force CPU usage
GPU_DEVICE = 0  # GPU device index (0 for first GPU)
