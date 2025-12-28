import pytest
from sqlalchemy.orm import Session
from app.models.database import SessionLocal, engine
from app.models import Base
from app.repositories.user_repository import user_repository
from app.schemas.user import UserCreate, UserUpdate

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

def test_create_user(db_session: Session):
    user_data = UserCreate(
        email="test@example.com",
        password="password123",
        full_name="Test User"
    )
    user = user_repository.create(db_session, obj_in=user_data)
    assert user.email == "test@example.com"
    assert user.full_name == "Test User"
    assert user.is_active is True
    assert user.hashed_password is not None
    assert user.hashed_password != "password123"  # Password should be hashed

def test_get_user_by_email(db_session: Session):
    user_data = UserCreate(
        email="test@example.com",
        password="password123",
        full_name="Test User"
    )
    user_repository.create(db_session, obj_in=user_data)
    
    user = user_repository.get_by_email(db_session, email="test@example.com")
    assert user is not None
    assert user.email == "test@example.com"
    assert user.full_name == "Test User"

def test_authenticate_user(db_session: Session):
    user_data = UserCreate(
        email="test@example.com",
        password="password123",
        full_name="Test User"
    )
    user_repository.create(db_session, obj_in=user_data)
    
    # Test correct credentials
    user = user_repository.authenticate(db_session, email="test@example.com", password="password123")
    assert user is not None
    assert user.email == "test@example.com"
    
    # Test incorrect password
    user = user_repository.authenticate(db_session, email="test@example.com", password="wrongpassword")
    assert user is None
    
    # Test non-existent user
    user = user_repository.authenticate(db_session, email="nonexistent@example.com", password="password123")
    assert user is None

def test_update_user(db_session: Session):
    user_data = UserCreate(
        email="test@example.com",
        password="password123",
        full_name="Test User"
    )
    user = user_repository.create(db_session, obj_in=user_data)
    
    update_data = UserUpdate(full_name="Updated User")
    updated_user = user_repository.update(db_session, db_obj=user, obj_in=update_data)
    assert updated_user.full_name == "Updated User"
    
    # Test password update
    password_update = UserUpdate(password="newpassword123")
    updated_user = user_repository.update(db_session, db_obj=user, obj_in=password_update)
    assert updated_user.hashed_password != user.hashed_password
    
    # Verify new password works
    authenticated_user = user_repository.authenticate(db_session, email="test@example.com", password="newpassword123")
    assert authenticated_user is not None