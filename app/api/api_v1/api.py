from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from fastapi.responses import JSONResponse, FileResponse
from typing import List, Optional
import os
import cv2
import numpy as np
from datetime import datetime

from app.core.security import get_current_active_user, User
from app.core.alpr import ALPR
from app.core.config import settings

# Initialize router
api_router = APIRouter()

# Initialize ALPR
alpr = ALPR(use_gpu=settings.USE_GPU)

@api_router.post("/process-image/", response_model=dict)
async def process_image(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_active_user)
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
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        result_filename = f"result_{timestamp}_{file.filename}"
        result_path = os.path.join(settings.RESULT_FOLDER, result_filename)
        cv2.imwrite(result_path, result_image)
        
        return {
            "status": "success",
            "detections": detections,
            "result_url": f"/static/results/{result_filename}"
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@api_router.post("/process-video/", response_model=dict)
async def process_video(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_active_user)
):
    """Process a video for license plate and vehicle detection."""
    try:
        # Save uploaded video
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        video_filename = f"video_{timestamp}_{file.filename}"
        video_path = os.path.join(settings.UPLOAD_FOLDER, video_filename)
        
        with open(video_path, "wb") as buffer:
            buffer.write(await file.read())
        
        # Process video
        result_filename = f"result_{timestamp}_{os.path.splitext(file.filename)[0]}.mp4"
        result_path = os.path.join(settings.RESULT_FOLDER, result_filename)
        
        # This would be replaced with actual video processing
        # For now, we'll just return a success message
        return {
            "status": "processing",
            "message": "Video processing started",
            "result_url": f"/static/results/{result_filename}"
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@api_router.get("/detections/", response_model=List[dict])
async def get_detections(
    limit: int = 10,
    offset: int = 0,
    current_user: User = Depends(get_current_active_user)
):
    """Get list of all detections (paginated)."""
    # In a real application, this would query a database
    # For now, return an empty list
    return []

@api_router.get("/detections/{detection_id}", response_model=dict)
async def get_detection(
    detection_id: int,
    current_user: User = Depends(get_current_active_user)
):
    """Get details of a specific detection."""
    # In a real application, this would query a database
    # For now, return a 404
    raise HTTPException(status_code=404, detail="Detection not found")

@api_router.get("/stats/", response_model=dict)
async def get_statistics(
    current_user: User = Depends(get_current_active_user)
):
    """Get statistics about detections."""
    # In a real application, this would calculate statistics from the database
    return {
        "total_detections": 0,
        "detections_today": 0,
        "vehicles_by_type": {},
        "detections_over_time": {}
    }
