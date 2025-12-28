from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional
from app.models.database import get_db
from app.models.user import User
from app.schemas.blog import Blog, BlogCreate, BlogUpdate, BlogWithAuthor
from app.repositories.blog_repository import blog_repository
from app.utils.authorization import check_permission

router = APIRouter(prefix="/blogs", tags=["blogs"])

@router.post("/", response_model=Blog, status_code=201)
def create_blog(
    blog: BlogCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(check_permission)
):
    # Create blog with current user as author
    blog_data = blog.dict()
    blog_data["author_id"] = current_user.id
    return blog_repository.create(db, obj_in=blog_data)

@router.get("/", response_model=List[Blog])
def get_blogs(
    skip: int = 0,
    limit: int = 100,
    published_only: bool = True,
    db: Session = Depends(get_db)
):
    if published_only:
        # Get only published blogs
        blogs = db.query(blog_repository.model).filter(
            blog_repository.model.is_published == True
        ).offset(skip).limit(limit).all()
    else:
        # Get all blogs
        blogs = blog_repository.get_multi(db, skip=skip, limit=limit)
    return blogs

@router.get("/my", response_model=List[Blog])
def get_my_blogs(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: User = Depends(check_permission)
):
    blogs = blog_repository.get_by_author(
        db, author_id=current_user.id, skip=skip, limit=limit
    )
    return blogs

@router.get("/{blog_id}", response_model=BlogWithAuthor)
def get_blog(
    blog_id: int,
    db: Session = Depends(get_db)
):
    blog = blog_repository.get(db, id=blog_id)
    if not blog:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Blog not found"
        )
    
    # Check if blog is published or if the user is the author
    if not blog.is_published:
        # In a real application, you would check if the current user is the author
        # For simplicity, we'll just return a 404 for unpublished blogs
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Blog not found"
        )
    
    # Get author information
    author = {
        "id": blog.author.id,
        "email": blog.author.email,
        "full_name": blog.author.full_name
    }
    
    # Create response with author
    blog_dict = {
        "id": blog.id,
        "title": blog.title,
        "content": blog.content,
        "is_published": blog.is_published,
        "author_id": blog.author_id,
        "created_at": blog.created_at,
        "updated_at": blog.updated_at,
        "author": author
    }
    
    return blog_dict

@router.put("/{blog_id}", response_model=Blog)
def update_blog(
    blog_id: int,
    blog: BlogUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(check_permission)
):
    db_blog = blog_repository.get(db, id=blog_id)
    if not db_blog:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Blog not found"
        )
    
    # Check if the current user is the author
    if db_blog.author_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to update this blog"
        )
    
    return blog_repository.update(db, db_obj=db_blog, obj_in=blog)

@router.delete("/{blog_id}", status_code=204)
def delete_blog(
    blog_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(check_permission)
):
    db_blog = blog_repository.get(db, id=blog_id)
    if not db_blog:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Blog not found"
        )
    
    # Check if the current user is the author
    if db_blog.author_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to delete this blog"
        )
    
    blog_repository.remove(db, id=blog_id)

@router.post("/{blog_id}/publish", response_model=Blog)
def publish_blog(
    blog_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(check_permission)
):
    db_blog = blog_repository.get(db, id=blog_id)
    if not db_blog:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Blog not found"
        )
    
    # Check if the current user is the author
    if db_blog.author_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to publish this blog"
        )
    
    # Update blog to published
    blog_update = {"is_published": True}
    return blog_repository.update(db, db_obj=db_blog, obj_in=blog_update)