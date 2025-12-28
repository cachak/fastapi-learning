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
import requests

router = APIRouter(prefix="/auth/keycloak", tags=["keycloak-auth"])

# Configure OAuth
config = Config(environ={
    "KEYCLOAK_CLIENT_ID": settings.KEYCLOAK_CLIENT_ID,
    "KEYCLOAK_CLIENT_SECRET": settings.KEYCLOAK_CLIENT_SECRET
})
oauth = OAuth(config)

# Register Keycloak OAuth
keycloak_server_url = settings.KEYCLOAK_SERVER_URL
keycloak_realm = settings.KEYCLOAK_REALM

oauth.register(
    name='keycloak',
    client_id=settings.KEYCLOAK_CLIENT_ID,
    client_secret=settings.KEYCLOAK_CLIENT_SECRET,
    server_metadata_url=f'{keycloak_server_url}/realms/{keycloak_realm}/.well-known/openid-configuration',
    client_kwargs={
        'scope': 'openid email profile'
    }
)

@router.get('/login')
async def keycloak_login(request: Request):
    # Generate a random state for security
    state = secrets.token_urlsafe(16)
    request.session['keycloak_state'] = state
    
    # Redirect to Keycloak OAuth
    redirect_uri = request.url_for('keycloak_auth_callback')
    return await oauth.keycloak.authorize_redirect(request, redirect_uri, state=state)

@router.get('/callback')
async def keycloak_auth_callback(request: Request, db: Session = Depends(get_db)):
    try:
        # Verify state to prevent CSRF attacks
        state = request.session.pop('keycloak_state', None)
        if state is None or state != request.query_params.get('state'):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid state parameter"
            )
        
        # Get the token from Keycloak
        token = await oauth.keycloak.authorize_access_token(request)
        
        # Get user info from Keycloak
        user_info = token.get('userinfo')
        if not user_info:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Failed to get user info from Keycloak"
            )
        
        # Get user roles from Keycloak
        access_token = token.get('access_token')
        roles = await get_user_roles(access_token)
        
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
            
            # Assign roles to user
            await assign_roles_to_user(db, user, roles)
        
        # Create access token for our application
        access_token = create_access_token(data={"sub": user.email})
        
        # Redirect to frontend with the token
        # In a real application, you would redirect to your frontend with the token
        return {"access_token": access_token, "token_type": "bearer"}
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Error during Keycloak authentication: {str(e)}"
        )

async def get_user_roles(access_token: str) -> list:
    """Get user roles from Keycloak"""
    try:
        # Get user info from Keycloak
        headers = {"Authorization": f"Bearer {access_token}"}
        response = requests.get(
            f'{keycloak_server_url}/realms/{keycloak_realm}/protocol/openid-connect/userinfo',
            headers=headers
        )
        
        if response.status_code != 200:
            return []
        
        user_info = response.json()
        return user_info.get('roles', [])
    except Exception:
        return []

async def assign_roles_to_user(db: Session, user: User, roles: list):
    """Assign Keycloak roles to the user in our database"""
    from app.models.role import Role
    from app.repositories.role_repository import role_repository
    
    for role_name in roles:
        # Check if role exists in our database
        role = role_repository.get_by_name(db, name=role_name)
        
        # If role doesn't exist, create it
        if not role:
            from app.schemas.role import RoleCreate
            role_data = RoleCreate(
                name=role_name,
                description=f"Role from Keycloak: {role_name}"
            )
            role = role_repository.create(db, obj_in=role_data)
        
        # Assign role to user
        if role not in user.roles:
            user.roles.append(role)
    
    db.commit()

@router.get('/roles')
async def get_keycloak_roles():
    """Get all available roles from Keycloak"""
    try:
        # Get admin token from Keycloak
        token_url = f'{keycloak_server_url}/realms/{keycloak_realm}/protocol/openid-connect/token'
        data = {
            'client_id': settings.KEYCLOAK_CLIENT_ID,
            'client_secret': settings.KEYCLOAK_CLIENT_SECRET,
            'grant_type': 'client_credentials'
        }
        response = requests.post(token_url, data=data)
        
        if response.status_code != 200:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Failed to get admin token from Keycloak"
            )
        
        admin_token = response.json().get('access_token')
        
        # Get roles from Keycloak
        headers = {"Authorization": f"Bearer {admin_token}"}
        response = requests.get(
            f'{keycloak_server_url}/admin/realms/{keycloak_realm}/roles',
            headers=headers
        )
        
        if response.status_code != 200:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Failed to get roles from Keycloak"
            )
        
        roles = response.json()
        return {"roles": [role.get('name') for role in roles]}
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Error getting roles from Keycloak: {str(e)}"
        )