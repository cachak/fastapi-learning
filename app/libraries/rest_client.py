import httpx
from typing import Dict, Any, Optional, List
import json
from app.core.config import settings

class RestClient:
    def __init__(self, base_url: str, headers: Optional[Dict[str, str]] = None, timeout: float = 30.0):
        self.base_url = base_url.rstrip('/')
        self.headers = headers or {}
        self.timeout = timeout
        self.client = httpx.Client(headers=self.headers, timeout=timeout)

    def get(self, endpoint: str, params: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        url = f"{self.base_url}/{endpoint.lstrip('/')}"
        response = self.client.get(url, params=params)
        response.raise_for_status()
        return response.json()

    def post(self, endpoint: str, data: Optional[Dict[str, Any]] = None, json_data: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        url = f"{self.base_url}/{endpoint.lstrip('/')}"
        response = self.client.post(url, data=data, json=json_data)
        response.raise_for_status()
        return response.json()

    def put(self, endpoint: str, data: Optional[Dict[str, Any]] = None, json_data: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        url = f"{self.base_url}/{endpoint.lstrip('/')}"
        response = self.client.put(url, data=data, json=json_data)
        response.raise_for_status()
        return response.json()

    def delete(self, endpoint: str) -> Dict[str, Any]:
        url = f"{self.base_url}/{endpoint.lstrip('/')}"
        response = self.client.delete(url)
        response.raise_for_status()
        return response.json()

    def close(self):
        self.client.close()

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()

# Example usage
class ExternalAPIClient(RestClient):
    def __init__(self, api_key: str = None):
        headers = {}
        if api_key:
            headers["Authorization"] = f"Bearer {api_key}"
        
        super().__init__(
            base_url=settings.EXTERNAL_API_BASE_URL or "https://api.example.com",
            headers=headers
        )

    def get_user(self, user_id: int) -> Dict[str, Any]:
        return self.get(f"users/{user_id}")

    def create_user(self, user_data: Dict[str, Any]) -> Dict[str, Any]:
        return self.post("users", json_data=user_data)

    def update_user(self, user_id: int, user_data: Dict[str, Any]) -> Dict[str, Any]:
        return self.put(f"users/{user_id}", json_data=user_data)

    def delete_user(self, user_id: int) -> Dict[str, Any]:
        return self.delete(f"users/{user_id}")

    def get_products(self, params: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        return self.get("products", params=params)

    def create_order(self, order_data: Dict[str, Any]) -> Dict[str, Any]:
        return self.post("orders", json_data=order_data)