#!/bin/bash
set -e

echo "🔧 Setting up eSocial Integration environment..."

# Create necessary directories
mkdir -p xml_storage
mkdir -p mock_data
chmod 755 xml_storage

# Setup backend environment
if [ ! -f "backend/.env" ]; then
    echo "📝 Creating backend .env file..."
    cat > backend/.env << EOF
MONGO_URL=mongodb://localhost:27017
DB_NAME=esocial_system
ESOCIAL_ENVIRONMENT=production
ESOCIAL_BASE_URL=https://webservices.producaorestrita.esocial.gov.br
ESOCIAL_EMPLOYER_ID=12345678901234
ESOCIAL_TRANSMITTER_ID=12345678901234
USE_MOCK_CERTIFICATES=true
MOCK_CERT_CN=EMPRESA TESTE LTDA
MOCK_CERT_SERIAL=123456789
MOCK_CERT_SUBJECT=CN=EMPRESA TESTE LTDA,O=Test Company,C=BR
MOCK_CERT_ISSUER=CN=Mock ICP-Brasil CA,O=Test Authority,C=BR
EOF
fi

# Setup frontend environment
if [ ! -f "frontend/.env" ]; then
    echo "📝 Creating frontend .env file..."
    cat > frontend/.env << EOF
REACT_APP_BACKEND_URL=http://localhost:8001
REACT_APP_TITLE=Sistema eSocial
REACT_APP_VERSION=1.0.0
EOF
fi

# Copy environment example
cp backend/.env .env.example 2>/dev/null || true

echo "✅ Environment setup complete!"
echo "📁 Directories created: xml_storage, mock_data"
echo "📄 Environment files: backend/.env, frontend/.env"