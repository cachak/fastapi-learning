from fastapi import APIRouter, Depends, HTTPException
from typing import List
from app.schemas.user import UserCreate, UserResponse, UserUpdate
from app.repositories.user_repository import UserRepository
from app.utils.dependencies import get_user_repository

router = APIRouter(prefix="/users", tags=["users"])

@router.post("/", response_model=UserResponse, status_code=201)
def create_user(user: UserCreate, repo: UserRepository = Depends(get_user_repository)):
    db_user = repo.get_by_email(user.email)
    if db_user:
        raise HTTPException(status_code=400, detail="Email already registered")
    return repo.create(user)

@router.get("/", response_model=List[UserResponse])
def get_users(skip: int = 0, limit: int = 100, repo: UserRepository = Depends(get_user_repository)):
    users = repo.get_all(skip=skip, limit=limit)
    return users

@router.get("/{user_id}", response_model=UserResponse)
def get_user(user_id: int, repo: UserRepository = Depends(get_user_repository)):
    db_user = repo.get(user_id)
    if db_user is None:
        raise HTTPException(status_code=404, detail="User not found")
    return db_user

@router.put("/{user_id}", response_model=UserResponse)
def update_user(user_id: int, user: UserUpdate, repo: UserRepository = Depends(get_user_repository)):
    db_user = repo.get(user_id)
    if db_user is None:
        raise HTTPException(status_code=404, detail="User not found")
    return repo.update(user_id, user)

@router.delete("/{user_id}", status_code=204)
def delete_user(user_id: int, repo: UserRepository = Depends(get_user_repository)):
    db_user = repo.get(user_id)
    if db_user is None:
        raise HTTPException(status_code=404, detail="User not found")
    repo.delete(user_id)