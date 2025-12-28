import pytest
import os
import tempfile
from fastapi.testclient import TestClient
from app.main import app
from app.models.database import SessionLocal, engine
from app.models import Base
from app.models.user import User
from app.schemas.user import UserCreate
from app.repositories.user_repository import user_repository

client = TestClient(app)

@pytest.fixture(scope="function")
def db_session():
    # Create a new database session for each test
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
        # Drop all tables after the test
        Base.metadata.drop_all(bind=engine)

@pytest.fixture(scope="function")
def test_user(db_session: Session):
    user_data = UserCreate(
        email="test@example.com",
        password="password123",
        full_name="Test User"
    )
    return user_repository.create(db_session, obj_in=user_data)

def get_auth_headers(email: str, password: str):
    # Login to get the token
    response = client.post(
        "/auth/token",
        data={"username": email, "password": password}
    )
    token = response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}

def test_upload_file(test_user):
    headers = get_auth_headers("test@example.com", "password123")
    
    # Create a temporary file
    with tempfile.NamedTemporaryFile(delete=False) as tmp:
        tmp.write(b"This is a test file.")
        tmp_path = tmp.name
    
    try:
        # Upload the file
        with open(tmp_path, "rb") as f:
            response = client.post(
                "/upload/file",
                files={"file": ("test.txt", f, "text/plain")},
                headers=headers
            )
        
        assert response.status_code == 200
        file_data = response.json()
        assert file_data["filename"] == "test.txt"
        assert file_data["content_type"] == "text/plain"
        assert "unique_filename" in file_data
        assert "size" in file_data
        
        # Get the file
        unique_filename = file_data["unique_filename"]
        response = client.get(f"/upload/file/{unique_filename}")
        assert response.status_code == 200
        assert response.content == b"This is a test file."
        
        # Delete the file
        response = client.delete(f"/upload/file/{unique_filename}", headers=headers)
        assert response.status_code == 200
        assert response.json()["detail"] == "File deleted successfully"
        
        # Verify the file is deleted
        response = client.get(f"/upload/file/{unique_filename}")
        assert response.status_code == 404
    finally:
        # Clean up the temporary file
        os.unlink(tmp_path)

def test_upload_image(test_user):
    headers = get_auth_headers("test@example.com", "password123")
    
    # Create a temporary image file
    with tempfile.NamedTemporaryFile(suffix=".jpg", delete=False) as tmp:
        # Write a minimal JPEG header
        tmp.write(b"\xff\xd8\xff\xe0\x00\x10JFIF\x00\x01\x01\x01\x00H\x00H\x00\x00\xff\xdb\x00C\x00")
        tmp_path = tmp.name
    
    try:
        # Upload the image
        with open(tmp_path, "rb") as f:
            response = client.post(
                "/upload/image",
                files={"file": ("test.jpg", f, "image/jpeg")},
                headers=headers
            )
        
        assert response.status_code == 200
        file_data = response.json()
        assert file_data["filename"] == "test.jpg"
        assert file_data["content_type"] == "image/jpeg"
        assert "unique_filename" in file_data
        assert "size" in file_data
        assert "url" in file_data
    finally:
        # Clean up the temporary file
        os.unlink(tmp_path)

def test_upload_non_image_file(test_user):
    headers = get_auth_headers("test@example.com", "password123")
    
    # Create a temporary text file
    with tempfile.NamedTemporaryFile(suffix=".txt", delete=False) as tmp:
        tmp.write(b"This is not an image.")
        tmp_path = tmp.name
    
    try:
        # Try to upload the text file as an image
        with open(tmp_path, "rb") as f:
            response = client.post(
                "/upload/image",
                files={"file": ("test.txt", f, "text/plain")},
                headers=headers
            )
        
        assert response.status_code == 400
        assert response.json()["detail"] == "File is not an image"
    finally:
        # Clean up the temporary file
        os.unlink(tmp_path)

def test_upload_no_file(test_user):
    headers = get_auth_headers("test@example.com", "password123")
    
    # Try to upload without a file
    response = client.post("/upload/file", headers=headers)
    assert response.status_code == 422  # Validation error

def test_get_nonexistent_file():
    # Try to get a file that doesn't exist
    response = client.get("/upload/file/nonexistent_file.txt")
    assert response.status_code == 404
    assert response.json()["detail"] == "File not found"

def test_delete_nonexistent_file(test_user):
    headers = get_auth_headers("test@example.com", "password123")
    
    # Try to delete a file that doesn't exist
    response = client.delete("/upload/file/nonexistent_file.txt", headers=headers)
    assert response.status_code == 404
    assert response.json()["detail"] == "File not found"