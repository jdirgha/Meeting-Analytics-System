"""
FastAPI main application.
"""
from fastapi import FastAPI, File, UploadFile, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from typing import List, Optional
import os
import logging
from datetime import datetime

from backend.api.routes import router as api_router
from backend.api.websocket import router as ws_router
from backend.services.storage import initialize_database, get_db_session, get_db_manager
from backend.services.summarize import initialize_summarizer

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="Meeting Analytics API",
    description="API for meeting transcription, analysis, and management",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify exact origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(api_router, prefix="/api/v1", tags=["meetings"])
app.include_router(ws_router, prefix="/ws", tags=["websocket"])


@app.on_event("startup")
async def startup_event():
    """Initialize services on startup."""
    logger.info("Starting Meeting Analytics API...")
    
    # Get database URL from environment - Use SQLite for easy setup
    database_url = os.getenv(
        "DATABASE_URL",
        "sqlite:///./meeting_analytics.db"  # SQLite - no password needed!
    )
    
    try:
        # Initialize database
        logger.info("Initializing database connection...")
        initialize_database(database_url)
        
        # Create tables if they don't exist
        db_manager = get_db_manager()
        db_manager.create_tables()
        logger.info("Database initialized successfully")
        
        # Initialize summarizer
        logger.info("Initializing summarizer...")
        summarizer_type = os.getenv("SUMMARIZER_TYPE", "simple")
        initialize_summarizer(summarizer_type)
        logger.info(f"Summarizer initialized: {summarizer_type}")
        
        # Create data directory if it doesn't exist
        data_dir = os.getenv("DATA_DIR", "./data/uploads")
        os.makedirs(data_dir, exist_ok=True)
        logger.info(f"Data directory: {data_dir}")
        
        logger.info("Meeting Analytics API started successfully!")
        
    except Exception as e:
        logger.error(f"Error during startup: {e}")
        raise


@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown."""
    logger.info("Shutting down Meeting Analytics API...")


@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "message": "Meeting Analytics API",
        "version": "1.0.0",
        "status": "running",
        "endpoints": {
            "docs": "/docs",
            "api": "/api/v1",
            "websocket": "/ws"
        }
    }


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    try:
        # Test database connection
        db_manager = get_db_manager()
        session = db_manager.get_session()
        session.execute("SELECT 1")
        session.close()
        
        return {
            "status": "healthy",
            "timestamp": datetime.utcnow().isoformat(),
            "database": "connected"
        }
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        return JSONResponse(
            status_code=503,
            content={
                "status": "unhealthy",
                "timestamp": datetime.utcnow().isoformat(),
                "error": str(e)
            }
        )


if __name__ == "__main__":
    import uvicorn
    
    port = int(os.getenv("PORT", "8000"))
    host = os.getenv("HOST", "0.0.0.0")
    
    uvicorn.run(
        "backend.api.main:app",
        host=host,
        port=port,
        reload=True,
        log_level="info"
    )

