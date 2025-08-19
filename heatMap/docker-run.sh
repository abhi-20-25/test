#!/bin/bash

# Heatmap Detection System - Docker Runner
# This script provides easy Docker deployment options

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to print colored output
print_status() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

print_header() {
    echo -e "${BLUE}🔥 Heatmap Detection System - Docker${NC}"
    echo "=================================================="
}

# Function to check if Docker is installed
check_docker() {
    if ! command -v docker &> /dev/null; then
        print_error "Docker is not installed. Please install Docker first."
        print_warning "For WSL 2, try enabling Docker Desktop integration or use local installation."
        exit 1
    fi
    
    # Check for docker-compose or docker compose (V2)
    if command -v docker-compose &> /dev/null; then
        COMPOSE_CMD="docker-compose"
        print_status "Docker Compose V1 detected"
    elif docker compose version &> /dev/null; then
        COMPOSE_CMD="docker compose"
        print_status "Docker Compose V2 detected"
    else
        print_error "Docker Compose is not installed or not accessible."
        print_warning "For WSL 2, try:"
        print_warning "1. Enable Docker Desktop WSL integration"
        print_warning "2. Install Docker Compose: sudo curl -L 'https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)' -o /usr/local/bin/docker-compose"
        print_warning "3. Or use local installation: pip install -r requirements.txt && python start.py"
        exit 1
    fi
    
    print_status "Docker and Docker Compose are available"
}

# Function to check if NVIDIA Docker is available
check_nvidia_docker() {
    if command -v nvidia-docker &> /dev/null || docker info 2>/dev/null | grep -q nvidia; then
        print_status "NVIDIA Docker support detected"
        return 0
    else
        print_warning "NVIDIA Docker not detected. GPU acceleration may not work."
        return 1
    fi
}

# Function to create necessary directories
create_directories() {
    print_status "Creating necessary directories..."
    
    mkdir -p videos
    mkdir -p heatmap_outputs
    mkdir -p logs
    mkdir -p config
    mkdir -p models
    
    print_status "Directories created successfully"
}

# Function to check if camera config exists
check_config() {
    if [ ! -f "camera_config.json" ]; then
        print_warning "camera_config.json not found. Creating default configuration..."
        cat > camera_config.json << EOF
{
    "cameras": [
        {
            "name": "Test Camera",
            "rtsp_url": "",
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
EOF
        print_status "Default configuration created. Please edit camera_config.json with your camera settings."
    else
        print_status "Configuration file found"
    fi
}

# Function to build the Docker image
build_image() {
    print_status "Building Docker image..."
    $COMPOSE_CMD build
    print_status "Docker image built successfully"
}

# Function to run the container
run_container() {
    local mode=$1
    
    case $mode in
        "detached")
            print_status "Starting container in detached mode..."
            $COMPOSE_CMD up -d
            print_status "Container started. Check logs with: $COMPOSE_CMD logs -f"
            ;;
        "interactive")
            print_status "Starting container in interactive mode..."
            $COMPOSE_CMD up
            ;;
        "test")
            print_status "Running container in test mode..."
            $COMPOSE_CMD run --rm heatmap-detection python3 test_camera.py
            ;;
        *)
            print_error "Invalid mode: $mode"
            exit 1
            ;;
    esac
}

# Function to stop the container
stop_container() {
    print_status "Stopping container..."
    $COMPOSE_CMD down
    print_status "Container stopped"
}

# Function to show logs
show_logs() {
    print_status "Showing container logs..."
    $COMPOSE_CMD logs -f
}

# Function to show status
show_status() {
    print_status "Container status:"
    $COMPOSE_CMD ps
    
    echo ""
    print_status "Resource usage:"
    docker stats --no-stream heatmap-detection 2>/dev/null || print_warning "Container not running"
}

# Function to clean up
cleanup() {
    print_warning "This will remove all containers, images, and volumes. Are you sure? (y/N)"
    read -r response
    if [[ "$response" =~ ^([yY][eE][sS]|[yY])$ ]]; then
        print_status "Cleaning up..."
        $COMPOSE_CMD down -v --rmi all
        print_status "Cleanup completed"
    else
        print_status "Cleanup cancelled"
    fi
}

# Function to show help
show_help() {
    echo "Usage: $0 [COMMAND]"
    echo ""
    echo "Commands:"
    echo "  build     - Build the Docker image"
    echo "  start     - Start the container in detached mode"
    echo "  run       - Start the container in interactive mode"
    echo "  test      - Run camera tests"
    echo "  stop      - Stop the container"
    echo "  logs      - Show container logs"
    echo "  status    - Show container status"
    echo "  cleanup   - Remove all containers and images"
    echo "  setup     - Initial setup (create dirs, check config)"
    echo "  help      - Show this help message"
    echo ""
    echo "Examples:"
    echo "  $0 setup    # Initial setup"
    echo "  $0 build    # Build image"
    echo "  $0 start    # Start in background"
    echo "  $0 logs     # View logs"
}

# Main script
main() {
    print_header
    
    # Check Docker installation
    check_docker
    
    # Check NVIDIA Docker
    check_nvidia_docker
    
    # Parse command line arguments
    case "${1:-help}" in
        "build")
            build_image
            ;;
        "start")
            create_directories
            check_config
            run_container "detached"
            ;;
        "run")
            create_directories
            check_config
            run_container "interactive"
            ;;
        "test")
            create_directories
            check_config
            run_container "test"
            ;;
        "stop")
            stop_container
            ;;
        "logs")
            show_logs
            ;;
        "status")
            show_status
            ;;
        "cleanup")
            cleanup
            ;;
        "setup")
            create_directories
            check_config
            print_status "Setup completed. Edit camera_config.json and run '$0 build' to build the image."
            ;;
        "help"|*)
            show_help
            ;;
    esac
}

# Run main function with all arguments
main "$@"
