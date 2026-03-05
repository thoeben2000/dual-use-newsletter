"""
Simple email sender. Reads recipients from .env file.

RECIPIENTS can be a comma-separated list of emails:
  RECIPIENTS=alice@example.com,bob@example.com,carol@example.com

For Gmail: use an App Password (not your main password).
  1. Google Account → Security → 2-Step Verification → App Passwords
  2. Create app password for "Mail"
  3. Put it in SENDER_PASSWORD in .env
"""

import smtplib
import os
import logging
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from datetime import datetime
from config import EMAIL

log = logging.getLogger(__name__)


def send(html: str) -> tuple[bool, str]:
    """Send the newsletter HTML to all recipients. Returns (success, message)."""
    sender   = os.getenv("SENDER_EMAIL", "").strip()
    password = os.getenv("SENDER_PASSWORD", "").strip()
    raw_recipients = os.getenv("RECIPIENTS", "").strip()

    if not sender or not password:
        return False, "Missing SENDER_EMAIL or SENDER_PASSWORD in .env"
    if not raw_recipients:
        return False, "No RECIPIENTS set in .env"

    recipients = [r.strip() for r in raw_recipients.split(",") if r.strip()]
    subject = EMAIL["subject"].format(date=datetime.now().strftime("%B %d, %Y"))

    msg = MIMEMultipart("alternative")
    msg["Subject"] = subject
    msg["From"]    = f"Dual-Use Daily <{sender}>"
    msg["To"]      = ", ".join(recipients)
    msg.attach(MIMEText(html, "html", "utf-8"))

    try:
        with smtplib.SMTP(EMAIL["smtp_host"], EMAIL["smtp_port"]) as server:
            server.starttls()
            server.login(sender, password)
            server.sendmail(sender, recipients, msg.as_string())
        msg_out = f"Sent to {len(recipients)} recipient(s): {', '.join(recipients)}"
        log.info(msg_out)
        return True, msg_out
    except Exception as e:
        msg_out = f"SMTP error: {e}"
        log.error(msg_out)
        return False, msg_out
