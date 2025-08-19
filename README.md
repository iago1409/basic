# eSocial Integration System

A comprehensive Brazilian eSocial integration system built with React, FastAPI, and MongoDB.

## 🚀 Quick Start

### Docker Deployment (Recommended)
```bash
# Clone and deploy
git clone <repository-url>
cd esocial-integration
chmod +x scripts/docker-deploy.sh
./scripts/docker-deploy.sh
```

### Ubuntu Deployment
```bash
# Deploy on Ubuntu 20.04+
chmod +x scripts/ubuntu-deploy.sh
./scripts/ubuntu-deploy.sh
```

## 📋 System Requirements

### For Docker
- Docker 20.10+
- Docker Compose 2.0+
- 4GB RAM minimum

### For Ubuntu
- Ubuntu 20.04+ LTS
- Python 3.8+
- Node.js 18+
- MongoDB 7.0
- 4GB RAM minimum

## 🛠️ Technology Stack

### Backend
- **FastAPI** 0.104.1 - Modern Python web framework
- **Python** 3.11+ - Programming language
- **MongoDB** 7.0 - Database
- **Uvicorn** 0.24.0 - ASGI server
- **Pydantic** 2.5.0 - Data validation
- **PyMongo** 4.6.0 - MongoDB driver

### Frontend
- **React** 18.2.0 - UI framework
- **React Router** 6.8.0 - Routing
- **React Query** 3.39.3 - Data fetching
- **React Hook Form** 7.45.0 - Form handling
- **Tailwind CSS** 3.3.5 - Styling
- **Axios** 1.6.0 - HTTP client

## 🌐 Access Points

- **Frontend:** http://localhost:3000
- **Backend API:** http://localhost:8001
- **API Documentation:** http://localhost:8001/docs
- **MongoDB:** mongodb://localhost:27017

## 🔧 Development

### Backend Setup
```bash
cd backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
uvicorn server:app --reload
```

### Frontend Setup
```bash
cd frontend
yarn install
yarn start
```

## 📦 Features

- ✅ Worker Management (CRUD operations)
- ✅ eSocial Event Generation (S-2500, S-2501)
- ✅ XML File Management (Generate, Save, Sign, Send)
- ✅ CPF Query Interface
- ✅ Batch Processing
- ✅ System Monitoring
- ✅ File Download (XML/XSD formats)

## 🚧 File Naming Convention

XML/XSD files follow this format:
```
XXX.XXX.XXX-XX_Worker_Full_Name_S-XXXX.xml
XXX.XXX.XXX-XX_Worker_Full_Name_S-XXXX.xsd
```

Example:
```
777.777.777-77_Gabriela_Souza_Nascimento_S-2501.xml
777.777.777-77_Gabriela_Souza_Nascimento_S-2501.xsd
```

## 📊 System Architecture

```
┌─────────────┐    ┌─────────────┐    ┌─────────────┐
│   React     │────│   FastAPI   │────│   MongoDB   │
│  Frontend   │    │   Backend   │    │  Database   │
│  (Port 3000)│    │ (Port 8001) │    │(Port 27017) │
└─────────────┘    └─────────────┘    └─────────────┘
```

## 🔐 Environment Configuration

Copy `.env.example` to `.env` and configure:

### Backend (.env)
```bash
MONGO_URL=mongodb://localhost:27017
DB_NAME=esocial_system
```

### Frontend (.env)
```bash
REACT_APP_BACKEND_URL=http://localhost:8001
```

## 📝 Available Scripts

### Docker Commands
```bash
# Build and start
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

### Ubuntu Commands
```bash
# Check status
sudo supervisorctl status

# View logs
sudo supervisorctl tail -f esocial-backend
sudo supervisorctl tail -f esocial-frontend

# Restart services
sudo supervisorctl restart all
```

## 🐛 Troubleshooting

### Common Issues

1. **Port conflicts**: Ensure ports 3000, 8001, 27017 are available
2. **MongoDB connection**: Verify MongoDB is running
3. **Dependencies**: Run `pip install -r requirements.txt` and `yarn install`

### Health Check
```bash
# Check all services
curl http://localhost:8001/api/health
curl http://localhost:3000
```

## 📄 API Documentation

Interactive API documentation available at:
- Swagger UI: http://localhost:8001/docs
- ReDoc: http://localhost:8001/redoc

## 🤝 Contributing

1. Fork the repository
2. Create feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open Pull Request

## 📞 Support

For support and questions:
- Check the API documentation at `/docs`
- Review logs: `sudo supervisorctl tail -f esocial-backend`
- Verify service status: `sudo supervisorctl status`

## 📄 License

This project is licensed under the MIT License.