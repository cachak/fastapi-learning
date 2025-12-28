from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from app.models.database import get_db
from app.models.user import User
from app.schemas.permission import Permission, PermissionCreate, PermissionUpdate
from app.repositories.permission_repository import permission_repository
from app.utils.authorization import check_permission

router = APIRouter(prefix="/permissions", tags=["permissions"])

@router.post("/", response_model=Permission, status_code=201)
def create_permission(
    permission: PermissionCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(check_permission)
):
    # Check if permission already exists
    db_permission = permission_repository.get_by_name(db, name=permission.name)
    if db_permission:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Permission already exists"
        )
    return permission_repository.create(db, obj_in=permission)

@router.get("/", response_model=List[Permission])
def get_permissions(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: User = Depends(check_permission)
):
    permissions = permission_repository.get_multi(db, skip=skip, limit=limit)
    return permissions

@router.get("/{permission_id}", response_model=Permission)
def get_permission(
    permission_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(check_permission)
):
    permission = permission_repository.get(db, id=permission_id)
    if not permission:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Permission not found"
        )
    return permission

@router.put("/{permission_id}", response_model=Permission)
def update_permission(
    permission_id: int,
    permission: PermissionUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(check_permission)
):
    db_permission = permission_repository.get(db, id=permission_id)
    if not db_permission:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Permission not found"
        )
    return permission_repository.update(db, db_obj=db_permission, obj_in=permission)

@router.delete("/{permission_id}", status_code=204)
def delete_permission(
    permission_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(check_permission)
):
    permission = permission_repository.get(db, id=permission_id)
    if not permission:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Permission not found"
        )
    permission_repository.remove(db, id=permission_id)