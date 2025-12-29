import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders
from typing import Optional, List
import os
from app.core.config import settings

class EmailService:
    def __init__(
        self,
        smtp_server: str = None,
        smtp_port: int = None,
        username: str = None,
        password: str = None,
        from_email: str = None,
        use_tls: bool = True
    ):
        self.smtp_server = smtp_server or os.getenv("SMTP_SERVER", "smtp.gmail.com")
        self.smtp_port = smtp_port or int(os.getenv("SMTP_PORT", "587"))
        self.username = username or os.getenv("SMTP_USERNAME", "")
        self.password = password or os.getenv("SMTP_PASSWORD", "")
        self.from_email = from_email or os.getenv("FROM_EMAIL", self.username)
        self.use_tls = use_tls

    def send_email(
        self,
        to_email: str,
        subject: str,
        body: str,
        html_body: Optional[str] = None,
        is_html: bool = False,
        cc: Optional[List[str]] = None,
        bcc: Optional[List[str]] = None,
        attachments: Optional[List[str]] = None
    ) -> bool:
        try:
            # Create message
            message = MIMEMultipart("alternative")
            message["Subject"] = subject
            message["From"] = self.from_email
            message["To"] = to_email
            
            if cc:
                message["Cc"] = ", ".join(cc)
            
            # Attach plain text version
            text_part = MIMEText(body, "plain")
            message.attach(text_part)

            # Attach HTML version if provided
            if html_body or is_html:
                html_part = MIMEText(html_body or body, "html")
                message.attach(html_part)
            
            # Attach files if provided
            if attachments:
                for file_path in attachments:
                    if os.path.exists(file_path):
                        with open(file_path, "rb") as attachment:
                            part = MIMEBase("application", "octet-stream")
                            part.set_payload(attachment.read())
                        
                        encoders.encode_base64(part)
                        part.add_header(
                            "Content-Disposition",
                            f"attachment; filename= {os.path.basename(file_path)}"
                        )
                        message.attach(part)

            # Prepare recipients list
            recipients = [to_email]
            if cc:
                recipients.extend(cc)
            if bcc:
                recipients.extend(bcc)

            # Connect to SMTP server and send email
            with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
                if self.use_tls:
                    server.starttls()
                server.login(self.username, self.password)
                server.sendmail(self.from_email, recipients, message.as_string())
            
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

    def send_blog_notification(self, to_emails: List[str], blog_title: str, blog_url: str, author_name: str) -> bool:
        subject = f"New Blog Post: {blog_title}"
        body = f"Hello,\n\n{author_name} has published a new blog post titled '{blog_title}'.\n\nYou can read it here: {blog_url}\n\nBest regards,\nThe Team"
        html_body = f"""
        <html>
        <body>
            <h1>New Blog Post</h1>
            <p>{author_name} has published a new blog post titled '<strong>{blog_title}</strong>'.</p>
            <p>You can read it <a href="{blog_url}">here</a>.</p>
            <p>Best regards,<br>The Team</p>
        </body>
        </html>
        """
        # Send to all recipients
        success = True
        for email in to_emails:
            if not self.send_email(email, subject, body, html_body=html_body, is_html=True):
                success = False
        return success

# Create a singleton instance
email_service = EmailService()