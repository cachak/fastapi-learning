import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.models.database import SessionLocal, engine
from app.models import Base
from app.models.user import User
from app.schemas.user import UserCreate
from app.repositories.user_repository import user_repository
from app.utils.security import verify_password, create_access_token
from jose import jwt
from app.core.config import settings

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

def test_login_success(test_user):
    response = client.post(
        "/auth/token",
        data={"username": "test@example.com", "password": "password123"}
    )
    assert response.status_code == 200
    token_data = response.json()
    assert "access_token" in token_data
    assert token_data["token_type"] == "bearer"
    
    # Verify the token
    payload = jwt.decode(token_data["access_token"], settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
    assert payload["sub"] == "test@example.com"

def test_login_invalid_credentials():
    response = client.post(
        "/auth/token",
        data={"username": "test@example.com", "password": "wrongpassword"}
    )
    assert response.status_code == 401
    assert response.json()["detail"] == "Incorrect username or password"

def test_get_current_user(test_user):
    # First login to get the token
    login_response = client.post(
        "/auth/token",
        data={"username": "test@example.com", "password": "password123"}
    )
    token = login_response.json()["access_token"]
    
    # Then use the token to get the current user
    response = client.get(
        "/auth/me",
        headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 200
    user_data = response.json()
    assert user_data["email"] == "test@example.com"
    assert user_data["full_name"] == "Test User"

def test_get_current_user_invalid_token():
    response = client.get(
        "/auth/me",
        headers={"Authorization": "Bearer invalid_token"}
    )
    assert response.status_code == 401
    assert response.json()["detail"] == "Could not validate credentials"

def test_password_hashing():
    password = "password123"
    hashed_password = get_password_hash(password)
    assert verify_password(password, hashed_password) is True
    assert verify_password("wrongpassword", hashed_password) is False

def test_create_access_token():
    email = "test@example.com"
    token = create_access_token(data={"sub": email})
    payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
    assert payload["sub"] == email
    assert "exp" in payload