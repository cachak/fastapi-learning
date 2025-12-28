import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.models.database import SessionLocal, engine
from app.models import Base
from app.models.user import User
from app.models.role import Role
from app.models.permission import Permission
from app.schemas.user import UserCreate
from app.schemas.role import RoleCreate
from app.schemas.permission import PermissionCreate
from app.repositories.user_repository import user_repository
from app.repositories.role_repository import role_repository
from app.repositories.permission_repository import permission_repository
from app.utils.security import verify_password

client = TestClient(app)

@pytest.fixture(scope="function")
def db_session():
    # Create a new database session for each test
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
        # Drop all tables after the test
        Base.metadata.drop_all(bind=engine)

@pytest.fixture(scope="function")
def admin_user(db_session: Session):
    # Create admin role
    admin_role = role_repository.create(db_session, obj_in=RoleCreate(name="admin", description="Administrator"))
    
    # Create permissions
    user_read_perm = permission_repository.create(
        db_session, 
        obj_in=PermissionCreate(
            name="user:read", 
            description="Read user information", 
            resource="user", 
            action="read"
        )
    )
    user_delete_perm = permission_repository.create(
        db_session, 
        obj_in=PermissionCreate(
            name="user:delete", 
            description="Delete user", 
            resource="user", 
            action="delete"
        )
    )
    
    # Assign permissions to role
    admin_role.permissions.append(user_read_perm)
    admin_role.permissions.append(user_delete_perm)
    db_session.commit()
    
    # Create admin user
    user_data = UserCreate(
        email="admin@example.com",
        password="password123",
        full_name="Admin User"
    )
    admin_user = user_repository.create(db_session, obj_in=user_data)
    
    # Assign role to user
    admin_user.roles.append(admin_role)
    db_session.commit()
    
    return admin_user

@pytest.fixture(scope="function")
def regular_user(db_session: Session):
    # Create user role
    user_role = role_repository.create(db_session, obj_in=RoleCreate(name="user", description="Regular user"))
    
    # Create user
    user_data = UserCreate(
        email="user@example.com",
        password="password123",
        full_name="Regular User"
    )
    regular_user = user_repository.create(db_session, obj_in=user_data)
    
    # Assign role to user
    regular_user.roles.append(user_role)
    db_session.commit()
    
    return regular_user

def get_auth_headers(email: str, password: str):
    # Login to get the token
    response = client.post(
        "/auth/token",
        data={"username": email, "password": password}
    )
    token = response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}

def test_admin_can_access_admin_endpoints(admin_user):
    headers = get_auth_headers("admin@example.com", "password123")
    
    # Admin should be able to access admin endpoints
    response = client.get("/admin/users/", headers=headers)
    assert response.status_code == 200
    
    # Admin should be able to delete users
    # First create a user to delete
    client.post(
        "/users/",
        json={"email": "to_delete@example.com", "password": "password123", "full_name": "To Delete"},
        headers=headers
    )
    
    response = client.delete("/admin/users/2", headers=headers)
    assert response.status_code == 204

def test_regular_user_cannot_access_admin_endpoints(regular_user):
    headers = get_auth_headers("user@example.com", "password123")
    
    # Regular user should not be able to access admin endpoints
    response = client.get("/admin/users/", headers=headers)
    assert response.status_code == 403
    assert "Permission denied" in response.json()["detail"]
    
    # Regular user should not be able to delete users
    response = client.delete("/admin/users/1", headers=headers)
    assert response.status_code == 403
    assert "Permission denied" in response.json()["detail"]

def test_create_permission(admin_user):
    headers = get_auth_headers("admin@example.com", "password123")
    
    # Admin should be able to create permissions
    response = client.post(
        "/permissions/",
        json={
            "name": "blog:create",
            "description": "Create blog posts",
            "resource": "blog",
            "action": "create"
        },
        headers=headers
    )
    assert response.status_code == 201
    assert response.json()["name"] == "blog:create"
    assert response.json()["resource"] == "blog"
    assert response.json()["action"] == "create"

def test_regular_user_cannot_create_permission(regular_user):
    headers = get_auth_headers("user@example.com", "password123")
    
    # Regular user should not be able to create permissions
    response = client.post(
        "/permissions/",
        json={
            "name": "blog:create",
            "description": "Create blog posts",
            "resource": "blog",
            "action": "create"
        },
        headers=headers
    )
    assert response.status_code == 403
    assert "Permission denied" in response.json()["detail"]