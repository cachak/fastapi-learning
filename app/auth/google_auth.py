from fastapi import APIRouter, Depends, HTTPException, status, Request
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session
from app.core.config import settings
from app.models.database import get_db
from app.models.user import User
from app.repositories.user_repository import user_repository
from app.schemas.user import UserCreate
from app.utils.security import create_access_token
from authlib.integrations.starlette_client import OAuth
from starlette.config import Config
import secrets

router = APIRouter(prefix="/auth/google", tags=["google-auth"])

# Configure OAuth
config = Config(environ={
    "GOOGLE_CLIENT_ID": settings.GOOGLE_CLIENT_ID,
    "GOOGLE_CLIENT_SECRET": settings.GOOGLE_CLIENT_SECRET
})
oauth = OAuth(config)

# Register Google OAuth
oauth.register(
    name='google',
    server_metadata_url='https://accounts.google.com/.well-known/openid-configuration',
    client_kwargs={
        'scope': 'openid email profile'
    }
)

@router.get('/login')
async def google_login(request: Request):
    # Generate a random state for security
    state = secrets.token_urlsafe(16)
    request.session['state'] = state
    
    # Redirect to Google OAuth
    redirect_uri = request.url_for('google_auth_callback')
    return await oauth.google.authorize_redirect(request, redirect_uri, state=state)

@router.get('/callback')
async def google_auth_callback(request: Request, db: Session = Depends(get_db)):
    try:
        # Verify state to prevent CSRF attacks
        state = request.session.pop('state', None)
        if state is None or state != request.query_params.get('state'):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid state parameter"
            )
        
        # Get the token from Google
        token = await oauth.google.authorize_access_token(request)
        
        # Get user info from Google
        user_info = token.get('userinfo')
        if not user_info:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Failed to get user info from Google"
            )
        
        # Check if user already exists in our database
        user = user_repository.get_by_email(db, email=user_info['email'])
        
        # If user doesn't exist, create a new user
        if not user:
            user_data = UserCreate(
                email=user_info['email'],
                password="",  # No password for OAuth users
                full_name=user_info.get('name', ''),
                is_active=True
            )
            user = user_repository.create(db, obj_in=user_data)
        
        # Create access token for our application
        access_token = create_access_token(data={"sub": user.email})
        
        # Redirect to frontend with the token
        # In a real application, you would redirect to your frontend with the token
        return {"access_token": access_token, "token_type": "bearer"}
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Error during Google authentication: {str(e)}"
        )