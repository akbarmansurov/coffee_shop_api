import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

from jinja2 import Environment, FileSystemLoader

from src.core.config import settings


def send_verification_mail_sync(subject: str, email_to: str, body: dict):
    env = Environment(loader=FileSystemLoader(settings.TEMPLATES_DIR))
    template = env.get_template("verification.html")
    html_content = template.render(body)

    msg = MIMEMultipart()
    msg["From"] = settings.EMAIL_USER
    msg["To"] = email_to
    msg["Subject"] = subject
    msg.attach(MIMEText(html_content, "html"))

    with smtplib.SMTP(settings.EMAIL_SERVER, settings.EMAIL_PORT) as server:
        if settings.EMAIL_USE_TLS:
            server.starttls()
        # Authentication temporarily disabled for local testing with MailHog (no login required)
        # Uncomment the line below when switching to a real SMTP provider
        # server.login(settings.EMAIL_USER, settings.EMAIL_PASSWORD)
        server.send_message(msg)
