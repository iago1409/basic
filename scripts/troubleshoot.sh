#!/bin/bash

# eSocial Integration System - Troubleshooting Script
# This script helps diagnose and fix common deployment issues

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

log() {
    echo -e "${GREEN}[$(date +'%Y-%m-%d %H:%M:%S')] $1${NC}"
}

warn() {
    echo -e "${YELLOW}[$(date +'%Y-%m-%d %H:%M:%S')] WARNING: $1${NC}"
}

error() {
    echo -e "${RED}[$(date +'%Y-%m-%d %H:%M:%S')] ERROR: $1${NC}"
}

info() {
    echo -e "${BLUE}[$(date +'%Y-%m-%d %H:%M:%S')] INFO: $1${NC}"
}

echo -e "${BLUE}eSocial Integration System - Troubleshooting Script${NC}"
echo "=============================================="

# System Information
log "Gathering system information..."
echo ""
echo "System Information:"
echo "==================="
echo "OS: $(lsb_release -d | cut -f2)"
echo "Kernel: $(uname -r)"
echo "Architecture: $(uname -m)"
echo "Python: $(python3 --version 2>/dev/null || echo 'Not installed')"
echo "Node.js: $(node --version 2>/dev/null || echo 'Not installed')"
echo "Yarn: $(yarn --version 2>/dev/null || echo 'Not installed')"
echo "MongoDB: $(mongod --version 2>/dev/null | head -1 || echo 'Not installed')"
echo ""

# Check MongoDB repositories
log "Checking MongoDB repositories..."
if ls /etc/apt/sources.list.d/mongodb-org-*.list 2>/dev/null; then
    echo "MongoDB repositories found:"
    cat /etc/apt/sources.list.d/mongodb-org-*.list
else
    warn "No MongoDB repositories found"
fi
echo ""

# Check MongoDB process
log "Checking MongoDB process..."
if pgrep mongod > /dev/null; then
    echo "✓ MongoDB is running (PID: $(pgrep mongod))"
else
    warn "MongoDB is not running"
    
    # Try to start MongoDB
    if systemctl is-enabled mongod &>/dev/null; then
        log "Attempting to start MongoDB service..."
        sudo systemctl start mongod
        sleep 3
        if pgrep mongod > /dev/null; then
            echo "✓ MongoDB started successfully"
        else
            error "Failed to start MongoDB"
        fi
    elif systemctl is-enabled mongodb &>/dev/null; then
        log "Attempting to start MongoDB service..."
        sudo systemctl start mongodb
        sleep 3
        if pgrep mongod > /dev/null; then
            echo "✓ MongoDB started successfully"
        else
            error "Failed to start MongoDB"
        fi
    else
        warn "No MongoDB systemd service found"
    fi
fi
echo ""

# Check Python version compatibility
log "Checking Python compatibility..."
PYTHON_VERSION=$(python3 --version | cut -d' ' -f2)
PYTHON_MAJOR=$(echo "$PYTHON_VERSION" | cut -d'.' -f1)
PYTHON_MINOR=$(echo "$PYTHON_VERSION" | cut -d'.' -f2)

if [[ $PYTHON_MAJOR -ge 3 && $PYTHON_MINOR -ge 8 ]]; then
    echo "✓ Python $PYTHON_VERSION is compatible"
else
    error "Python $PYTHON_VERSION is not compatible (requires 3.8+)"
fi
echo ""

# Check Node.js version compatibility
log "Checking Node.js compatibility..."
if command -v node &> /dev/null; then
    NODE_VERSION=$(node --version | cut -d'v' -f2 | cut -d'.' -f1)
    if [[ $NODE_VERSION -ge 16 ]]; then
        echo "✓ Node.js $(node --version) is compatible"
    else
        warn "Node.js $(node --version) may be outdated (recommended: 18+)"
    fi
else
    error "Node.js is not installed"
fi
echo ""

# Check project structure
log "Checking project structure..."
if [[ -f "backend/requirements.txt" ]]; then
    echo "✓ Backend structure found"
else
    error "Backend structure not found (missing backend/requirements.txt)"
fi

if [[ -f "frontend/package.json" ]]; then
    echo "✓ Frontend structure found"
else
    error "Frontend structure not found (missing frontend/package.json)"
fi
echo ""

# Check virtual environment
log "Checking Python virtual environment..."
if [[ -f "backend/venv/bin/activate" ]]; then
    echo "✓ Virtual environment found"
    source backend/venv/bin/activate
    echo "Virtual environment Python: $(python --version)"
    echo "Virtual environment pip: $(pip --version)"
else
    warn "Virtual environment not found, creating one..."
    cd backend
    python3 -m venv venv
    source venv/bin/activate
    pip install --upgrade pip
    pip install -r requirements.txt
    cd ..
    echo "✓ Virtual environment created"
fi
echo ""

# Check supervisor configuration
log "Checking supervisor configuration..."
if [[ -f "/etc/supervisor/conf.d/esocial-backend.conf" ]]; then
    echo "✓ Backend supervisor config found"
else
    warn "Backend supervisor config not found"
fi

if [[ -f "/etc/supervisor/conf.d/esocial-frontend.conf" ]]; then
    echo "✓ Frontend supervisor config found"
else
    warn "Frontend supervisor config not found"
fi
echo ""

# Check ports
log "Checking port availability..."
if netstat -tuln | grep -q ":8001"; then
    echo "✓ Port 8001 is in use (Backend)"
else
    warn "Port 8001 is not in use (Backend may not be running)"
fi

if netstat -tuln | grep -q ":3000"; then
    echo "✓ Port 3000 is in use (Frontend)"
else
    warn "Port 3000 is not in use (Frontend may not be running)"
fi

if netstat -tuln | grep -q ":27017"; then
    echo "✓ Port 27017 is in use (MongoDB)"
else
    warn "Port 27017 is not in use (MongoDB may not be running)"
fi
echo ""

# Check services
log "Checking service status..."
if command -v supervisorctl &> /dev/null; then
    echo "Supervisor services:"
    sudo supervisorctl status | grep esocial || echo "No eSocial services found"
else
    warn "Supervisor not installed"
fi
echo ""

# Check logs
log "Checking recent logs..."
if [[ -f "/var/log/supervisor/esocial-backend.err.log" ]]; then
    echo "Backend error log (last 5 lines):"
    tail -5 /var/log/supervisor/esocial-backend.err.log
else
    warn "Backend error log not found"
fi

if [[ -f "/var/log/supervisor/esocial-frontend.err.log" ]]; then
    echo "Frontend error log (last 5 lines):"
    tail -5 /var/log/supervisor/esocial-frontend.err.log
else
    warn "Frontend error log not found"
fi
echo ""

# Suggested fixes
log "Suggested fixes..."
echo ""
echo "Common Solutions:"
echo "=================="
echo "1. MongoDB Repository Issues:"
echo "   sudo rm -f /etc/apt/sources.list.d/mongodb-org-*.list"
echo "   sudo apt-get update"
echo "   ./scripts/ubuntu-deploy.sh"
echo ""
echo "2. Python Version Issues:"
echo "   sudo apt install python3.8 python3.8-venv python3.8-dev"
echo "   ln -sf /usr/bin/python3.8 /usr/bin/python3"
echo ""
echo "3. Node.js Version Issues:"
echo "   curl -fsSL https://deb.nodesource.com/setup_18.x | sudo -E bash -"
echo "   sudo apt-get install -y nodejs"
echo ""
echo "4. Restart Services:"
echo "   sudo supervisorctl restart all"
echo ""
echo "5. Check Firewall:"
echo "   sudo ufw allow 3000"
echo "   sudo ufw allow 8001"
echo ""
echo "6. Clean Installation:"
echo "   sudo supervisorctl stop all"
echo "   sudo rm -rf /opt/esocial-integration"
echo "   ./scripts/ubuntu-deploy.sh"
echo ""

# Health check
log "Performing health check..."
echo ""
echo "Health Check Results:"
echo "===================="

# Check backend
if curl -s http://localhost:8001/health > /dev/null 2>&1; then
    echo "✓ Backend: Healthy"
else
    echo "✗ Backend: Not responding"
fi

# Check frontend
if curl -s http://localhost:3000 > /dev/null 2>&1; then
    echo "✓ Frontend: Healthy"
else
    echo "✗ Frontend: Not responding"
fi

# Check MongoDB
if mongo --eval "db.runCommand('ping').ok" &>/dev/null; then
    echo "✓ MongoDB: Healthy"
elif mongosh --eval "db.runCommand('ping').ok" &>/dev/null; then
    echo "✓ MongoDB: Healthy"
else
    echo "✗ MongoDB: Not responding"
fi

echo ""
echo "=============================================="
echo "Troubleshooting completed. Check the results above."
echo "If issues persist, please check the suggested fixes."
echo "=============================================="