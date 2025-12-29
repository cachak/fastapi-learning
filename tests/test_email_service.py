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

def test_send_blog_notification():
    with patch('smtplib.SMTP') as mock_smtp:
        mock_server = MagicMock()
        mock_smtp.return_value.__enter__.return_value = mock_server
        
        email_service = EmailService()
        
        result = email_service.send_blog_notification(
            to_emails=["recipient1@example.com", "recipient2@example.com"],
            blog_title="Test Blog",
            blog_url="https://example.com/blog/test",
            author_name="John Doe"
        )
        
        assert result is True
        # Verify sendmail was called twice (once for each recipient)
        assert mock_server.sendmail.call_count == 2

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

def test_send_email_with_attachments(tmp_path):
    # Create a temporary file for testing
    test_file = tmp_path / "test.txt"
    test_file.write_text("This is a test file.")
    
    with patch('smtplib.SMTP') as mock_smtp:
        mock_server = MagicMock()
        mock_smtp.return_value.__enter__.return_value = mock_server
        
        email_service = EmailService()
        
        result = email_service.send_email(
            to_email="recipient@example.com",
            subject="Test Subject",
            body="Test Body",
            attachments=[str(test_file)]
        )
        
        assert result is True
        mock_server.sendmail.assert_called_once()