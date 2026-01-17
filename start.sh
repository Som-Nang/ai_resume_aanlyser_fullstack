#!/bin/bash

# AI Resume Fullstack Startup Script
# Starts Ollama, Docker Compose (optional), Vue Client, and Flask Backend

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Configuration
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BACKEND_DIR="$SCRIPT_DIR/ai_resume_backend_cli"
CLIENT_DIR="$SCRIPT_DIR/ai_resume_client"

# Function to print colored output
print_info() {
    echo -e "${BLUE}ℹ️  $1${NC}"
}

print_success() {
    echo -e "${GREEN}✓ $1${NC}"
}

print_warning() {
    echo -e "${YELLOW}⚠️  $1${NC}"
}

print_error() {
    echo -e "${RED}✗ $1${NC}"
}

# Function to check if a command exists
command_exists() {
    command -v "$1" >/dev/null 2>&1
}

# Function to start Ollama
start_ollama() {
    print_info "Checking Ollama..."
    
    if ! command_exists ollama; then
        print_warning "Ollama is not installed or not in PATH"
        print_info "To install Ollama, visit: https://ollama.ai"
        return 1
    fi
    
    # Check if Ollama is already running
    if pgrep -x "ollama" > /dev/null 2>&1; then
        print_success "Ollama is already running"
        return 0
    fi
    
    print_info "Starting Ollama..."
    ollama serve &
    OLLAMA_PID=$!
    sleep 3
    
    if pgrep -x "ollama" > /dev/null 2>&1; then
        print_success "Ollama started (PID: $OLLAMA_PID)"
        return 0
    else
        print_error "Failed to start Ollama"
        return 1
    fi
}

# Function to start Docker Compose
start_docker_compose() {
    print_info "Checking Docker Compose..."
    
    if ! command_exists docker-compose; then
        print_warning "Docker Compose is not installed"
        return 1
    fi
    
    # Check if docker-compose.yml exists
    if [ ! -f "$SCRIPT_DIR/docker-compose.yml" ]; then
        print_warning "docker-compose.yml not found in $SCRIPT_DIR"
        return 1
    fi
    
    print_info "Starting Docker Compose..."
    cd "$SCRIPT_DIR"
    docker-compose up -d
    
    if [ $? -eq 0 ]; then
        print_success "Docker Compose started"
        return 0
    else
        print_error "Failed to start Docker Compose"
        return 1
    fi
}

# Function to start Vue Client
start_client() {
    print_info "Starting Vue Client..."
    
    if [ ! -d "$CLIENT_DIR" ]; then
        print_error "Client directory not found: $CLIENT_DIR"
        return 1
    fi
    
    cd "$CLIENT_DIR"
    
    # Check if node_modules exists
    if [ ! -d "node_modules" ]; then
        print_info "Installing client dependencies..."
        npm install
    fi
    
    print_info "Starting Vue dev server..."
    npm run dev &
    CLIENT_PID=$!
    sleep 3
    print_success "Vue client started (PID: $CLIENT_PID)"
    return 0
}

# Function to start Flask Backend
start_backend() {
    print_info "Starting Flask Backend..."
    
    if [ ! -d "$BACKEND_DIR" ]; then
        print_error "Backend directory not found: $BACKEND_DIR"
        return 1
    fi
    
    cd "$BACKEND_DIR"
    
    # Check if virtual environment exists
    if [ ! -d "venv" ]; then
        print_info "Creating Python virtual environment..."
        python3 -m venv venv
        # Upgrade pip, setuptools, and wheel
        ./venv/bin/python -m pip install --upgrade pip setuptools wheel > /dev/null 2>&1
    fi
    
    # Install requirements using venv python
    print_info "Installing Python dependencies..."
    ./venv/bin/python -m pip install -r requirements.txt > /dev/null 2>&1
    
    if [ $? -ne 0 ]; then
        print_error "Failed to install Python dependencies"
        print_error "Attempting to show error output..."
        ./venv/bin/python -m pip install -r requirements.txt 2>&1 | head -20
        return 1
    fi
    
    print_info "Starting Flask application..."
    ./venv/bin/python app.py &
    BACKEND_PID=$!
    sleep 3
    
    if ps -p $BACKEND_PID > /dev/null 2>&1; then
        print_success "Flask backend started (PID: $BACKEND_PID)"
        return 0
    else
        print_error "Failed to start Flask backend"
        print_error "Attempting to show error output..."
        ./venv/bin/python app.py 2>&1 | head -20
        return 1
    fi
}

# Function to display service status
display_status() {
    echo ""
    print_success "═══════════════════════════════════════════════════════"
    print_success "Services Started Successfully!"
    print_success "═══════════════════════════════════════════════════════"
    echo ""
    echo -e "${GREEN}Frontend (Vue)${NC}"
    echo "  URL: http://localhost:5173"
    echo ""
    echo -e "${GREEN}Backend (Flask)${NC}"
    echo "  URL: http://localhost:5000"
    echo ""
    echo -e "${GREEN}Ollama${NC}"
    echo "  URL: http://localhost:11434"
    echo ""
    print_success "═══════════════════════════════════════════════════════"
    echo ""
    print_info "Press Ctrl+C to stop all services"
}

# Function to cleanup on exit
cleanup() {
    echo ""
    print_info "Shutting down services..."
    
    # Kill background processes
    jobs -p | xargs -r kill 2>/dev/null || true
    
    print_success "All services stopped"
    exit 0
}

# Main execution
main() {
    echo ""
    print_info "═══════════════════════════════════════════════════════"
    print_info "AI Resume Fullstack Startup"
    print_info "═══════════════════════════════════════════════════════"
    echo ""
    
    # Set up trap to cleanup on exit
    trap cleanup EXIT INT TERM
    
    # Start services
    start_ollama || print_warning "Ollama startup failed (continuing...)"
    start_docker_compose || print_warning "Docker Compose startup failed (continuing...)"
    start_client || { print_error "Client startup failed"; exit 1; }
    start_backend || { print_error "Backend startup failed"; exit 1; }
    
    # Display status
    display_status
    
    # Keep script running
    wait
}

# Run main function
main
