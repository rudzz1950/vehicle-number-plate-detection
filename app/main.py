from fastapi import FastAPI, UploadFile, File, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, JSONResponse, StreamingResponse
import cv2
import numpy as np
import io
from pathlib import Path
from typing import List, Optional
import logging
import uvicorn

from app.core.alpr import ALPR
from app.core.config import settings
from app.api.api_v1.api import api_router
from app.core.security import get_current_user

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Create necessary directories
Path("static").mkdir(exist_ok=True)
Path("static/uploads").mkdir(exist_ok=True)
Path("static/results").mkdir(exist_ok=True)

# Initialize FastAPI app
app = FastAPI(
    title="ALPR System",
    description="Automatic License Plate Recognition System with Vehicle Detection",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static files
app.mount("/static", StaticFiles(directory="static"), name="static")

# Initialize ALPR model
try:
    alpr = ALPR(use_gpu=settings.USE_GPU)
    logger.info("ALPR model initialized successfully")
except Exception as e:
    logger.error(f"Failed to initialize ALPR model: {e}")
    raise

# Include API routes
app.include_router(api_router, prefix="/api/v1")

@app.get("/")
async def root():
    """Root endpoint with basic information about the API."""
    return {
        "message": "Welcome to the ALPR System API",
        "version": "1.0.0",
        "docs": "/docs",
        "redoc": "/redoc"
    }

@app.post("/detect/image")
async def detect_image(
    file: UploadFile = File(...),
    current_user: dict = Depends(get_current_user)
):
    """Process an image for license plate and vehicle detection."""
    try:
        # Read image file
        contents = await file.read()
        nparr = np.frombuffer(contents, np.uint8)
        image = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        
        if image is None:
            raise HTTPException(status_code=400, detail="Invalid image file")
            
        # Run detection
        detections = alpr.detect(image)
        
        # Draw detections on image
        result_image = alpr.draw_detections(image, detections)
        
        # Save result
        result_path = f"static/results/result_{file.filename}"
        cv2.imwrite(result_path, result_image)
        
        return {
            "detections": detections,
            "result_url": f"/static/results/result_{file.filename}"
        }
        
    except Exception as e:
        logger.error(f"Error processing image: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/detect/video")
async def detect_video(
    file: UploadFile = File(...),
    current_user: dict = Depends(get_current_user)
):
    """Process a video for license plate and vehicle detection."""
    try:
        # Save uploaded video
        video_path = f"static/uploads/{file.filename}"
        with open(video_path, "wb") as buffer:
            buffer.write(await file.read())
        
        # Process video (this is a simplified example)
        result_path = f"static/results/result_{file.filename}"
        await process_video(video_path, result_path)
        
        return {
            "message": "Video processing started",
            "result_url": f"/static/results/result_{file.filename}"
        }
        
    except Exception as e:
        logger.error(f"Error processing video: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

async def process_video(input_path: str, output_path: str):
    """Process video file for detection."""
    cap = cv2.VideoCapture(input_path)
    if not cap.isOpened():
        raise HTTPException(status_code=400, detail="Could not open video file")
    
    # Get video properties
    fps = int(cap.get(cv2.CAP_PROP_FPS))
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    
    # Initialize video writer
    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
    out = cv2.VideoWriter(output_path, fourcc, fps, (width, height))
    
    frame_count = 0
    while True:
        ret, frame = cap.read()
        if not ret:
            break
            
        # Process every 5th frame to speed up (can be adjusted)
        if frame_count % 5 == 0:
            detections = alpr.detect(frame)
            frame = alpr.draw_detections(frame, detections)
        
        out.write(frame)
        frame_count += 1
        
        # Log progress
        if frame_count % 100 == 0:
            logger.info(f"Processed {frame_count}/{total_frames} frames")
    
    # Release resources
    cap.release()
    out.release()

if __name__ == "__main__":
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
