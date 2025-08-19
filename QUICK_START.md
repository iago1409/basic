# eSocial Integration - Quick Start Guide

## 🚀 Fastest Setup (2 minutes)

### Option 1: Docker (Recommended)
```bash
git clone <repository-url>
cd esocial-integration
./scripts/docker-deploy.sh
```

### Option 2: Ubuntu
```bash
git clone <repository-url>
cd esocial-integration  
./scripts/ubuntu-deploy.sh
```

## ✅ Verify Installation

1. **Frontend:** http://localhost:3000
2. **Backend:** http://localhost:8001/api/health
3. **API Docs:** http://localhost:8001/docs

## 📋 System Requirements

- **Docker:** 20.10+ with Compose
- **Ubuntu:** 20.04+ LTS
- **RAM:** 4GB minimum
- **Ports:** 3000, 8001, 27017

## 🔧 Core Dependencies

### Backend (Python 3.11+)
```
fastapi==0.104.1
uvicorn==0.24.0
pymongo==4.6.0
pydantic==2.5.0
```

### Frontend (Node.js 18+)
```
react@18.2.0
axios@1.6.0
react-router-dom@6.8.0
```

## 🎯 Key Features Ready

- ✅ 42 Mock Workers Pre-loaded
- ✅ Worker Management (Create/Edit/Delete)
- ✅ eSocial Events (S-2500/S-2501)
- ✅ XML/XSD Generation & Download
- ✅ CPF Search & Queries
- ✅ Batch Processing
- ✅ System Health Monitoring

## 🆘 Quick Troubleshooting

```bash
# Check services
sudo supervisorctl status

# View logs  
sudo supervisorctl tail -f esocial-backend

# Restart if needed
sudo supervisorctl restart all

# Health check
curl http://localhost:8001/api/health
```

Ready to go! 🎉