from fastapi.testclient import TestClient
from app.main import app
from app.models.user import User
from app.models.database import SessionLocal

client = TestClient(app)

def setup_function():
    # Setup database for testing
    db = SessionLocal()
    # Clean up any existing data
    db.query(User).delete()
    db.commit()
    db.close()

def test_create_user():
    response = client.post(
        "/users/",
        json={"email": "test@example.com", "password": "password123", "full_name": "Test User"}
    )
    assert response.status_code == 201
    assert response.json()["email"] == "test@example.com"
    assert response.json()["full_name"] == "Test User"

def test_get_users():
    # First create a user
    client.post(
        "/users/",
        json={"email": "test@example.com", "password": "password123", "full_name": "Test User"}
    )
    
    # Then get users
    response = client.get("/users/")
    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["email"] == "test@example.com"

def test_get_user():
    # First create a user
    create_response = client.post(
        "/users/",
        json={"email": "test@example.com", "password": "password123", "full_name": "Test User"}
    )
    user_id = create_response.json()["id"]
    
    # Then get the user
    response = client.get(f"/users/{user_id}")
    assert response.status_code == 200
    assert response.json()["id"] == user_id
    assert response.json()["email"] == "test@example.com"

def test_update_user():
    # First create a user
    create_response = client.post(
        "/users/",
        json={"email": "test@example.com", "password": "password123", "full_name": "Test User"}
    )
    user_id = create_response.json()["id"]
    
    # Then update the user
    response = client.put(
        f"/users/{user_id}",
        json={"full_name": "Updated User"}
    )
    assert response.status_code == 200
    assert response.json()["full_name"] == "Updated User"

def test_delete_user():
    # First create a user
    create_response = client.post(
        "/users/",
        json={"email": "test@example.com", "password": "password123", "full_name": "Test User"}
    )
    user_id = create_response.json()["id"]
    
    # Then delete the user
    response = client.delete(f"/users/{user_id}")
    assert response.status_code == 204
    
    # Verify user is deleted
    response = client.get(f"/users/{user_id}")
    assert response.status_code == 404