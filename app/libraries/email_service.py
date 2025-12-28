import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import Optional
import os

class EmailService:
    def __init__(
        self,
        smtp_server: str = None,
        smtp_port: int = None,
        username: str = None,
        password: str = None,
        from_email: str = None
    ):
        self.smtp_server = smtp_server or os.getenv("SMTP_SERVER", "smtp.gmail.com")
        self.smtp_port = smtp_port or int(os.getenv("SMTP_PORT", "587"))
        self.username = username or os.getenv("SMTP_USERNAME", "")
        self.password = password or os.getenv("SMTP_PASSWORD", "")
        self.from_email = from_email or os.getenv("FROM_EMAIL", self.username)

    def send_email(
        self,
        to_email: str,
        subject: str,
        body: str,
        html_body: Optional[str] = None,
        is_html: bool = False
    ) -> bool:
        try:
            # Create message
            message = MIMEMultipart("alternative")
            message["Subject"] = subject
            message["From"] = self.from_email
            message["To"] = to_email

            # Attach plain text version
            text_part = MIMEText(body, "plain")
            message.attach(text_part)

            # Attach HTML version if provided
            if html_body or is_html:
                html_part = MIMEText(html_body or body, "html")
                message.attach(html_part)

            # Connect to SMTP server and send email
            with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
                server.starttls()
                server.login(self.username, self.password)
                server.sendmail(self.from_email, to_email, message.as_string())
            
            return True
        except Exception as e:
            print(f"Failed to send email: {e}")
            return False

    def send_welcome_email(self, to_email: str, user_name: str) -> bool:
        subject = "Welcome to Our Platform"
        body = f"Hello {user_name},\n\nWelcome to our platform! We're excited to have you on board.\n\nBest regards,\nThe Team"
        html_body = f"""
        <html>
        <body>
            <h1>Welcome {user_name}!</h1>
            <p>Welcome to our platform! We're excited to have you on board.</p>
            <p>Best regards,<br>The Team</p>
        </body>
        </html>
        """
        return self.send_email(to_email, subject, body, html_body=html_body, is_html=True)

    def send_password_reset_email(self, to_email: str, reset_token: str) -> bool:
        subject = "Password Reset Request"
        body = f"Hello,\n\nYou requested a password reset. Use the following token to reset your password: {reset_token}\n\nIf you didn't request this, please ignore this email.\n\nBest regards,\nThe Team"
        html_body = f"""
        <html>
        <body>
            <h1>Password Reset Request</h1>
            <p>You requested a password reset. Use the following token to reset your password: <strong>{reset_token}</strong></p>
            <p>If you didn't request this, please ignore this email.</p>
            <p>Best regards,<br>The Team</p>
        </body>
        </html>
        """
        return self.send_email(to_email, subject, body, html_body=html_body, is_html=True)

# Create a singleton instance
email_service = EmailService()