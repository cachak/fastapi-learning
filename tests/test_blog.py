import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.models.database import SessionLocal, engine
from app.models import Base
from app.models.user import User
from app.models.blog import Blog
from app.schemas.user import UserCreate
from app.schemas.blog import BlogCreate
from app.repositories.user_repository import user_repository
from app.repositories.blog_repository import blog_repository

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
def test_user(db_session: Session):
    user_data = UserCreate(
        email="test@example.com",
        password="password123",
        full_name="Test User"
    )
    return user_repository.create(db_session, obj_in=user_data)

def get_auth_headers(email: str, password: str):
    # Login to get the token
    response = client.post(
        "/auth/token",
        data={"username": email, "password": password}
    )
    token = response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}

def test_create_blog(test_user):
    headers = get_auth_headers("test@example.com", "password123")
    
    response = client.post(
        "/blogs/",
        json={
            "title": "Test Blog",
            "content": "This is a test blog post.",
            "is_published": False
        },
        headers=headers
    )
    assert response.status_code == 201
    blog_data = response.json()
    assert blog_data["title"] == "Test Blog"
    assert blog_data["content"] == "This is a test blog post."
    assert blog_data["is_published"] is False
    assert blog_data["author_id"] == test_user.id

def test_get_blogs(test_user):
    # Create a blog
    headers = get_auth_headers("test@example.com", "password123")
    client.post(
        "/blogs/",
        json={
            "title": "Test Blog",
            "content": "This is a test blog post.",
            "is_published": True
        },
        headers=headers
    )
    
    # Get blogs
    response = client.get("/blogs/")
    assert response.status_code == 200
    blogs = response.json()
    assert len(blogs) == 1
    assert blogs[0]["title"] == "Test Blog"

def test_get_my_blogs(test_user):
    # Create a blog
    headers = get_auth_headers("test@example.com", "password123")
    client.post(
        "/blogs/",
        json={
            "title": "Test Blog",
            "content": "This is a test blog post.",
            "is_published": True
        },
        headers=headers
    )
    
    # Get my blogs
    response = client.get("/blogs/my", headers=headers)
    assert response.status_code == 200
    blogs = response.json()
    assert len(blogs) == 1
    assert blogs[0]["title"] == "Test Blog"

def test_update_blog(test_user):
    # Create a blog
    headers = get_auth_headers("test@example.com", "password123")
    create_response = client.post(
        "/blogs/",
        json={
            "title": "Test Blog",
            "content": "This is a test blog post.",
            "is_published": False
        },
        headers=headers
    )
    blog_id = create_response.json()["id"]
    
    # Update the blog
    response = client.put(
        f"/blogs/{blog_id}",
        json={
            "title": "Updated Blog",
            "content": "This is the updated content.",
            "is_published": True
        },
        headers=headers
    )
    assert response.status_code == 200
    blog_data = response.json()
    assert blog_data["title"] == "Updated Blog"
    assert blog_data["content"] == "This is the updated content."
    assert blog_data["is_published"] is True

def test_delete_blog(test_user):
    # Create a blog
    headers = get_auth_headers("test@example.com", "password123")
    create_response = client.post(
        "/blogs/",
        json={
            "title": "Test Blog",
            "content": "This is a test blog post.",
            "is_published": False
        },
        headers=headers
    )
    blog_id = create_response.json()["id"]
    
    # Delete the blog
    response = client.delete(f"/blogs/{blog_id}", headers=headers)
    assert response.status_code == 204
    
    # Verify the blog is deleted
    response = client.get(f"/blogs/{blog_id}")
    assert response.status_code == 404

def test_publish_blog(test_user):
    # Create a blog
    headers = get_auth_headers("test@example.com", "password123")
    create_response = client.post(
        "/blogs/",
        json={
            "title": "Test Blog",
            "content": "This is a test blog post.",
            "is_published": False
        },
        headers=headers
    )
    blog_id = create_response.json()["id"]
    
    # Publish the blog
    response = client.post(f"/blogs/{blog_id}/publish", headers=headers)
    assert response.status_code == 200
    blog_data = response.json()
    assert blog_data["is_published"] is True