#!/bin/bash
set -e

echo "🚀 Docker Deployment Starting..."

mkdir -p xml_storage
chmod 755 xml_storage

docker-compose down || true
docker-compose build
docker-compose up -d

echo "⏳ Waiting for services..."
sleep 30

echo "🎉 Deployment Complete!"
echo "Frontend: http://localhost:3000"
echo "Backend: http://localhost:8001"