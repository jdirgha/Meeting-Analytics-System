# Meeting Analytics System - Makefile
# Convenient commands for development and deployment

.PHONY: help install setup-db start-backend start-dashboard start-all test clean docker-up docker-down

help:
	@echo "Meeting Analytics System - Available Commands"
	@echo ""
	@echo "Setup & Installation:"
	@echo "  make install       - Install Python dependencies"
	@echo "  make check         - Check all dependencies"
	@echo "  make setup-db      - Initialize database"
	@echo ""
	@echo "Development:"
	@echo "  make start-backend - Start FastAPI backend"
	@echo "  make start-dashboard - Start Streamlit dashboard"
	@echo "  make start-all     - Start both backend and dashboard"
	@echo ""
	@echo "Docker:"
	@echo "  make docker-up     - Start all services with Docker"
	@echo "  make docker-down   - Stop all Docker services"
	@echo "  make docker-logs   - View Docker logs"
	@echo "  make docker-rebuild - Rebuild and restart Docker services"
	@echo ""
	@echo "Testing:"
	@echo "  make test          - Run tests"
	@echo "  make test-upload   - Test file upload"
	@echo "  make create-test   - Create test audio file"
	@echo ""
	@echo "Maintenance:"
	@echo "  make clean         - Clean temporary files"
	@echo "  make clean-db      - Drop and recreate database"

# Installation
install:
	pip install -r requirements.txt
	pip install -r requirements-dashboard.txt
	@echo "✅ Dependencies installed"

check:
	python scripts/check_dependencies.py

# Database
setup-db:
	python scripts/init_db.py

clean-db:
	@echo "Dropping database..."
	psql postgres -c "DROP DATABASE IF EXISTS meeting_analytics;"
	psql postgres -c "CREATE DATABASE meeting_analytics;"
	psql postgres -c "GRANT ALL PRIVILEGES ON DATABASE meeting_analytics TO meeting_user;"
	@echo "Reinitializing database..."
	python scripts/init_db.py

# Development
start-backend:
	python -m backend.api.main

start-dashboard:
	streamlit run dashboard/app.py

start-all:
	@echo "Starting backend and dashboard..."
	@echo "Note: Run 'make start-backend' and 'make start-dashboard' in separate terminals"
	@echo "Or use 'make docker-up' to run everything with Docker"

# Docker
docker-up:
	docker-compose -f docker/docker-compose.yml up -d
	@echo "✅ Services started"
	@echo "Backend: http://localhost:8000"
	@echo "Dashboard: http://localhost:8501"

docker-down:
	docker-compose -f docker/docker-compose.yml down

docker-logs:
	docker-compose -f docker/docker-compose.yml logs -f

docker-rebuild:
	docker-compose -f docker/docker-compose.yml up -d --build

# Testing
test:
	pytest tests/ -v

test-upload:
	python scripts/test_upload.py

create-test:
	python scripts/create_test_audio.py

# Cleanup
clean:
	find . -type d -name __pycache__ -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete
	find . -type f -name "*.pyo" -delete
	find . -type f -name "*.log" -delete
	@echo "✅ Cleaned temporary files"

# Quick start for first-time setup
first-time-setup:
	@echo "=== First Time Setup ==="
	@echo "1. Installing dependencies..."
	make install
	@echo ""
	@echo "2. Checking dependencies..."
	make check
	@echo ""
	@echo "3. Setting up database..."
	make setup-db
	@echo ""
	@echo "✅ Setup complete!"
	@echo ""
	@echo "Next steps:"
	@echo "  make docker-up        - Start with Docker (recommended)"
	@echo "  or"
	@echo "  make start-backend    - Start backend (terminal 1)"
	@echo "  make start-dashboard  - Start dashboard (terminal 2)"

