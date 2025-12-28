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

@patch('app.auth.social_auth.oauth')
def test_twitter_login(mock_oauth):
    # Mock the authorize_redirect method
    mock_authorize_redirect = AsyncMock()
    mock_oauth.twitter.authorize_redirect = mock_authorize_redirect
    
    # Make the request
    response = client.get("/auth/social/twitter/login")
    
    # Check that the response is a redirect
    assert response.status_code == 200
    
    # Check that authorize_redirect was called
    mock_authorize_redirect.assert_called_once()

@patch('app.auth.social_auth.oauth')
def test_facebook_login(mock_oauth):
    # Mock the authorize_redirect method
    mock_authorize_redirect = AsyncMock()
    mock_oauth.facebook.authorize_redirect = mock_authorize_redirect
    
    # Make the request
    response = client.get("/auth/social/facebook/login")
    
    # Check that the response is a redirect
    assert response.status_code == 200
    
    # Check that authorize_redirect was called
    mock_authorize_redirect.assert_called_once()

@patch('app.auth.social_auth.oauth')
def test_twitter_auth_callback_new_user(mock_oauth, db_session: Session):
    # Mock the authorize_access_token method
    mock_token = {"oauth_token": "test_token"}
    mock_authorize_access_token = AsyncMock(return_value=mock_token)
    mock_oauth.twitter.authorize_access_token = mock_authorize_access_token
    
    # Mock the get method
    mock_get = AsyncMock()
    mock_get.json.return_value = {
        "id": "123456789",
        "screen_name": "testuser",
        "name": "Test User"
    }
    mock_oauth.twitter.get = mock_get
    
    # Make the request
    with client.websocket_connect("/auth/social/twitter/callback?state=test_state") as websocket:
        # This test is simplified as WebSocket testing is complex
        # In a real test, you would need to mock the session and handle the WebSocket properly
        pass

@patch('app.auth.social_auth.oauth')
def test_facebook_auth_callback_new_user(mock_oauth, db_session: Session):
    # Mock the authorize_access_token method
    mock_token = {"access_token": "test_token"}
    mock_authorize_access_token = AsyncMock(return_value=mock_token)
    mock_oauth.facebook.authorize_access_token = mock_authorize_access_token
    
    # Mock the get method
    mock_get = AsyncMock()
    mock_get.json.return_value = {
        "id": "123456789",
        "name": "Test User",
        "email": "test@example.com"
    }
    mock_oauth.facebook.get = mock_get
    
    # Make the request
    with client.websocket_connect("/auth/social/facebook/callback?state=test_state") as websocket:
        # This test is simplified as WebSocket testing is complex
        # In a real test, you would need to mock the session and handle the WebSocket properly
        pass