#!/bin/bash
set -e

echo "🚀 Ubuntu Deployment Starting..."

# Install dependencies
sudo apt update
sudo apt install -y curl wget python3 python3-pip python3-venv nodejs npm supervisor

# Install Node.js 18
curl -fsSL https://deb.nodesource.com/setup_18.x | sudo -E bash -
sudo apt-get install -y nodejs

# Install MongoDB
wget -qO - https://www.mongodb.org/static/pgp/server-7.0.asc | sudo apt-key add -
echo "deb [ arch=amd64,arm64 ] https://repo.mongodb.org/apt/ubuntu $(lsb_release -cs)/mongodb-org/7.0 multiverse" | sudo tee /etc/apt/sources.list.d/mongodb-org-7.0.list
sudo apt update
sudo apt install -y mongodb-org || sudo apt install -y mongodb

# Start MongoDB
sudo systemctl start mongod || sudo systemctl start mongodb
sudo systemctl enable mongod || sudo systemctl enable mongodb

# Install Yarn
npm install -g yarn

# Setup project
PROJECT_DIR="/opt/esocial-integration"
sudo mkdir -p "$PROJECT_DIR"
sudo chown $USER:$USER "$PROJECT_DIR"
cp -r . "$PROJECT_DIR/"
cd "$PROJECT_DIR"

# Setup Backend
cd backend
python3 -m venv venv
source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt

# Create backend .env
cat > .env << EOF
MONGO_URL=mongodb://localhost:27017
DB_NAME=esocial_system
EOF

# Setup Frontend
cd ../frontend
yarn install

# Create frontend .env
cat > .env << EOF
REACT_APP_BACKEND_URL=http://localhost:8001
EOF

# Create supervisor configs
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

# Start services
sudo supervisorctl reread
sudo supervisorctl update
sudo supervisorctl start esocial-backend
sudo supervisorctl start esocial-frontend

echo "⏳ Waiting for services..."
sleep 30

echo "🎉 Ubuntu Deployment Complete!"
echo "Frontend: http://localhost:3000"
echo "Backend: http://localhost:8001"