from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
from pathlib import Path
import os
import sys

# Add current directory to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Import routes
from routes.worker import router as worker_router

# Load environment variables
ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# Create the main app
app = FastAPI(
    title="eSocial Integration System", 
    version="1.0.0",
    description="Sistema de integração com o eSocial brasileiro"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://127.0.0.1:3000", 
        "https://20479e27-2be0-42dd-a93d-5ceadb968935.preview.emergentagent.com",
        "https://esocial-br.preview.emergentagent.com"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(worker_router)

# Root endpoint
@app.get("/")
async def root():
    return {
        "message": "eSocial Integration System",
        "version": "1.0.0",
        "status": "running",
        "endpoints": {
            "health": "/api/health",
            "workers": "/api/workers",
            "events": "/api/events",
            "batches": "/api/batches",
            "queries": "/api/queries",
            "dashboard": "/api/dashboard"
        }
    }
