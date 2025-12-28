from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from app.models.database import get_db
from app.models.user import User
from app.schemas.user import UserResponse
from app.repositories.user_repository import user_repository
from app.utils.authorization import require_permissions, check_permission

router = APIRouter(prefix="/admin", tags=["admin"])

@router.get("/users", response_model=List[UserResponse])
@require_permissions(["user:read"])
def get_all_users(
    skip: int = 0, 
    limit: int = 100, 
    db: Session = Depends(get_db),
    current_user: User = Depends(check_permission)
):
    users = user_repository.get_multi(db, skip=skip, limit=limit)
    return users

@router.delete("/users/{user_id}", status_code=204)
@require_permissions(["user:delete"])
def delete_user(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(check_permission)
):
    user = user_repository.get(db, id=user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    user_repository.remove(db, id=user_id)