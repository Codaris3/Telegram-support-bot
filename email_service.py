import os
import aiosmtplib
from email.message import EmailMessage
from dotenv import load_dotenv

load_dotenv()

async def send_email(to_email: str, subject: str, body: str):
    """Sends email through Gmail SMTP"""
    message = EmailMessage()
    message['From'] = os.getenv("EMAIL_USER")
    message['To'] = to_email
    message['Subject'] = subject
    message.set_content(body)

    try:
        await aiosmtplib.send(
            message,
            hostname="smtp.gmail.com",
            port=587,
            start_tls=True,
            username=os.getenv("EMAIL_USER"),
            password=os.getenv("EMAIL_PASSWORD"),
        )
        print(f"Email sent to {to_email}")
        return True
    except Exception as e:
        print(f"Email error as {e}")
        return False