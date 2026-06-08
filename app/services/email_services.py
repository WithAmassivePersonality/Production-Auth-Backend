import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

from app.core.config import settings

def send_email(to_email: str, subject:str, body:str):
    msg = MIMEMultipart()
    msg["From"] = settings.EMAIL_FROM
    msg["To"] = to_email
    msg["Subject"] = subject

    msg.attach(MIMEText(body, "html"))

    try:
        server = smtplib.SMTP(
            settings.EMAIL_HOST,
            settings.EMAIL_PORT
        )
        server.starttls()

        server.login(
            settings.EMAIL_USER,
            settings.EMAIL_PASSWORD
        )

        server.send_message(msg)

        server.quit()

        print(f"Email sent to {to_email}")
    
    except Exception as e:
        print(f"Email failed: {str(e)}")












def send_verification_email(email: str, token: str):
    verification_link = f"{settings.BACKEND_URL}/auth/verify-email?token={token}"

    html_body = f"""
        <html>
            <body>
                <h2>Email Verification</h2>
                <p>Click the link below to verify your account</p>
                <a href = "{verification_link}">
                    Verify Email
                </a>
            </body>
        </html>
    """

    send_email(
        to_email=email,
        subject="Verify your email",
        body= html_body
    )

def send_password_reset_email(email:str, token: str):
    reset_link = f"{settings.BACKEND_URL}/auth/reset-password?token={token}"

    html_body = f"""
    <html>
        <body>
            <h2>Password Reset</h2>
            <p>Click the link below to reset your account password</p>
            <a href = "{reset_link}">
                Reset Password
            </a>
        </body>
    </html>

    """

    send_email(
        to_email=email,
        subject="Reset your password",
        body=html_body
    )
