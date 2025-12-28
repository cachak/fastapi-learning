import pytest
from unittest.mock import patch, MagicMock
from app.libraries.email_service import EmailService

def test_send_email_success():
    # Mock the SMTP server
    with patch('smtplib.SMTP') as mock_smtp:
        mock_server = MagicMock()
        mock_smtp.return_value.__enter__.return_value = mock_server
        
        email_service = EmailService(
            smtp_server="smtp.example.com",
            smtp_port=587,
            username="user@example.com",
            password="password",
            from_email="sender@example.com"
        )
        
        result = email_service.send_email(
            to_email="recipient@example.com",
            subject="Test Subject",
            body="Test Body"
        )
        
        # Verify the result is True (success)
        assert result is True
        
        # Verify the SMTP methods were called
        mock_smtp.assert_called_once_with("smtp.example.com", 587)
        mock_server.starttls.assert_called_once()
        mock_server.login.assert_called_once_with("user@example.com", "password")
        mock_server.sendmail.assert_called_once()

def test_send_welcome_email():
    with patch('smtplib.SMTP') as mock_smtp:
        mock_server = MagicMock()
        mock_smtp.return_value.__enter__.return_value = mock_server
        
        email_service = EmailService()
        
        result = email_service.send_welcome_email(
            to_email="recipient@example.com",
            user_name="John Doe"
        )
        
        assert result is True
        mock_server.sendmail.assert_called_once()

def test_send_password_reset_email():
    with patch('smtplib.SMTP') as mock_smtp:
        mock_server = MagicMock()
        mock_smtp.return_value.__enter__.return_value = mock_server
        
        email_service = EmailService()
        
        result = email_service.send_password_reset_email(
            to_email="recipient@example.com",
            reset_token="abc123def456"
        )
        
        assert result is True
        mock_server.sendmail.assert_called_once()

def test_send_email_failure():
    with patch('smtplib.SMTP') as mock_smtp:
        mock_smtp.side_effect = Exception("SMTP connection failed")
        
        email_service = EmailService()
        
        result = email_service.send_email(
            to_email="recipient@example.com",
            subject="Test Subject",
            body="Test Body"
        )
        
        assert result is False