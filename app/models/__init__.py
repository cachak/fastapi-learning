# app/models/__init__.py

# Impor Base dari file database
from .database import Base

# Impor semua model yang Anda buat
from .base import BaseModel
from .user import User
from .role import Role
from .blog import Blog
from .permission import Permission

# Daftarkan semua yang akan diekspor saat ada import dari 'app.models'
__all__ = ["Base", "BaseModel", "User", "Role", "Blog", "Permission"]