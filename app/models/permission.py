from sqlalchemy import Column, String, Integer, ForeignKey, Table
from sqlalchemy.orm import relationship
from app.models.base import BaseModel

# Association table for many-to-many relationship between roles and permissions
role_permission = Table(
    'role_permission',
    BaseModel.metadata,
    Column('role_id', Integer, ForeignKey('roles.id'), primary_key=True),
    Column('permission_id', Integer, ForeignKey('permissions.id'), primary_key=True)
)

class Permission(BaseModel):
    __tablename__ = "permissions"
    
    name = Column(String, unique=True, index=True, nullable=False)
    description = Column(String)
    resource = Column(String, nullable=False)  # e.g., "user", "blog", "product"
    action = Column(String, nullable=False)    # e.g., "create", "read", "update", "delete"
    
    # Many-to-many relationship with Role
    roles = relationship("Role", secondary=role_permission, back_populates="permissions")