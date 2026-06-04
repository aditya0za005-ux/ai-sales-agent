import smtplib
import os
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime
from langchain_core.tools import tool


@tool
def send_email(to_email: str, subject: str, body: str, sender_name: str) -> dict:
    """
    Send a plain-text cold email via SMTP.
    Reads credentials from env: SMTP_HOST, SMTP_PORT, SMTP_USER, SMTP_PASS
    """
    smtp_host = os.getenv("SMTP_HOST", "smtp.gmail.com")
    smtp_port = int(os.getenv("SMTP_PORT", 587))
    smtp_user = os.getenv("SMTP_USER")
    smtp_pass = os.getenv("SMTP_PASS")

    if not smtp_user or not smtp_pass:
        return {
            "status": "error",
            "message": "SMTP credentials not configured in .env",
            "sent_at": None,
        }

    msg = MIMEMultipart("alternative")
    msg["Subject"] = subject
    msg["From"] = f"{sender_name} <{smtp_user}>"
    msg["To"] = to_email

    # Plain text part
    msg.attach(MIMEText(body, "plain"))

    try:
        with smtplib.SMTP(smtp_host, smtp_port) as server:
            server.ehlo()
            server.starttls()
            server.login(smtp_user, smtp_pass)
            server.sendmail(smtp_user, to_email, msg.as_string())

        return {
            "status": "sent",
            "to": to_email,
            "subject": subject,
            "sent_at": datetime.utcnow().isoformat(),
        }

    except Exception as e:
        return {"status": "error", "message": str(e), "sent_at": None}


def simulate_send(to_email: str, subject: str, body: str) -> dict:
    """
    Dry-run mode — logs email to console without actually sending.
    Use this during development / demo.
    """
    print(f"\n{'='*60}")
    print(f"[SIMULATED EMAIL]")
    print(f"TO:      {to_email}")
    print(f"SUBJECT: {subject}")
    print(f"BODY:\n{body}")
    print(f"{'='*60}\n")
    return {
        "status": "simulated",
        "to": to_email,
        "subject": subject,
        "sent_at": datetime.utcnow().isoformat(),
    }
