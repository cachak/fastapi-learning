from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import Dict, Any, List, Optional
from app.models.database import get_db
from app.models.user import User
from app.libraries.rest_client import ExternalAPIClient
from app.utils.authorization import check_permission

router = APIRouter(prefix="/external-api", tags=["external-api"])

@router.get("/users/{user_id}")
def get_external_user(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(check_permission)
):
    try:
        with ExternalAPIClient() as client:
            user = client.get_user(user_id)
            return user
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error fetching user from external API: {str(e)}"
        )

@router.post("/users")
def create_external_user(
    user_data: Dict[str, Any],
    db: Session = Depends(get_db),
    current_user: User = Depends(check_permission)
):
    try:
        with ExternalAPIClient() as client:
            user = client.create_user(user_data)
            return user
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error creating user in external API: {str(e)}"
        )

@router.put("/users/{user_id}")
def update_external_user(
    user_id: int,
    user_data: Dict[str, Any],
    db: Session = Depends(get_db),
    current_user: User = Depends(check_permission)
):
    try:
        with ExternalAPIClient() as client:
            user = client.update_user(user_id, user_data)
            return user
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error updating user in external API: {str(e)}"
        )

@router.delete("/users/{user_id}")
def delete_external_user(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(check_permission)
):
    try:
        with ExternalAPIClient() as client:
            result = client.delete_user(user_id)
            return result
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error deleting user in external API: {str(e)}"
        )

@router.get("/products")
def get_external_products(
    skip: int = 0,
    limit: int = 100,
    category: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(check_permission)
):
    try:
        params = {"skip": skip, "limit": limit}
        if category:
            params["category"] = category
            
        with ExternalAPIClient() as client:
            products = client.get_products(params=params)
            return products
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error fetching products from external API: {str(e)}"
        )

@router.post("/orders")
def create_external_order(
    order_data: Dict[str, Any],
    db: Session = Depends(get_db),
    current_user: User = Depends(check_permission)
):
    try:
        with ExternalAPIClient() as client:
            order = client.create_order(order_data)
            return order
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error creating order in external API: {str(e)}"
        )