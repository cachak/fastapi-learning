import pytest
from unittest.mock import patch, MagicMock
from app.libraries.rest_client import RestClient, ExternalAPIClient

def test_rest_client_get():
    with patch('httpx.Client') as mock_client_class:
        mock_client = MagicMock()
        mock_client_class.return_value = mock_client
        
        # Mock the response
        mock_response = MagicMock()
        mock_response.json.return_value = {"id": 1, "name": "Test User"}
        mock_client.get.return_value = mock_response
        
        client = RestClient("https://api.example.com")
        result = client.get("users/1")
        
        assert result == {"id": 1, "name": "Test User"}
        mock_client.get.assert_called_once_with("https://api.example.com/users/1", params=None)

def test_rest_client_post():
    with patch('httpx.Client') as mock_client_class:
        mock_client = MagicMock()
        mock_client_class.return_value = mock_client
        
        # Mock the response
        mock_response = MagicMock()
        mock_response.json.return_value = {"id": 2, "name": "New User", "email": "new@example.com"}
        mock_client.post.return_value = mock_response
        
        client = RestClient("https://api.example.com")
        result = client.post("users", json_data={"name": "New User", "email": "new@example.com"})
        
        assert result == {"id": 2, "name": "New User", "email": "new@example.com"}
        mock_client.post.assert_called_once_with(
            "https://api.example.com/users",
            data=None,
            json={"name": "New User", "email": "new@example.com"}
        )

def test_external_api_client():
    with patch('httpx.Client') as mock_client_class:
        mock_client = MagicMock()
        mock_client_class.return_value = mock_client
        
        # Mock the response
        mock_response = MagicMock()
        mock_response.json.return_value = {"id": 1, "name": "Test User", "email": "test@example.com"}
        mock_client.get.return_value = mock_response
        
        client = ExternalAPIClient("api_key_123")
        result = client.get_user(1)
        
        assert result == {"id": 1, "name": "Test User", "email": "test@example.com"}
        mock_client.get.assert_called_once_with("https://api.example.com/users/1")
        
        # Verify the headers were set correctly
        mock_client_class.assert_called_once_with(
            base_url="https://api.example.com",
            headers={"Authorization": "Bearer api_key_123"},
            timeout=30.0
        )

def test_external_api_client_context_manager():
    with patch('httpx.Client') as mock_client_class:
        mock_client = MagicMock()
        mock_client_class.return_value = mock_client
        
        # Mock the response
        mock_response = MagicMock()
        mock_response.json.return_value = {"id": 1, "name": "Test User", "email": "test@example.com"}
        mock_client.get.return_value = mock_response
        
        with ExternalAPIClient("api_key_123") as client:
            result = client.get_user(1)
        
        assert result == {"id": 1, "name": "Test User", "email": "test@example.com"}
        mock_client.get.assert_called_once_with("https://api.example.com/users/1")
        mock_client.close.assert_called_once()