# Heatmap Detection System - Makefile
# Provides simple commands for Docker management

.PHONY: help setup build start stop logs status test clean

# Default target
help:
	@echo "🔥 Heatmap Detection System - Docker Commands"
	@echo "=============================================="
	@echo ""
	@echo "Available commands:"
	@echo "  setup     - Initial setup (create dirs, check config)"
	@echo "  build     - Build Docker image"
	@echo "  start     - Start container in background"
	@echo "  run       - Start container in foreground"
	@echo "  stop      - Stop container"
	@echo "  logs      - Show container logs"
	@echo "  status    - Show container status"
	@echo "  test      - Run camera tests"
	@echo "  clean     - Remove containers and images"
	@echo "  help      - Show this help message"
	@echo ""
	@echo "Examples:"
	@echo "  make setup    # Initial setup"
	@echo "  make build    # Build image"
	@echo "  make start    # Start in background"
	@echo "  make logs     # View logs"

# Initial setup
setup:
	@echo "🔧 Setting up heatmap detection system..."
	./docker-run.sh setup

# Build Docker image
build:
	@echo "🔨 Building Docker image..."
	./docker-run.sh build

# Start container in background
start:
	@echo "🚀 Starting container in background..."
	./docker-run.sh start

# Start container in foreground
run:
	@echo "🏃 Starting container in foreground..."
	./docker-run.sh run

# Stop container
stop:
	@echo "⏹️ Stopping container..."
	./docker-run.sh stop

# Show logs
logs:
	@echo "📋 Showing container logs..."
	./docker-run.sh logs

# Show status
status:
	@echo "📊 Showing container status..."
	./docker-run.sh status

# Run tests
test:
	@echo "🧪 Running camera tests..."
	./docker-run.sh test

# Clean up
clean:
	@echo "🧹 Cleaning up containers and images..."
	./docker-run.sh cleanup

# Quick start (setup + build + start)
quick: setup build start
	@echo "✅ Quick start completed!"
	@echo "📋 View logs with: make logs"
	@echo "🛑 Stop with: make stop"

# Restart container
restart: stop start
	@echo "🔄 Container restarted!"

# Update (rebuild and restart)
update: stop build start
	@echo "🔄 System updated and restarted!"

# Show system info
info:
	@echo "📊 System Information:"
	@echo "======================"
	@docker --version
	@docker-compose --version
	@echo ""
	@echo "NVIDIA Docker:"
	@docker run --rm --gpus all nvidia/cuda:11.8-base-ubuntu20.04 nvidia-smi 2>/dev/null || echo "NVIDIA Docker not available"
	@echo ""
	@echo "Container Status:"
	@docker-compose ps 2>/dev/null || echo "No containers running"
