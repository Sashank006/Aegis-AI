import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.main import app
from app.database import get_db, Base
from app.models.database_models import User
from app.core.config import settings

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

def test_register_user(setup_database):
    response = client.post("/auth/register", json={
        "email": "test@example.com",
        "password": "testpassword123",
        "role": "resident"
    })
    assert response.status_code == 200
    data = response.json()
    assert data["email"] == "test@example.com"
    assert data["role"] == "resident"
    assert "id" in data

def test_register_duplicate_email(setup_database):
    # Register first user
    client.post("/auth/register", json={
        "email": "duplicate@example.com",
        "password": "testpassword123",
        "role": "resident"
    })
    
    # Try to register with same email
    response = client.post("/auth/register", json={
        "email": "duplicate@example.com",
        "password": "testpassword123",
        "role": "resident"
    })
    assert response.status_code == 400

def test_login_success(setup_database):
    # Register user first
    client.post("/auth/register", json={
        "email": "login@example.com",
        "password": "testpassword123",
        "role": "resident"
    })
    
    # Login
    response = client.post("/auth/login", data={
        "username": "login@example.com",
        "password": "testpassword123"
    })
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"

def test_login_invalid_credentials(setup_database):
    response = client.post("/auth/login", data={
        "username": "nonexistent@example.com",
        "password": "wrongpassword"
    })
    assert response.status_code == 401

def test_get_current_user(setup_database):
    # Register and login
    client.post("/auth/register", json={
        "email": "current@example.com",
        "password": "testpassword123",
        "role": "resident"
    })
    
    login_response = client.post("/auth/login", data={
        "username": "current@example.com",
        "password": "testpassword123"
    })
    token = login_response.json()["access_token"]
    
    # Get current user
    response = client.get("/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 200
    data = response.json()
    assert data["email"] == "current@example.com"

