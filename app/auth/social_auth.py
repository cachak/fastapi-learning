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

router = APIRouter(prefix="/auth/social", tags=["social-auth"])

# Configure OAuth
config = Config(environ={
    "TWITTER_CONSUMER_KEY": settings.TWITTER_CONSUMER_KEY,
    "TWITTER_CONSUMER_SECRET": settings.TWITTER_CONSUMER_SECRET,
    "FACEBOOK_APP_ID": settings.FACEBOOK_APP_ID,
    "FACEBOOK_APP_SECRET": settings.FACEBOOK_APP_SECRET
})
oauth = OAuth(config)

# Register Twitter OAuth
oauth.register(
    name='twitter',
    client_id=settings.TWITTER_CONSUMER_KEY,
    client_secret=settings.TWITTER_CONSUMER_SECRET,
    request_token_url='https://api.twitter.com/oauth/request_token',
    authorize_url='https://api.twitter.com/oauth/authenticate',
    access_token_url='https://api.twitter.com/oauth/access_token',
    client_kwargs={
        'scope': 'email'
    }
)

# Register Facebook OAuth
oauth.register(
    name='facebook',
    client_id=settings.FACEBOOK_APP_ID,
    client_secret=settings.FACEBOOK_APP_SECRET,
    authorize_url='https://www.facebook.com/dialog/oauth',
    access_token_url='https://graph.facebook.com/oauth/access_token',
    client_kwargs={
        'scope': 'email'
    }
)

# Twitter OAuth
@router.get('/twitter/login')
async def twitter_login(request: Request):
    # Generate a random state for security
    state = secrets.token_urlsafe(16)
    request.session['twitter_state'] = state
    
    # Redirect to Twitter OAuth
    redirect_uri = request.url_for('twitter_auth_callback')
    return await oauth.twitter.authorize_redirect(request, redirect_uri, state=state)

@router.get('/twitter/callback')
async def twitter_auth_callback(request: Request, db: Session = Depends(get_db)):
    try:
        # Verify state to prevent CSRF attacks
        state = request.session.pop('twitter_state', None)
        if state is None or state != request.query_params.get('state'):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid state parameter"
            )
        
        # Get the token from Twitter
        token = await oauth.twitter.authorize_access_token(request)
        
        # Get user info from Twitter
        resp = await oauth.twitter.get('account/verify_credentials.json', token=token)
        user_info = resp.json()
        
        if not user_info:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Failed to get user info from Twitter"
            )
        
        # Check if user already exists in our database
        # Twitter doesn't always provide email, so we might need to handle this
        email = user_info.get('email', f"{user_info['screen_name']}@twitter.local")
        user = user_repository.get_by_email(db, email=email)
        
        # If user doesn't exist, create a new user
        if not user:
            user_data = UserCreate(
                email=email,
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
            detail=f"Error during Twitter authentication: {str(e)}"
        )

# Facebook OAuth
@router.get('/facebook/login')
async def facebook_login(request: Request):
    # Generate a random state for security
    state = secrets.token_urlsafe(16)
    request.session['facebook_state'] = state
    
    # Redirect to Facebook OAuth
    redirect_uri = request.url_for('facebook_auth_callback')
    return await oauth.facebook.authorize_redirect(request, redirect_uri, state=state)

@router.get('/facebook/callback')
async def facebook_auth_callback(request: Request, db: Session = Depends(get_db)):
    try:
        # Verify state to prevent CSRF attacks
        state = request.session.pop('facebook_state', None)
        if state is None or state != request.query_params.get('state'):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid state parameter"
            )
        
        # Get the token from Facebook
        token = await oauth.facebook.authorize_access_token(request)
        
        # Get user info from Facebook
        resp = await oauth.facebook.get('https://graph.facebook.com/me', token=token)
        user_info = resp.json()
        
        if not user_info:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Failed to get user info from Facebook"
            )
        
        # Get additional user info including email
        resp = await oauth.facebook.get(
            'https://graph.facebook.com/me', 
            token=token,
            params={'fields': 'name,email'}
        )
        user_info = resp.json()
        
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
            detail=f"Error during Facebook authentication: {str(e)}"
        )