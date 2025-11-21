import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.main import app
from app.database import get_db, Base
from app.models.database_models import User, Issue
from app.core.config import settings
import io
from PIL import Image

# Create test database
SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def override_get_db():
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db

client = TestClient(app)

@pytest.fixture(scope="module")
def setup_database():
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)

@pytest.fixture
def auth_headers(setup_database):
    # Register and login user
    client.post("/auth/register", json={
        "email": "test@example.com",
        "password": "testpassword123",
        "role": "resident"
    })
    
    login_response = client.post("/auth/login", data={
        "username": "test@example.com",
        "password": "testpassword123"
    })
    token = login_response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}

def create_test_image():
    """Create a test image file"""
    img = Image.new('RGB', (100, 100), color='red')
    img_byte_arr = io.BytesIO()
    img.save(img_byte_arr, format='JPEG')
    img_byte_arr.seek(0)
    return img_byte_arr

def test_create_issue(auth_headers, setup_database):
    # Create test image
    test_image = create_test_image()
    
    response = client.post("/issues/", 
        files={"image": ("test.jpg", test_image, "image/jpeg")},
        data={
            "issue_type": "pothole",
            "description": "Test pothole",
            "latitude": "40.7128",
            "longitude": "-74.0060"
        },
        headers=auth_headers
    )
    
    assert response.status_code == 200
    data = response.json()
    assert data["issue_type"] == "pothole"
    assert data["description"] == "Test pothole"
    assert data["latitude"] == 40.7128
    assert data["longitude"] == -74.0060
    assert data["status"] == "pending"

def test_get_issues(auth_headers, setup_database):
    response = client.get("/issues/", headers=auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)

def test_get_issue_by_id(auth_headers, setup_database):
    # First create an issue
    test_image = create_test_image()
    create_response = client.post("/issues/", 
        files={"image": ("test.jpg", test_image, "image/jpeg")},
        data={
            "issue_type": "pothole",
            "description": "Test pothole",
            "latitude": "40.7128",
            "longitude": "-74.0060"
        },
        headers=auth_headers
    )
    issue_id = create_response.json()["id"]
    
    # Get the issue
    response = client.get(f"/issues/{issue_id}", headers=auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == issue_id

def test_update_issue_status(auth_headers, setup_database):
    # Create city worker user
    client.post("/auth/register", json={
        "email": "worker@example.com",
        "password": "testpassword123",
        "role": "city_worker"
    })
    
    worker_login = client.post("/auth/login", data={
        "username": "worker@example.com",
        "password": "testpassword123"
    })
    worker_token = worker_login.json()["access_token"]
    worker_headers = {"Authorization": f"Bearer {worker_token}"}
    
    # Create an issue
    test_image = create_test_image()
    create_response = client.post("/issues/", 
        files={"image": ("test.jpg", test_image, "image/jpeg")},
        data={
            "issue_type": "pothole",
            "description": "Test pothole",
            "latitude": "40.7128",
            "longitude": "-74.0060"
        },
        headers=auth_headers
    )
    issue_id = create_response.json()["id"]
    
    # Update status as city worker
    response = client.patch(f"/issues/{issue_id}", 
        json={"status": "verified"},
        headers=worker_headers
    )
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "verified"

