from fastapi import Depends
from sqlalchemy.orm import Session
from app.models.database import get_db
from app.repositories.user_repository import user_repository
from app.repositories.role_repository import role_repository
from app.repositories.blog_repository import blog_repository

def get_user_repository(db: Session = Depends(get_db)):
    return user_repository

def get_role_repository(db: Session = Depends(get_db)):
    return role_repository

def get_blog_repository(db: Session = Depends(get_db)):
    return blog_repository