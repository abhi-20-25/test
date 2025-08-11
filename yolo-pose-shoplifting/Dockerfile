# Use Python base image with CUDA support
FROM python:3.9-slim

# Set environment variables
ENV DEBIAN_FRONTEND=noninteractive
ENV PYTHONUNBUFFERED=1
ENV DISPLAY=:0
ENV QT_X11_NO_MITSHM=1
ENV OPENCV_VIDEOIO_PRIORITY_MSMF=0

# Install system dependencies
RUN apt-get update && apt-get install -y \
    libgl1-mesa-glx \
    libglib2.0-0 \
    libsm6 \
    libxext6 \
    libxrender-dev \
    libgomp1 \
    libgtk-3-0 \
    libavcodec-dev \
    libavformat-dev \
    libswscale-dev \
    libv4l-dev \
    libxvidcore-dev \
    libx264-dev \
    libjpeg-dev \
    libpng-dev \
    libtiff-dev \
    libatlas-base-dev \
    gfortran \
    wget \
    curl \
    git \
    netcat-openbsd \
    && rm -rf /var/lib/apt/lists/*

# Create app directory
WORKDIR /app

# Copy requirements and install Python dependencies
COPY requirements_docker.txt requirements.txt
RUN pip3 install --no-cache-dir -r requirements.txt

# Copy application files
COPY main_docker.py main.py
COPY models/ models/
COPY recordings/ recordings/
COPY cameras.json cameras.json

# Create directories for recordings and logs
RUN mkdir -p /app/recordings /app/logs /app/models

# Create startup script
RUN echo '#!/bin/bash\n\
echo "=== Starting TheftApp Detection System ==="\n\
echo "Checking CUDA availability..."\n\
python3 -c "import torch; print(f\"PyTorch version: {torch.__version__}\"); print(f\"CUDA available: {torch.cuda.is_available()}\") if torch.cuda.is_available() else print(\"CUDA not available - will use CPU\")"\n\
\n\
echo "Connecting to external database..."\n\
python3 -c "\n\
import psycopg2\n\
import os\n\
import time\n\
\n\
db_config = {\n\
    \"host\": os.getenv(\"DB_HOST\", \"13.203.174.188\"),\n\
    \"port\": os.getenv(\"DB_PORT\", \"5432\"),\n\
    \"database\": os.getenv(\"DB_NAME\", \"sales_purchase_db\"),\n\
    \"user\": os.getenv(\"DB_USER\", \"postgres\"),\n\
    \"password\": os.getenv(\"DB_PASSWORD\", \"Tneural01\"),\n\
    \"connect_timeout\": 10\n\
}\n\
\n\
max_retries = 5\n\
for attempt in range(max_retries):\n\
    try:\n\
        conn = psycopg2.connect(**db_config)\n\
        cursor = conn.cursor()\n\
        cursor.execute(\"SELECT version();\")\n\
        version = cursor.fetchone()\n\
        cursor.close()\n\
        conn.close()\n\
        print(f\"✅ Connected to external database: {version[0] if version else 'Unknown'}\")\n\
        break\n\
    except Exception as e:\n\
        if attempt < max_retries - 1:\n\
            print(f\"⚠️ Database connection attempt {attempt + 1}/{max_retries} failed, retrying...\")\n\
            time.sleep(2)\n\
        else:\n\
            print(f\"❌ Failed to connect to external database after {max_retries} attempts\")\n\
            exit(1)\n\
"\n\
\n\
# Create necessary directories\n\
mkdir -p /app/recordings /app/logs /app/models\n\
\n\
# Check if model files exist\n\
if [ ! -f "/app/models/trained_model.json" ]; then\n\
  echo "WARNING: trained_model.json not found in models/ directory"\n\
  echo "The system may not function properly without this file"\n\
fi\n\
\n\
# Start the application\n\
echo "Starting TheftApp Detection System..."\n\
exec python3 main.py\n\
' > /app/start.sh && chmod +x /app/start.sh

# Expose port for web interface (optional)
EXPOSE 8080

# Default command
CMD ["/app/start.sh"]