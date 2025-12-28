from typing import Any, Dict, List, Optional, Union
from sqlalchemy.orm import Session
from app.models.blog import Blog
from app.schemas.blog import BlogCreate, BlogUpdate
from app.repositories.base_repository import CRUDBase

class CRUDBlog(CRUDBase[Blog, BlogCreate, BlogUpdate]):
    def get_by_author(
        self, db: Session, *, author_id: int, skip: int = 0, limit: int = 100
    ) -> List[Blog]:
        return (
            db.query(self.model)
            .filter(Blog.author_id == author_id)
            .offset(skip)
            .limit(limit)
            .all()
        )

blog_repository = CRUDBlog(Blog)