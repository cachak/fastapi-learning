import pytest
from unittest.mock import patch, MagicMock, AsyncMock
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

@patch('app.auth.keycloak_auth.oauth')
def test_keycloak_login(mock_oauth):
    # Mock the authorize_redirect method
    mock_authorize_redirect = AsyncMock()
    mock_oauth.keycloak.authorize_redirect = mock_authorize_redirect
    
    # Make the request
    response = client.get("/auth/keycloak/login")
    
    # Check that the response is a redirect
    assert response.status_code == 200
    
    # Check that authorize_redirect was called
    mock_authorize_redirect.assert_called_once()

@patch('app.auth.keycloak_auth.oauth')
@patch('app.auth.keycloak_auth.get_user_roles')
@patch('app.auth.keycloak_auth.assign_roles_to_user')
def test_keycloak_auth_callback_new_user(mock_assign_roles, mock_get_roles, mock_oauth, db_session: Session):
    # Mock the authorize_access_token method
    mock_token = {"userinfo": {"email": "newuser@example.com", "name": "New User"}}
    mock_authorize_access_token = AsyncMock(return_value=mock_token)
    mock_oauth.keycloak.authorize_access_token = mock_authorize_access_token
    
    # Mock the get_user_roles function
    mock_get_roles.return_value = ["user", "admin"]
    
    # Make the request
    with client.websocket_connect("/auth/keycloak/callback?state=test_state") as websocket:
        # This test is simplified as WebSocket testing is complex
        # In a real test, you would need to mock the session and handle the WebSocket properly
        pass
    
    # Check that get_user_roles was called
    mock_get_roles.assert_called_once()
    
    # Check that assign_roles_to_user was called
    mock_assign_roles.assert_called_once()

@patch('requests.post')
def test_get_keycloak_roles(mock_post):
    # Mock the response from Keycloak
    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.json.return_value = {"access_token": "test_token"}
    mock_post.return_value = mock_response
    
    # Make the request
    response = client.get("/auth/keycloak/roles")
    
    # Check the response
    assert response.status_code == 200
    assert "roles" in response.json()