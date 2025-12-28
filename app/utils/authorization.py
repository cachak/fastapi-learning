from functools import wraps
from typing import Callable, List, Optional
from fastapi import HTTPException, status, Depends
from sqlalchemy.orm import Session
from app.models.database import get_db
from app.models.user import User
from app.models.permission import Permission
from app.auth.auth import get_current_active_user

def require_permissions(required_permissions: List[str]):
    """
    Decorator to check if the current user has the required permissions.
    
    Args:
        required_permissions: List of permission names required to access the resource.
    """
    def decorator(func: Callable):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            # Get the current user from the dependencies
            current_user: User = kwargs.get('current_user')
            if not current_user:
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Not authenticated",
                )
            
            # Check if user has the required permissions
            user_permissions = []
            for role in current_user.roles:
                for permission in role.permissions:
                    user_permissions.append(f"{permission.resource}:{permission.action}")
            
            # Check if all required permissions are in user permissions
            for permission in required_permissions:
                if permission not in user_permissions:
                    raise HTTPException(
                        status_code=status.HTTP_403_FORBIDDEN,
                        detail=f"Permission denied: {permission} required",
                    )
            
            # If all checks pass, call the original function
            return await func(*args, **kwargs)
        return wrapper
    return decorator

def check_permission(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
    required_permission: Optional[str] = None
):
    """
    Dependency to check if the current user has a specific permission.
    
    Args:
        current_user: The current authenticated user.
        db: Database session.
        required_permission: The permission to check (format: "resource:action").
    
    Returns:
        The current user if they have the required permission.
    
    Raises:
        HTTPException: If the user doesn't have the required permission.
    """
    if not required_permission:
        return current_user
    
    # Get user permissions
    user_permissions = []
    for role in current_user.roles:
        for permission in role.permissions:
            user_permissions.append(f"{permission.resource}:{permission.action}")
    
    # Check if the required permission is in user permissions
    if required_permission not in user_permissions:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=f"Permission denied: {required_permission} required",
        )
    
    return current_user