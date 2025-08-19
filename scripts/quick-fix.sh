#!/bin/bash

# eSocial Integration System - Minimal Fix Script
# This script fixes specific issues found in the deployment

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
    exit 1
}

log "eSocial Integration System - Minimal Fix Script"
log "==============================================="

# Check if running as root
if [[ $EUID -eq 0 ]]; then
   error "This script should not be run as root. Please run as a regular user with sudo privileges."
fi

# Fix MongoDB repository issues
log "Fixing MongoDB repository issues..."

# Remove problematic MongoDB repositories
sudo rm -f /etc/apt/sources.list.d/mongodb-org-*.list

# Get Ubuntu version
UBUNTU_CODENAME=$(lsb_release -cs)
case $UBUNTU_CODENAME in
    "plucky"|"oracular"|"noble")
        UBUNTU_CODENAME="noble"
        ;;
    "mantic"|"lunar"|"kinetic")
        UBUNTU_CODENAME="jammy"
        ;;
    *)
        UBUNTU_CODENAME="jammy"
        ;;
esac

log "Using Ubuntu codename: $UBUNTU_CODENAME"

# Install basic dependencies
log "Installing basic dependencies..."
sudo apt update
sudo apt install -y curl wget gnupg2 software-properties-common apt-transport-https ca-certificates

# Add MongoDB GPG key properly
log "Adding MongoDB GPG key..."
curl -fsSL https://www.mongodb.org/static/pgp/server-8.0.asc | sudo gpg --dearmor -o /usr/share/keyrings/mongodb-server-8.0.gpg

# Add MongoDB repository
log "Adding MongoDB repository..."
echo "deb [ arch=amd64,arm64 signed-by=/usr/share/keyrings/mongodb-server-8.0.gpg ] https://repo.mongodb.org/apt/ubuntu $UBUNTU_CODENAME/mongodb-org/8.0 multiverse" | sudo tee /etc/apt/sources.list.d/mongodb-org-8.0.list

# Update package list
sudo apt update

# Install MongoDB
log "Installing MongoDB..."
sudo apt install -y mongodb-org || {
    warn "MongoDB 8.0 failed, trying 7.0..."
    sudo rm -f /etc/apt/sources.list.d/mongodb-org-8.0.list
    curl -fsSL https://www.mongodb.org/static/pgp/server-7.0.asc | sudo gpg --dearmor -o /usr/share/keyrings/mongodb-server-7.0.gpg
    echo "deb [ arch=amd64,arm64 signed-by=/usr/share/keyrings/mongodb-server-7.0.gpg ] https://repo.mongodb.org/apt/ubuntu $UBUNTU_CODENAME/mongodb-org/7.0 multiverse" | sudo tee /etc/apt/sources.list.d/mongodb-org-7.0.list
    sudo apt update
    sudo apt install -y mongodb-org
}

# Start MongoDB
log "Starting MongoDB..."
sudo systemctl start mongod
sudo systemctl enable mongod

# Fix Python version check (install bc if needed)
log "Installing missing dependencies..."
sudo apt install -y bc python3-packaging

# Install Node.js 18 (more recent than 16)
log "Installing Node.js 18..."
curl -fsSL https://deb.nodesource.com/setup_18.x | sudo -E bash -
sudo apt install -y nodejs

# Install Yarn
log "Installing Yarn..."
npm install -g yarn

# Install Supervisor
log "Installing Supervisor..."
sudo apt install -y supervisor

# Check if project files exist
if [[ ! -f "backend/requirements.txt" ]]; then
    error "Project files not found. Please run this script from the project root directory."
fi

# Setup backend virtual environment
log "Setting up backend virtual environment..."
cd backend
python3 -m venv venv
source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt

# Create backend .env if it doesn't exist
if [[ ! -f ".env" ]]; then
    log "Creating backend .env file..."
    cat > .env << EOF
# MongoDB Configuration
MONGO_URL=mongodb://localhost:27017/esocial_db

# eSocial Configuration
ESOCIAL_ENVIRONMENT=production
ESOCIAL_BASE_URL=https://webservices.producaorestrita.esocial.gov.br
ESOCIAL_EMPLOYER_ID=12345678901234
ESOCIAL_TRANSMITTER_ID=12345678901234

# Certificate Settings (Mock)
USE_MOCK_CERTIFICATES=true
MOCK_CERT_CN=EMPRESA TESTE LTDA
MOCK_CERT_SERIAL=123456789

# API Configuration
API_HOST=0.0.0.0
API_PORT=8001
DEBUG=false
EOF
fi

# Setup frontend
log "Setting up frontend..."
cd ../frontend
yarn install

# Create frontend .env if it doesn't exist
if [[ ! -f ".env" ]]; then
    log "Creating frontend .env file..."
    cat > .env << EOF
# Backend URL
REACT_APP_BACKEND_URL=http://localhost:8001

# App Configuration
REACT_APP_TITLE=Sistema eSocial
REACT_APP_VERSION=1.0.0

# Development Configuration
HOST=0.0.0.0
PORT=3000
EOF
fi

cd ..

# Setup supervisor configurations
log "Setting up supervisor configurations..."
PROJECT_DIR=$(pwd)

sudo tee /etc/supervisor/conf.d/esocial-backend.conf > /dev/null << EOF
[program:esocial-backend]
directory=$PROJECT_DIR/backend
command=$PROJECT_DIR/backend/venv/bin/python -m uvicorn server:app --host 0.0.0.0 --port 8001
user=$USER
autostart=true
autorestart=true
stderr_logfile=/var/log/supervisor/esocial-backend.err.log
stdout_logfile=/var/log/supervisor/esocial-backend.out.log
environment=PATH="$PROJECT_DIR/backend/venv/bin"
EOF

sudo tee /etc/supervisor/conf.d/esocial-frontend.conf > /dev/null << EOF
[program:esocial-frontend]
directory=$PROJECT_DIR/frontend
command=yarn start
user=$USER
autostart=true
autorestart=true
stderr_logfile=/var/log/supervisor/esocial-frontend.err.log
stdout_logfile=/var/log/supervisor/esocial-frontend.out.log
environment=PATH="/usr/bin:/usr/local/bin",NODE_ENV="development"
EOF

# Reload supervisor
log "Reloading supervisor..."
sudo supervisorctl reread
sudo supervisorctl update

# Start services
log "Starting services..."
sudo supervisorctl start esocial-backend
sudo supervisorctl start esocial-frontend

# Wait for services to start
log "Waiting for services to start..."
sleep 10

# Check status
log "Checking service status..."
sudo supervisorctl status

# Setup MongoDB database
log "Setting up MongoDB database..."
sleep 5
if command -v mongosh &> /dev/null; then
    mongosh --eval "
    db = db.getSiblingDB('esocial_db');
    db.createUser({
        user: 'esocial_user',
        pwd: 'esocial_password',
        roles: ['readWrite']
    });
    print('Database and user created successfully');
    " || warn "MongoDB setup failed"
elif command -v mongo &> /dev/null; then
    mongo --eval "
    db = db.getSiblingDB('esocial_db');
    db.createUser({
        user: 'esocial_user',
        pwd: 'esocial_password',
        roles: ['readWrite']
    });
    print('Database and user created successfully');
    " || warn "MongoDB setup failed"
fi

# Final health check
log "Performing final health check..."
sleep 5

echo ""
echo "Service Status:"
echo "==============="
sudo supervisorctl status

echo ""
echo "Port Check:"
echo "==========="
netstat -tuln | grep -E "(3000|8001|27017)" || echo "Some ports may not be active yet"

echo ""
echo "Health Check:"
echo "============="
if curl -s http://localhost:8001/health > /dev/null 2>&1; then
    echo "✓ Backend: Healthy"
else
    echo "✗ Backend: Not responding"
fi

if curl -s http://localhost:3000 > /dev/null 2>&1; then
    echo "✓ Frontend: Healthy"
else
    echo "✗ Frontend: Not responding"
fi

log "=============================================="
log "eSocial Integration System setup completed!"
log "=============================================="
echo ""
echo -e "${BLUE}Access your application:${NC}"
echo -e "  Frontend: ${GREEN}http://localhost:3000${NC}"
echo -e "  Backend API: ${GREEN}http://localhost:8001${NC}"
echo -e "  API Documentation: ${GREEN}http://localhost:8001/docs${NC}"
echo ""
echo -e "${BLUE}Useful commands:${NC}"
echo -e "  Check status: ${GREEN}sudo supervisorctl status${NC}"
echo -e "  View logs: ${GREEN}sudo supervisorctl tail -f esocial-backend${NC}"
echo -e "  Restart services: ${GREEN}sudo supervisorctl restart all${NC}"
echo -e "  Troubleshoot: ${GREEN}./scripts/troubleshoot.sh${NC}"
echo ""
echo -e "${YELLOW}Note: Services may take a few minutes to fully start.${NC}"
echo -e "${YELLOW}If issues persist, run: ./scripts/troubleshoot.sh${NC}"