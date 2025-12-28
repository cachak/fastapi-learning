from fastapi import APIRouter, Depends, HTTPException, status, BackgroundTasks
from sqlalchemy.orm import Session
from typing import Dict, Any, List, Optional
from pydantic import BaseModel, EmailStr
from app.models.database import get_db
from app.models.user import User
from app.libraries.email_service import email_service
from app.utils.authorization import check_permission

router = APIRouter(prefix="/email", tags=["email"])

class EmailRequest(BaseModel):
    to_email: EmailStr
    subject: str
    body: str
    html_body: Optional[str] = None
    is_html: bool = False
    cc: Optional[List[EmailStr]] = None
    bcc: Optional[List[EmailStr]] = None
    attachments: Optional[List[str]] = None

class BulkEmailRequest(BaseModel):
    to_emails: List[EmailStr]
    subject: str
    body: str
    html_body: Optional[str] = None
    is_html: bool = False
    cc: Optional[List[EmailStr]] = None
    bcc: Optional[List[EmailStr]] = None
    attachments: Optional[List[str]] = None

class WelcomeEmailRequest(BaseModel):
    to_email: EmailStr
    user_name: str

class PasswordResetRequest(BaseModel):
    to_email: EmailStr
    reset_token: str

class BlogNotificationRequest(BaseModel):
    to_emails: List[EmailStr]
    blog_title: str
    blog_url: str
    author_name: str

@router.post("/send")
def send_email(
    email_request: EmailRequest,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    current_user: User = Depends(check_permission)
):
    try:
        # Send email in background
        background_tasks.add_task(
            email_service.send_email,
            to_email=email_request.to_email,
            subject=email_request.subject,
            body=email_request.body,
            html_body=email_request.html_body,
            is_html=email_request.is_html,
            cc=email_request.cc,
            bcc=email_request.bcc,
            attachments=email_request.attachments
        )
        
        return {"message": "Email is being sent"}
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error sending email: {str(e)}"
        )

@router.post("/send-bulk")
def send_bulk_email(
    email_request: BulkEmailRequest,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    current_user: User = Depends(check_permission)
):
    try:
        # Send emails in background
        for email in email_request.to_emails:
            background_tasks.add_task(
                email_service.send_email,
                to_email=email,
                subject=email_request.subject,
                body=email_request.body,
                html_body=email_request.html_body,
                is_html=email_request.is_html,
                cc=email_request.cc,
                bcc=email_request.bcc,
                attachments=email_request.attachments
            )
        
        return {"message": f"{len(email_request.to_emails)} emails are being sent"}
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error sending bulk emails: {str(e)}"
        )

@router.post("/welcome")
def send_welcome_email(
    email_request: WelcomeEmailRequest,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    current_user: User = Depends(check_permission)
):
    try:
        # Send welcome email in background
        background_tasks.add_task(
            email_service.send_welcome_email,
            to_email=email_request.to_email,
            user_name=email_request.user_name
        )
        
        return {"message": "Welcome email is being sent"}
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error sending welcome email: {str(e)}"
        )

@router.post("/password-reset")
def send_password_reset_email(
    email_request: PasswordResetRequest,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    current_user: User = Depends(check_permission)
):
    try:
        # Send password reset email in background
        background_tasks.add_task(
            email_service.send_password_reset_email,
            to_email=email_request.to_email,
            reset_token=email_request.reset_token
        )
        
        return {"message": "Password reset email is being sent"}
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error sending password reset email: {str(e)}"
        )

@router.post("/blog-notification")
def send_blog_notification(
    email_request: BlogNotificationRequest,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    current_user: User = Depends(check_permission)
):
    try:
        # Send blog notification in background
        background_tasks.add_task(
            email_service.send_blog_notification,
            to_emails=email_request.to_emails,
            blog_title=email_request.blog_title,
            blog_url=email_request.blog_url,
            author_name=email_request.author_name
        )
        
        return {"message": "Blog notification emails are being sent"}
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error sending blog notification emails: {str(e)}"
        )