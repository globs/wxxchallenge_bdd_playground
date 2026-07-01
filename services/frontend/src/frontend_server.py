#!/usr/bin/env python3
"""
Simple HTTP Server for Frontend
Serves static files from the public directory
"""

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
import logging
from pathlib import Path

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="IBM Bob Frontend Server",
    description="Frontend for Salesloft Campaign Contact Groom",
    version="1.0.0"
)

# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Get the directory paths
current_dir = Path(__file__).parent
public_dir = current_dir.parent / "public"
data_dir = current_dir.parent / "data"

# Mount static files
app.mount("/static", StaticFiles(directory=str(public_dir)), name="static")
app.mount("/data", StaticFiles(directory=str(data_dir)), name="data")

@app.get("/")
async def root():
    """Serve the main index.html"""
    return FileResponse(str(public_dir / "index.html"))

@app.get("/health")
def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service": "frontend-server",
        "public_dir": str(public_dir),
        "data_dir": str(data_dir)
    }

if __name__ == "__main__":
    logger.info("Starting Frontend Server...")
    logger.info(f"Public directory: {public_dir}")
    logger.info(f"Data directory: {data_dir}")
    
    uvicorn.run(
        app,
        host="127.0.0.1",
        port=8080,
        log_level="info"
    )

# Made with Bob