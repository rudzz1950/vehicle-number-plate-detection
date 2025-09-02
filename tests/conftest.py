import pytest
from fastapi.testclient import TestClient
from unittest.mock import MagicMock
from app.main import app
from app.core.security import get_current_user

# Mock user for testing
mock_user = MagicMock()
mock_user.username = "testuser"
mock_user.disabled = False

# Override the dependency in the app
app.dependency_overrides[get_current_user] = lambda: mock_user

@pytest.fixture
def test_app():
    """Create a test client for the FastAPI application."""
    with TestClient(app) as test_client:
        yield test_client

@pytest.fixture
def test_image():
    """Create a test image for testing."""
    # Create a simple test image with a white rectangle (simulating a license plate)
    import cv2
    import numpy as np
    test_img = np.zeros((100, 200, 3), dtype=np.uint8)
    cv2.rectangle(test_img, (50, 30), (150, 70), (255, 255, 255), -1)
    
    # Convert image to bytes
    _, img_encoded = cv2.imencode('.jpg', test_img)
    return img_encoded.tobytes()
