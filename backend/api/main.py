"""
Main FastAPI Application for AI Infrastructure Monitoring System
Telangana & Andhra Pradesh Infrastructure Management Platform
"""

from fastapi import FastAPI, HTTPException, Depends, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from typing import List, Optional
import uvicorn
from datetime import datetime
import logging

from .routers import potholes, constructions, dashboard, genai, users, reports
from .database import engine, Base
from .config import settings

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Create database tables
Base.metadata.create_all(bind=engine)

# Initialize FastAPI app
app = FastAPI(
    title="AI Infrastructure Monitoring System",
    description="Pothole Detection & Illegal Construction Monitoring for Telangana & AP",
    version="1.0.0",
    docs_url="/api/docs",
    redoc_url="/api/redoc"
)

# CORS Configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Health check endpoint
@app.get("/health")
async def health_check():
    """Health check endpoint for monitoring"""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "service": "AI Infrastructure Monitoring API",
        "version": "1.0.0"
    }

# Include routers
app.include_router(users.router, prefix="/api/v1/users", tags=["Users"])
app.include_router(potholes.router, prefix="/api/v1/potholes", tags=["Potholes"])
app.include_router(constructions.router, prefix="/api/v1/constructions", tags=["Illegal Constructions"])
app.include_router(dashboard.router, prefix="/api/v1/dashboard", tags=["Dashboard"])
app.include_router(genai.router, prefix="/api/v1/genai", tags=["GenAI Assistant"])
app.include_router(reports.router, prefix="/api/v1/reports", tags=["Reports"])

@app.get("/")
async def root():
    """Root endpoint with API information"""
    return {
        "message": "AI Infrastructure Monitoring System API",
        "version": "1.0.0",
        "documentation": "/api/docs",
        "regions": ["Telangana", "Andhra Pradesh"],
        "features": [
            "Real-time Pothole Detection",
            "Illegal Construction Monitoring",
            "GenAI Citizen Assistant",
            "Geospatial Analytics Dashboard"
        ]
    }

@app.on_event("startup")
async def startup_event():
    """Initialize services on startup"""
    logger.info("Starting AI Infrastructure Monitoring System...")
    logger.info("Loading ML models...")
    # Initialize ML models, cache, etc.

@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown"""
    logger.info("Shutting down AI Infrastructure Monitoring System...")

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
