import pytest
from fastapi.testclient import TestClient
from app.main import app

# Test with a sample image
def test_detect_image(test_app, test_image):
    """Test license plate detection on a sample image using the API endpoint."""
    # Create a file-like object in memory
    files = {'file': ('test.jpg', test_image, 'image/jpeg')}
    
    # Make request to the API
    response = test_app.post("/detect/image/", files=files)
    
    # Check response
    assert response.status_code == 200
    result = response.json()
    assert 'detections' in result
    assert isinstance(result['detections'], list)

# Test with invalid input
def test_invalid_image_input(test_app):
    """Test the API with invalid image input."""
    # Send request without a file
    response = test_app.post("/detect/image/")
    assert response.status_code == 422  # Validation error
