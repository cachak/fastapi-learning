# app/schemas/user.py
from pydantic import BaseModel, EmailStr
from typing import Optional
from datetime import datetime

# Base Schema untuk User
class UserBase(BaseModel):
    email: EmailStr
    full_name: Optional[str] = None
    is_active: bool = True

# Schema untuk membuat user (input)
class UserCreate(UserBase):
    password: str

# Schema untuk update user (input)
class UserUpdate(UserBase):
    password: Optional[str] = None

# Schema untuk output data user
class User(UserBase):
    id: int
    created_at: datetime

    class Config:
        orm_mode = True # Memungkinkan pembuatan model dari ORM objects